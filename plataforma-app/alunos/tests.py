from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from . import catalogo, email_ficticio
from .models import Acesso, CodigoFicticio, PedidoFicticio, Progresso


class JornadaLocalTest(TestCase):
    def setUp(self):
        User = get_user_model()
        self.ana = User.objects.create_user(username='ana', password='senha-ficticia')
        self.bia = User.objects.create_user(username='bia', password='senha-ficticia')
        self.vencido = User.objects.create_user(username='vencido', password='senha-ficticia')
        hoje = timezone.localdate()
        for user in (self.ana, self.bia):
            Acesso.objects.create(aluno=user, inicio=hoje, fim_exclusivo=hoje+timedelta(days=30))
        Acesso.objects.create(aluno=self.vencido, inicio=hoje-timedelta(days=30), fim_exclusivo=hoje)

    def test_validade_inclui_inicio_e_exclui_data_final(self):
        acesso = Acesso(aluno=self.ana, inicio=date(2026, 1, 10), fim_exclusivo=date(2028, 1, 10))
        self.assertFalse(acesso.vigente(date(2026, 1, 9)))
        self.assertTrue(acesso.vigente(date(2026, 1, 10)))
        self.assertTrue(acesso.vigente(date(2028, 1, 9)))
        self.assertFalse(acesso.vigente(date(2028, 1, 10)))

    def test_catalogo_e_conteudo_em_preparacao(self):
        itens = catalogo.aulas()
        self.assertEqual(len(itens), 55)
        self.assertEqual(sum(bool(item.get('player')) for item in itens), 54)
        indisponivel = next(item['ordem'] for item in itens if not item.get('player'))
        self.client.login(username='ana', password='senha-ficticia')
        self.assertContains(self.client.get(reverse('inicio')), '/previa/00-PLANEJAMENTO/prototipo-aula-01/index.html?aula=1')
        self.assertEqual(self.client.get(reverse('aula', args=[indisponivel])).status_code, 404)
        self.assertFalse(Progresso.objects.exists())

    def test_paginas_de_aluno_nao_ficam_no_cache_do_navegador(self):
        self.client.force_login(self.ana)
        for nome, args in (('inicio', []), ('aula', [1])):
            with self.subTest(pagina=nome):
                resposta = self.client.get(reverse(nome, args=args))
                self.assertEqual(resposta.status_code, 200)
                self.assertIn('no-store', resposta['Cache-Control'])
                self.assertIn('private', resposta['Cache-Control'])

    def test_titulos_da_lista_visual_conferem_com_o_catalogo(self):
        class Titulos(HTMLParser):
            def __init__(self):
                super().__init__()
                self.profundidade = 0
                self.nota = 0
                self.partes = []
                self.titulos = []

            def handle_starttag(self, tag, attrs):
                if not self.profundidade:
                    if 'lesson-title' in dict(attrs).get('class', '').split():
                        self.profundidade = 1
                        self.partes = []
                else:
                    self.profundidade += 1
                    if tag == 'small':
                        self.nota += 1

            def handle_endtag(self, tag):
                if not self.profundidade:
                    return
                if tag == 'small' and self.nota:
                    self.nota -= 1
                self.profundidade -= 1
                if not self.profundidade:
                    self.titulos.append(''.join(self.partes).strip())

            def handle_data(self, texto):
                if self.profundidade and not self.nota:
                    self.partes.append(texto)

        caminho = Path(__file__).resolve().parents[2] / 'site/00-PLANEJAMENTO/prototipo-curso/index.html'
        lista = Titulos()
        lista.feed(caminho.read_text(encoding='utf-8'))
        self.assertEqual(lista.titulos, [item['titulo'] for item in catalogo.aulas()])

    def test_login_e_acesso_vencido(self):
        self.assertEqual(self.client.get(reverse('inicio')).status_code, 302)
        self.assertFalse(self.client.login(username='ana', password='errada'))
        self.assertTrue(self.client.login(username='vencido', password='senha-ficticia'))
        self.assertEqual(self.client.get(reverse('inicio')).status_code, 403)
        self.assertEqual(self.client.get(reverse('aula', args=[1])).status_code, 403)
        self.assertFalse(Progresso.objects.exists())

    def test_contas_isoladas_retomada_e_pratica_unica(self):
        self.assertTrue(self.client.login(username='ana', password='senha-ficticia'))
        self.assertEqual(self.client.get(reverse('aula', args=[1])).status_code, 200)
        for _ in range(2):
            self.assertEqual(self.client.post(reverse('praticar', args=[1])).status_code, 302)
        self.assertContains(self.client.get(reverse('inicio')), '20 XP')
        self.assertContains(self.client.get(reverse('inicio')), 'Continuar:')
        self.client.logout()
        self.client.login(username='bia', password='senha-ficticia')
        self.assertContains(self.client.get(reverse('inicio')), '0 XP')
        self.assertEqual(self.client.post(reverse('praticar', args=[1])).status_code, 403)
        self.assertFalse(Progresso.objects.filter(aluno=self.bia).exists())
        self.assertEqual(Progresso.objects.filter(aluno=self.ana, praticada_em__isnull=False).count(), 1)

    def test_pratica_exige_post_e_csrf(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.ana)
        cliente.get(reverse('aula', args=[1]))
        self.assertEqual(cliente.get(reverse('praticar', args=[1])).status_code, 405)
        self.assertEqual(cliente.post(reverse('praticar', args=[1])).status_code, 403)
        self.assertIsNone(Progresso.objects.get(aluno=self.ana, aula=1).praticada_em)

    def test_previa_visual_usa_sessao_csrf_e_isola_progresso(self):
        caminho = reverse('previa', args=['00-PLANEJAMENTO/prototipo-inicio/index.html'])
        self.assertEqual(self.client.get(caminho).status_code, 302)
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.ana)
        pagina = cliente.get(caminho)
        self.assertEqual(pagina.status_code, 200)
        self.assertContains(pagina, '/integracao-previa.js')
        self.assertEqual(cliente.post(reverse('api_progresso'), {'acao': 'abrir', 'aula': 1}).status_code, 403)
        token = cliente.cookies['csrftoken'].value
        headers = {'HTTP_X_CSRFTOKEN': token}
        self.assertEqual(cliente.post(reverse('api_progresso'), {'acao': 'abrir', 'aula': 1}, **headers).status_code, 200)
        for _ in range(2):
            resultado = cliente.post(reverse('api_progresso'), {'acao': 'praticar', 'aula': 1}, **headers)
        self.assertEqual(resultado.json()['xp'], 20)
        self.assertEqual(resultado.json()['ultima_aula']['ordem'], 1)
        cliente.force_login(self.bia)
        self.assertEqual(cliente.get(reverse('api_progresso')).json()['xp'], 0)
        self.assertEqual(cliente.get(reverse('previa', args=['../plataforma-app/manage.py'])).status_code, 404)


