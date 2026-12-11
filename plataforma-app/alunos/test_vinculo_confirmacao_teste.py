"""Vínculo de pedidos fictícios com transporte inteiramente simulado."""
from datetime import timedelta
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from . import vinculo_confirmacao_teste as servico
from .models import Acesso, ConfirmacaoRealTeste, ControleConfirmacaoTeste, PedidoFicticio, VinculoConfirmacaoPedidoTeste
from .transporte_email_teste import ConfiguracaoTeste, EnvioNaoConfirmado


class VinculoConfirmacaoTesteTest(TestCase):
    def setUp(self):
        ControleConfirmacaoTeste.objects.get_or_create(pk=1)
        usuarios = get_user_model().objects
        self.dani = usuarios.create_user(username='dani_teste')
        self.eli = usuarios.create_user(username='eli_teste')
        self.equipe = usuarios.create_user(username='equipe', is_staff=True)
        self.a = PedidoFicticio.objects.create(aluno=self.dani)
        self.b = PedidoFicticio.objects.create(aluno=self.eli)
        self.config = ConfiguracaoTeste(url='https://example.test/receber', host_autorizado='example.test',
                                        destinatario='dani_teste@example.test', chave='z'*32, habilitado=True)
        self.chave = b'k'*32
        self.enviados = []

    def emitir(self, pedido=None, responsavel=None, config=None, transporte=None):
        return servico.emitir((pedido or self.a).pk, (responsavel or self.dani).pk,
                              config or self.config, self.chave,
                              transporte or (lambda c, i, codigo: self.enviados.append(codigo)))

    def test_confirma_pedido_correto_uma_vez_sem_liberar_aluno(self):
        ident = self.emitir()
        vinculo = VinculoConfirmacaoPedidoTeste.objects.get()
        self.assertEqual(vinculo.pedido, self.a)
        self.assertNotIn(self.config.destinatario, vinculo.resumo_destino)
        self.assertTrue(servico.confirmar(self.a.pk, self.dani.pk, ident, self.enviados[0], self.chave))
        self.assertFalse(servico.confirmar(self.a.pk, self.dani.pk, ident, self.enviados[0], self.chave))
        self.a.refresh_from_db()
        self.assertIsNone(self.a.liberado_em)
        self.assertEqual(self.a.email, 'pendente')
        self.assertFalse(Acesso.objects.exists())
        with self.assertRaises(ValueError):
            self.emitir()
        self.assertEqual(len(self.enviados), 1)

    def test_codigo_e_autorizacao_nao_migram_para_outro_pedido(self):
        ident = self.emitir()
        self.assertFalse(servico.confirmar(self.b.pk, self.eli.pk, ident, self.enviados[0], self.chave))
        with self.assertRaises(PermissionError):
            servico.confirmar(self.a.pk, self.eli.pk, ident, self.enviados[0], self.chave)
        self.assertTrue(servico.confirmar(self.a.pk, self.dani.pk, ident, self.enviados[0], self.chave))

    def test_usuario_sem_acesso_ou_destino_errado_nao_enviam_nem_criam_registro(self):
        with self.assertRaises(PermissionError):
            self.emitir(responsavel=self.eli)
        with self.assertRaises(ValueError):
            self.emitir(pedido=self.b, responsavel=self.eli)
        self.assertFalse(self.enviados)
        self.assertFalse(ConfirmacaoRealTeste.objects.exists())
        self.assertFalse(VinculoConfirmacaoPedidoTeste.objects.exists())

    def test_equipe_ativa_pode_realizar_ensaio(self):
        ident = self.emitir(responsavel=self.equipe)
        self.assertTrue(servico.confirmar(self.a.pk, self.equipe.pk, ident, self.enviados[0], self.chave))

    def test_endereco_modificado_nao_confirma_codigo_anterior(self):
        ident = self.emitir()
        self.dani.username = 'outro_teste'
        self.dani.save(update_fields=['username'])
        self.assertFalse(servico.confirmar(self.a.pk, self.dani.pk, ident, self.enviados[0], self.chave))
        self.dani.username = 'dani_teste'
        self.dani.save(update_fields=['username'])
        self.assertFalse(servico.confirmar(self.a.pk, self.dani.pk, ident, self.enviados[0], self.chave))

    def test_expirado_ou_identificador_desconhecido_nao_confirmam(self):
        ident = self.emitir()
        self.assertFalse(servico.confirmar(self.a.pk, self.dani.pk, uuid4(), self.enviados[0], self.chave))
        ConfirmacaoRealTeste.objects.filter(identificador=ident).update(expira_em=timezone.now()-timedelta(seconds=1))
        self.assertFalse(servico.confirmar(self.a.pk, self.dani.pk, ident, self.enviados[0], self.chave))

    def test_erro_de_transporte_preserva_vinculo_e_bloqueia_reemissao(self):
        def falhar(config, ident, codigo):
            self.enviados.append(codigo)
            raise EnvioNaoConfirmado('Falha fictícia')
        with self.assertRaises(EnvioNaoConfirmado):
            self.emitir(transporte=falhar)
        vinculo = VinculoConfirmacaoPedidoTeste.objects.select_related('confirmacao').get()
        self.assertEqual(vinculo.confirmacao.estado, 'incerto')
        self.assertFalse(servico.confirmar(self.a.pk, self.dani.pk, vinculo.confirmacao.identificador,
                                           self.enviados[0], self.chave))
        with self.assertRaises(ValueError):
            self.emitir()
        self.assertEqual(len(self.enviados), 1)

    def test_reemissao_de_um_pedido_nao_cancela_codigo_do_outro(self):
        primeiro_a = self.emitir()
        codigo_a = self.enviados[-1]
        config_b = ConfiguracaoTeste(url='https://example.test/receber', host_autorizado='example.test',
                                     destinatario='eli_teste@example.test', chave='z'*32, habilitado=True)
        primeiro_b = self.emitir(pedido=self.b, responsavel=self.eli, config=config_b)
        codigo_b = self.enviados[-1]
        segundo_a = self.emitir()
        codigo_novo_a = self.enviados[-1]
        self.assertFalse(servico.confirmar(self.a.pk, self.dani.pk, primeiro_a, codigo_a, self.chave))
        self.assertTrue(servico.confirmar(self.b.pk, self.eli.pk, primeiro_b, codigo_b, self.chave))
        self.assertTrue(servico.confirmar(self.a.pk, self.dani.pk, segundo_a, codigo_novo_a, self.chave))

    def test_ensaio_sem_pedido_nao_cancela_codigo_vinculado(self):
        ident = self.emitir()
        codigo = self.enviados[-1]
        from . import confirmacao_real_teste
        confirmacao_real_teste.emitir(self.config, self.chave, lambda *args: None)
        self.assertTrue(servico.confirmar(self.a.pk, self.dani.pk, ident, codigo, self.chave))
