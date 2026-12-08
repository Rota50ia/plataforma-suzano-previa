import io
import json
from dataclasses import replace
from unittest import TestCase
from urllib.error import HTTPError, URLError
from uuid import uuid4

from .transporte_email_teste import ConfiguracaoInvalida, ConfiguracaoTeste, EnvioNaoConfirmado, enviar


class Resposta(io.BytesIO):
    status = 200


class TransporteEmailTeste(TestCase):
    def setUp(self):
        self.identificador = str(uuid4())
        self.config = ConfiguracaoTeste(url='https://example.test/webhook/receber', host_autorizado='example.test',
                                        destinatario='aluno@example.test', chave='segredo-' * 6, habilitado=True)

    def test_solicitacao_autenticada_e_resposta_correspondente(self):
        requisicoes = []

        def abrir(req, timeout):
            requisicoes.append(req)
            self.assertEqual(timeout, 15)
            self.assertEqual(req.get_method(), 'POST')
            self.assertEqual(json.loads(req.data), {'id': self.identificador, 'codigo': '123456',
                                                    'destinatario': 'aluno@example.test'})
            self.assertEqual(req.get_header('Authorization'), 'Bearer ' + self.config.chave)
            return Resposta(json.dumps({'aceito': True, 'id': self.identificador}).encode())

        enviar(self.config, self.identificador, '123456', abrir)
        self.assertEqual(len(requisicoes), 1)
        self.assertNotIn(self.config.chave, repr(self.config))
        self.assertNotIn(self.config.destinatario, repr(self.config))

    def test_restricoes_sao_validadas_antes_da_rede(self):
        configs = [replace(self.config, habilitado=False), replace(self.config, url='http://example.test/x'),
                   replace(self.config, url='https://outro.example.test/x'),
                   replace(self.config, url='https://example.test:abc/x'),
                   replace(self.config, url='https://example.test/x?segredo=1'),
                   replace(self.config, chave='curta'), replace(self.config, destinatario='invalido')]
        for config in configs:
            with self.subTest(config=config), self.assertRaises(ConfiguracaoInvalida):
                enviar(config, self.identificador, '123456', lambda *a, **k: self.fail('Não deveria chamar a rede.'))
        with self.assertRaises(ConfiguracaoInvalida):
            enviar(self.config, self.identificador, 'não é código')

    def test_nao_repete_nem_revela_dados_em_falhas(self):
        chamadas = []
        def abrir(req, timeout):
            chamadas.append(1)
            raise URLError('segredo e conteúdo não devem aparecer')
        with self.assertRaises(EnvioNaoConfirmado) as erro:
            enviar(self.config, self.identificador, '123456', abrir)
        self.assertEqual(len(chamadas), 1)
        self.assertNotIn('segredo', str(erro.exception))
        self.assertNotIn('123456', str(erro.exception))
        with self.assertRaises(EnvioNaoConfirmado):
            enviar(self.config, self.identificador, '123456', lambda *a, **k: Resposta(b'{"aceito":true,"id":"outro"}'))

    def test_codigo_http_e_exibido_sem_cabecalho_ou_url(self):
        def abrir(req, timeout):
            raise HTTPError(req.full_url, 401, 'sem autorização', None, None)
        with self.assertRaises(EnvioNaoConfirmado) as erro:
            enviar(self.config, self.identificador, '123456', abrir)
        self.assertEqual(str(erro.exception), 'O receptor respondeu com HTTP 401.')
        self.assertNotIn(self.config.chave, str(erro.exception))

    def test_respostas_do_ensaio_e_tempo_esgotado_nao_confirmam_nem_repetem(self):
        for codigo_http in (400, 409, 503):
            chamadas = []
            def abrir(req, timeout):
                chamadas.append(1)
                raise HTTPError(req.full_url, codigo_http, 'falha fictícia', None, None)
            with self.subTest(status=codigo_http), self.assertRaises(EnvioNaoConfirmado):
                enviar(self.config, self.identificador, '123456', abrir)
            self.assertEqual(len(chamadas), 1)

        chamadas = []
        def expirar(req, timeout):
            chamadas.append(1)
            raise TimeoutError('conteúdo privado não deve aparecer')
        with self.assertRaises(EnvioNaoConfirmado) as erro:
            enviar(self.config, self.identificador, '123456', expirar)
        self.assertEqual(len(chamadas), 1)
        self.assertNotIn('conteúdo privado', str(erro.exception))
        with self.assertRaises(EnvioNaoConfirmado):
            enviar(self.config, self.identificador, '123456', lambda *a, **k: Resposta(b'erro do fluxo'))
