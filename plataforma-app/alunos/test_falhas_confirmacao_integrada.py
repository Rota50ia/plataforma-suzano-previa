"""Cenários locais de falha entre emissão e transporte, sem rede ou e-mail."""
import json
import io
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest.mock import Mock
from urllib.error import HTTPError

from django.test import TestCase

from . import confirmacao_real_teste as servico
from .models import ConfirmacaoRealTeste, ControleConfirmacaoTeste
from .transporte_email_teste import ConfiguracaoTeste, EnvioNaoConfirmado, enviar


class FalhasConfirmacaoIntegradaTest(TestCase):
    def setUp(self):
        ControleConfirmacaoTeste.objects.get_or_create(pk=1)
        self.config = ConfiguracaoTeste(
            url='https://example.test/receber', host_autorizado='example.test',
            destinatario='aluno@example.test', chave='segredo-' * 6, habilitado=True,
        )
        self.chave = b'k' * 32

    def test_timeout_apos_recebimento_ficticio_bloqueia_confirmacao_e_reemissao(self):
        pedidos = []

        def receptor_recebe_mas_resposta_expira(req, timeout):
            pedidos.append(req)
            raise TimeoutError('resposta fictícia perdida')

        def transporte(config, identificador, codigo):
            enviar(config, identificador, codigo, abrir=receptor_recebe_mas_resposta_expira)

        with self.assertRaises(EnvioNaoConfirmado):
            servico.emitir(self.config, self.chave, transporte)
        registro = ConfirmacaoRealTeste.objects.get()
        self.assertEqual(registro.estado, 'incerto')
        corpo = json.loads(pedidos[0].data)
        self.assertFalse(servico.confirmar(registro.identificador, corpo['codigo'], self.chave))
        with self.assertRaisesMessage(ValueError, 'envio de teste incerto'):
            servico.emitir(self.config, self.chave, transporte)
        self.assertEqual(len(pedidos), 1)

    def test_interrupcao_durante_transporte_mantem_bloqueio_de_emissao(self):
        transporte = Mock(side_effect=KeyboardInterrupt)
        with self.assertRaises(KeyboardInterrupt):
            servico.emitir(self.config, self.chave, transporte)
        self.assertEqual(ConfirmacaoRealTeste.objects.get().estado, 'enviando')
        with self.assertRaisesMessage(ValueError, 'em andamento'):
            servico.emitir(self.config, self.chave, transporte)
        transporte.assert_called_once()

    def test_processamento_tardio_apos_timeout_nao_libera_nova_emissao(self):
        iniciou, liberar = Event(), Event()
        recebido, chamadas = [], []

        def receptor_tardio(corpo):
            recebeu = json.loads(corpo)
            iniciou.set()
            if not liberar.wait(5):
                raise AssertionError('O receptor fictício não foi liberado.')
            recebido.append(recebeu['id'])

        with ThreadPoolExecutor(max_workers=1) as executor:
            def abrir(req, timeout):
                chamadas.append(req)
                trabalho = executor.submit(receptor_tardio, req.data)
                self.assertTrue(iniciou.wait(5))
                self.addCleanup(lambda: trabalho.result(timeout=5))
                raise TimeoutError('resposta fictícia perdida')

            def transporte(config, identificador, codigo):
                enviar(config, identificador, codigo, abrir=abrir)

            try:
                with self.assertRaises(EnvioNaoConfirmado):
                    servico.emitir(self.config, self.chave, transporte)
                registro = ConfirmacaoRealTeste.objects.get()
                self.assertEqual(registro.estado, 'incerto')
                liberar.set()
            finally:
                liberar.set()

        self.assertEqual(recebido, [str(registro.identificador)])
        registro.refresh_from_db()
        self.assertEqual(registro.estado, 'incerto')
        with self.assertRaisesMessage(ValueError, 'envio de teste incerto'):
            servico.emitir(self.config, self.chave, transporte)
        self.assertEqual(len(chamadas), 1)

    def test_respostas_invalidas_nao_confirmam_nem_revelam_dados(self):
        class Resposta(io.BytesIO):
            status = 200

        respostas = (
            b'nao e json',
            b'{"aceito":true,"id":"outro"}',
            b'{"aceito":false}',
            b'x' * 4097,
            None,
        )
        for resposta in respostas:
            with self.subTest(resposta='erro HTTP' if resposta is None else len(resposta)):
                ConfirmacaoRealTeste.objects.all().delete()
                pedidos = []

                def abrir(req, timeout):
                    pedidos.append(req)
                    if resposta is None:
                        raise HTTPError(req.full_url, 503, 'conteudo-privado-ficticio', None, None)
                    return Resposta(resposta)

                def transporte(config, identificador, codigo):
                    enviar(config, identificador, codigo, abrir=abrir)

                with self.assertRaises(EnvioNaoConfirmado) as erro:
                    servico.emitir(self.config, self.chave, transporte)
                corpo = json.loads(pedidos[0].data)
                registro = ConfirmacaoRealTeste.objects.get()
                self.assertEqual(registro.estado, 'incerto')
                self.assertFalse(servico.confirmar(registro.identificador, corpo['codigo'], self.chave))
                for dado in (corpo['codigo'], self.config.destinatario, self.config.chave,
                             'conteudo-privado-ficticio'):
                    self.assertNotIn(dado, str(erro.exception))
                with self.assertRaisesMessage(ValueError, 'envio de teste incerto'):
                    servico.emitir(self.config, self.chave, transporte)
                self.assertEqual(len(pedidos), 1)
