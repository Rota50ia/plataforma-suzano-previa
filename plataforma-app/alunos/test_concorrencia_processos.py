"""Ensaios multiprocesso, executados somente no PostgreSQL dedicado de teste."""
import multiprocessing
from queue import Empty
from unittest import skipUnless

from django.conf import settings
from django.db import connection
from django.test import TransactionTestCase

from . import confirmacao_real_teste as servico
from .models import ControleConfirmacaoTeste
from .processos_confirmacao_teste import confirmar, emitir
from .transporte_email_teste import ConfiguracaoTeste


@skipUnless(connection.vendor == 'postgresql', 'Requer PostgreSQL isolado de teste')
class ConcorrenciaEntreProcessosTest(TransactionTestCase):
    def setUp(self):
        banco = settings.DATABASES['default']
        if (banco['NAME'] != 'suzano_plataforma_teste' or banco['USER'] != 'suzano_plataforma_teste'
                or banco['HOST'] != '127.0.0.1' or str(banco['PORT']) != '15432'):
            self.fail('Banco diferente do banco isolado de teste.')
        ControleConfirmacaoTeste.objects.get_or_create(pk=1)
        self.ctx = multiprocessing.get_context('spawn')

    def executar_processos(self, funcao, argumentos, depois_de_iniciar=None):
        processos = [self.ctx.Process(target=funcao, args=args) for args in argumentos]
        try:
            for processo in processos:
                processo.start()
            if depois_de_iniciar:
                depois_de_iniciar()
            for processo in processos:
                processo.join(30)
                self.assertFalse(processo.is_alive(), 'Um processo de teste não terminou.')
                self.assertEqual(processo.exitcode, 0)
        finally:
            for processo in processos:
                if processo.is_alive():
                    processo.terminate()
                    processo.join(5)

    def test_duas_emissoes_em_processos_separados(self):
        inicio, iniciou, terminou, liberar = self.ctx.Barrier(2), self.ctx.Event(), self.ctx.Event(), self.ctx.Event()
        resultados = self.ctx.Queue()
        argumentos = [(inicio, iniciou, terminou, liberar, resultados)] * 2

        def observar():
            try:
                self.assertTrue(iniciou.wait(20), 'Nenhum envio fictício foi iniciado.')
                self.assertTrue(terminou.wait(20), 'A emissão concorrente não foi bloqueada.')
            finally:
                liberar.set()

        self.executar_processos(emitir, argumentos, observar)
        try:
            self.assertCountEqual([resultados.get(timeout=5), resultados.get(timeout=5)], ['aceito', 'bloqueado'])
        except Empty:
            self.fail('Um processo não devolveu resultado.')

    def test_duas_confirmacoes_em_processos_separados(self):
        config = ConfiguracaoTeste(url='https://example.test/receber', host_autorizado='example.test',
                                   destinatario='aluno@example.test', chave='segredo-' * 6, habilitado=True)
        codigos = []
        identificador = servico.emitir(config, b'k' * 32, lambda config, ident, codigo: codigos.append(codigo))
        inicio, resultados = self.ctx.Barrier(2), self.ctx.Queue()
        argumentos = [(inicio, str(identificador), codigos[0], resultados)] * 2
        self.executar_processos(confirmar, argumentos)
        try:
            self.assertCountEqual([resultados.get(timeout=5), resultados.get(timeout=5)], [True, False])
        except Empty:
            self.fail('Um processo não devolveu resultado.')