class ConferenciaFicticiaTest(TestCase):
    def setUp(self):
        User = get_user_model()
        self.equipe = User.objects.create_user(username='equipe', password='senha-ficticia', is_staff=True)
        self.dani = User.objects.create_user(username='dani_teste', password='senha-ficticia')
        self.pedido = PedidoFicticio.objects.create(aluno=self.dani)
        self.url = reverse('atualizar_conferencia', args=[self.pedido.pk])
        email_ficticio._caixa.clear()

    def test_paginas_de_conferencia_nao_ficam_no_cache_do_navegador(self):
        self.client.force_login(self.equipe)
        for url in (reverse('conferencia'), self.url):
            with self.subTest(url=url):
                resposta = self.client.get(url)
                self.assertEqual(resposta.status_code, 200)
                self.assertIn('no-store', resposta['Cache-Control'])
                self.assertIn('private', resposta['Cache-Control'])

    def test_so_equipe_acessa_e_aluno_pendente_nao_entra(self):
        self.client.force_login(self.dani)
        self.assertEqual(self.client.get(reverse('conferencia')).status_code, 403)
        self.assertEqual(self.client.post(self.url, {'acao': 'liberar'}).status_code, 403)
        self.assertEqual(self.client.get(reverse('inicio')).status_code, 403)

    def test_salva_parcial_exige_conferencias_e_libera_sem_renovar(self):
        self.client.force_login(self.equipe)
        parcial = {'acao': 'salvar', 'identidade': 'on', 'relacao': 'pessoas_diferentes', 'email': 'pendente'}
        self.assertEqual(self.client.post(self.url, parcial).status_code, 302)
        self.pedido.refresh_from_db()
        self.assertTrue(self.pedido.identidade)
        self.assertFalse(Acesso.objects.filter(aluno=self.dani).exists())
        incompleto = {**parcial, 'acao': 'liberar'}
        self.assertContains(self.client.post(self.url, incompleto), 'Conclua as quatro conferências', status_code=200)
        self.assertFalse(Acesso.objects.filter(aluno=self.dani).exists())
        completo = {'acao': 'liberar', 'relacao': 'pessoas_diferentes', 'identidade': 'on',
                    'vinculo': 'on', 'direito': 'on', 'email': 'confirmado_simulado', 'revisao_humana': 'on'}
        self.assertContains(self.client.post(self.url, completo), 'Confirme primeiro o código')
        email_ficticio.emitir(self.pedido)
        codigo = email_ficticio.ler_caixa(self.pedido)
        self.assertTrue(email_ficticio.confirmar(self.pedido, codigo))
        self.assertEqual(self.client.post(self.url, completo).status_code, 302)
        acesso = Acesso.objects.get(aluno=self.dani)
        self.assertTrue(acesso.vigente())
        fim = acesso.fim_exclusivo
        self.client.post(self.url, completo)
        acesso.refresh_from_db()
        self.assertEqual(acesso.fim_exclusivo, fim)
        self.client.force_login(self.dani)
        self.assertEqual(self.client.get(reverse('inicio')).status_code, 200)

    def test_liberacao_em_29_fevereiro_usa_regra_provisoria(self):
        self.client.force_login(self.equipe)
        completo = {'acao': 'liberar', 'relacao': 'mesma_pessoa', 'identidade': 'on',
                    'vinculo': 'on', 'direito': 'on', 'email': 'revisao_whatsapp', 'revisao_humana': 'on'}
        with patch('alunos.views.timezone.localdate', return_value=date(2024, 2, 29)):
            self.assertEqual(self.client.post(self.url, completo).status_code, 302)
        acesso = Acesso.objects.get(aluno=self.dani)
        self.assertEqual(acesso.inicio, date(2024, 2, 29))
        self.assertEqual(acesso.fim_exclusivo, date(2026, 2, 28))
        self.assertTrue(acesso.vigente(date(2026, 2, 27)))
        self.assertFalse(acesso.vigente(date(2026, 2, 28)))

    def test_nao_substitui_acesso_existente(self):
        hoje = timezone.localdate()
        Acesso.objects.create(aluno=self.dani, inicio=hoje-timedelta(days=90), fim_exclusivo=hoje-timedelta(days=1))
        self.client.force_login(self.equipe)
        completo = {'acao': 'liberar', 'relacao': 'mesma_pessoa', 'identidade': 'on',
                    'vinculo': 'on', 'direito': 'on', 'email': 'revisao_whatsapp', 'revisao_humana': 'on'}
        resposta = self.client.post(self.url, completo)
        self.assertContains(resposta, 'não será renovado automaticamente')
        self.pedido.refresh_from_db()
        self.assertIsNone(self.pedido.liberado_em)
        self.assertEqual(Acesso.objects.get(aluno=self.dani).fim_exclusivo, hoje-timedelta(days=1))

    def test_email_local_exige_equipe_e_codigo_valido_de_uso_unico(self):
        url = reverse('confirmacao_email', args=[self.pedido.pk])
        caixa = reverse('caixa_ficticia', args=[self.pedido.pk])
        self.client.force_login(self.dani)
        self.assertEqual(self.client.get(caixa).status_code, 403)
        self.client.force_login(self.equipe)
        self.assertContains(self.client.get(url), 'dani_teste@example.test')
        self.assertEqual(self.client.post(url, {'acao': 'emitir'}).status_code, 200)
        codigo = email_ficticio.ler_caixa(self.pedido)
        self.assertIsNotNone(codigo)
        self.assertNotEqual(CodigoFicticio.objects.get(pedido=self.pedido).resumo, codigo)
        self.assertContains(self.client.get(caixa), codigo)
        resposta = self.client.post(url, {'acao': 'confirmar', 'codigo': codigo})
        self.assertContains(resposta, 'Código fictício confirmado')
        self.assertFalse(email_ficticio.confirmar(self.pedido, codigo))
        self.assertIsNone(email_ficticio.ler_caixa(self.pedido))

    def test_expiracao_tentativas_e_reemissao(self):
        email_ficticio.emitir(self.pedido)
        email_ficticio.emitir(self.pedido)
        segundo = email_ficticio.ler_caixa(self.pedido)
        self.assertTrue(CodigoFicticio.objects.order_by('pk').first().cancelado)
        for _ in range(email_ficticio.MAX_TENTATIVAS):
            self.assertFalse(email_ficticio.confirmar(self.pedido, 'erro'))
        self.assertFalse(email_ficticio.confirmar(self.pedido, segundo))
        email_ficticio.emitir(self.pedido)
        terceiro = email_ficticio.ler_caixa(self.pedido)
        ultimo = CodigoFicticio.objects.filter(pedido=self.pedido).order_by('-pk').first()
        CodigoFicticio.objects.filter(pk=ultimo.pk).update(expira_em=timezone.now()-timedelta(seconds=1))
        self.assertFalse(email_ficticio.confirmar(self.pedido, terceiro))
        with self.assertRaises(ValueError):
            email_ficticio.emitir(self.pedido)
