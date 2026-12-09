from datetime import timedelta
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Event, Lock
from django.db import DatabaseError, close_old_connections
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from . import confirmacao_real_teste as servico
from .models import ConfirmacaoRealTeste, ControleConfirmacaoTeste
from .transporte_email_teste import ConfiguracaoInvalida, ConfiguracaoTeste, EnvioNaoConfirmado


class ConfirmacaoControladaTest(TestCase):
    def setUp(self):
        # Com --keepdb, o flush de TransactionTestCase pode ter removido a linha
        # criada pela migration durante uma execução anterior da suíte.
        ControleConfirmacaoTeste.objects.get_or_create(pk=1)
        self.config = ConfiguracaoTeste(url='https://example.test/receber', host_autorizado='example.test',
                                        destinatario='aluno@example.test', chave='segredo-'*6, habilitado=True)
        self.chave = b'k' * 32
        self.enviados = []

    def transporte(self, config, identificador, codigo):
        self.enviados.append((identificador, codigo))

    def test_codigo_confirmado_uma_vez_sem_conceder_acesso(self):
        ident = servico.emitir(self.config, self.chave, self.transporte)
        codigo = self.enviados[0][1]
        registro = ConfirmacaoRealTeste.objects.get(identificador=ident)
        self.assertNotEqual(registro.resumo, codigo)
        self.assertTrue(servico.confirmar(ident, codigo, self.chave))
        self.assertFalse(servico.confirmar(ident, codigo, self.chave))
        registro.refresh_from_db()
        self.assertEqual(registro.estado, 'confirmado')

    def test_codigo_anterior_expira_ou_e_invalidado(self):
        primeiro = servico.emitir(self.config, self.chave, self.transporte)
        codigo = self.enviados[-1][1]
        segundo = servico.emitir(self.config, self.chave, self.transporte)
        self.assertFalse(servico.confirmar(primeiro, codigo, self.chave))
        registro = ConfirmacaoRealTeste.objects.get(identificador=segundo)
        registro.expira_em = timezone.now() - timedelta(seconds=1)
        registro.save(update_fields=['expira_em'])
        self.assertFalse(servico.confirmar(segundo, self.enviados[-1][1], self.chave))

    def test_tentativas_limitadas_e_falha_nao_repete(self):
        ident = servico.emitir(self.config, self.chave, self.transporte)
        for _ in range(servico.MAX_TENTATIVAS):
            self.assertFalse(servico.confirmar(ident, 'incorreto', self.chave))
        self.assertFalse(servico.confirmar(ident, self.enviados[-1][1], self.chave))
        chamadas = []
        def falhar(*args):
            chamadas.append(1)
            raise EnvioNaoConfirmado('falha controlada')
        with self.assertRaises(EnvioNaoConfirmado):
            servico.emitir(self.config, self.chave, falhar)
        self.assertEqual(len(chamadas), 1)
        self.assertEqual(ConfirmacaoRealTeste.objects.order_by('-criado_em').first().estado, 'incerto')

    def test_chave_curta_impede_envio(self):
        with self.assertRaises(ConfiguracaoInvalida):
            servico.emitir(self.config, b'curta', self.transporte)
        self.assertFalse(self.enviados)

    def test_envio_incerto_bloqueia_nova_emissao_sem_novo_transporte(self):
        chamadas = []

        def falhar(*args):
            chamadas.append(1)
            raise EnvioNaoConfirmado('falha controlada')

        with self.assertRaises(EnvioNaoConfirmado):
            servico.emitir(self.config, self.chave, falhar)
        with self.assertRaisesMessage(ValueError, 'envio de teste incerto'):
            servico.emitir(self.config, self.chave, self.transporte)
        self.assertEqual(len(chamadas), 1)
        self.assertFalse(self.enviados)
        self.assertEqual(ConfirmacaoRealTeste.objects.count(), 1)

    def test_limite_de_emissoes_nao_chama_transporte_novamente(self):
        for _ in range(servico.MAX_EMISSOES_HORA):
            servico.emitir(self.config, self.chave, self.transporte)
        with self.assertRaises(ValueError):
            servico.emitir(self.config, self.chave, self.transporte)
        self.assertEqual(len(self.enviados), servico.MAX_EMISSOES_HORA)

    def test_bloqueia_nova_emissao_enquanto_um_envio_esta_em_andamento(self):
        def durante_envio(config, identificador, codigo):
            with self.assertRaisesMessage(ValueError, 'em andamento'):
                servico.emitir(config, self.chave, self.transporte)
            self.enviados.append((identificador, codigo))

        ident = servico.emitir(self.config, self.chave, durante_envio)
        self.assertEqual(len(self.enviados), 1)
        self.assertEqual(ConfirmacaoRealTeste.objects.get(identificador=ident).estado, 'aceito')

    def test_controle_ausente_impede_envio(self):
        ControleConfirmacaoTeste.objects.all().delete()
        with self.assertRaises(ConfiguracaoInvalida):
            servico.emitir(self.config, self.chave, self.transporte)
        self.assertFalse(self.enviados)


class ConcorrenciaConfirmacaoControladaTest(TransactionTestCase):
    def setUp(self):
        ControleConfirmacaoTeste.objects.get_or_create(pk=1)

    def test_pedidos_simultaneos_nao_disparam_dois_envios(self):
        config = ConfiguracaoTeste(url='https://example.test/receber', host_autorizado='example.test',
                                   destinatario='aluno@example.test', chave='segredo-' * 6, habilitado=True)
        inicio, entrou, terminou_outro, liberar = Barrier(2, timeout=5), Event(), Event(), Event()
        chamadas, trava = [], Lock()

        def transporte(*args):
            with trava:
                chamadas.append(1)
            entrou.set()
            if not liberar.wait(5):
                raise RuntimeError('O teste de concorrência expirou.')

        def executar():
            close_old_connections()
            try:
                inicio.wait()
                servico.emitir(config, b'k' * 32, transporte)
                return 'aceito'
            except (DatabaseError, ValueError):
                terminou_outro.set()
                return 'bloqueado'
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as executor:
            resultados = [executor.submit(executar) for _ in range(2)]
            try:
                self.assertTrue(entrou.wait(5), 'Nenhum envio foi iniciado.')
                self.assertTrue(terminou_outro.wait(5), 'A segunda emissão não foi bloqueada.')
            finally:
                liberar.set()
            self.assertCountEqual([resultado.result(timeout=5) for resultado in resultados], ['aceito', 'bloqueado'])
        self.assertEqual(len(chamadas), 1)

    def test_codigo_simultaneo_nao_pode_ser_confirmado_duas_vezes(self):
        config = ConfiguracaoTeste(url='https://example.test/receber', host_autorizado='example.test',
                                   destinatario='aluno@example.test', chave='segredo-' * 6, habilitado=True)
        codigos = []
        ident = servico.emitir(config, b'k' * 32, lambda config, ident, codigo: codigos.append(codigo))
        inicio = Barrier(2, timeout=5)

        def confirmar():
            close_old_connections()
            try:
                inicio.wait()
                return servico.confirmar(ident, codigos[0], b'k' * 32)
            except DatabaseError:
                return False
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as executor:
            resultados = list(executor.map(lambda _: confirmar(), range(2)))
        self.assertEqual(resultados.count(True), 1)
        self.assertEqual(resultados.count(False), 1)
