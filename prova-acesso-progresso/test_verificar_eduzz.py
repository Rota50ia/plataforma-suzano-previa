import io
import unittest
import urllib.error

from verificar_eduzz import URL_CONTA, verificar


class VerificacaoEduzzTest(unittest.TestCase):
    def test_consulta_somente_conta_e_nao_exibe_token(self):
        pedidos = []
        def abrir(req, timeout):
            pedidos.append(req)
            return io.BytesIO(b'{"id":"conta-ficticia"}')
        self.assertTrue(verificar('token-ficticio', abrir))
        self.assertEqual(pedidos[0].full_url, URL_CONTA)
        self.assertEqual(pedidos[0].get_method(), 'GET')
        self.assertEqual(pedidos[0].get_header('Authorization'), 'Bearer token-ficticio')

    def test_resposta_invalida_e_erro_nao_sao_sucesso(self):
        self.assertFalse(verificar('teste', lambda req, timeout: io.BytesIO(b'{}')))
        def falha(req, timeout):
            raise urllib.error.URLError('erro fictício')
        self.assertFalse(verificar('teste', falha))
        with self.assertRaises(ValueError):
            verificar('token\ninvalido', falha)
