import io
import json
import unittest
import urllib.error
from datetime import datetime, timezone
from urllib.parse import parse_qs, urlsplit

from verificar_vendas_eduzz import URL_VENDAS, diagnosticar_vendas, verificar_vendas


class VerificarVendasEduzzTest(unittest.TestCase):
    def setUp(self):
        self.agora = datetime(2026, 12, 6, tzinfo=timezone.utc)

    def test_consulta_produto_com_acesso_somente_leitura(self):
        pedidos = []
        def abrir(req, timeout):
            pedidos.append(req)
            return io.BytesIO(json.dumps({'totalItems': 4, 'items': [{'product': {'id': '50299'}, 'buyer': {'name': 'Exemplo'}}]}).encode())
        self.assertEqual(verificar_vendas('token-ficticio', self.agora, abrir), 4)
        url = urlsplit(pedidos[0].full_url)
        self.assertEqual(url.scheme + '://' + url.netloc + url.path, URL_VENDAS)
        filtros = parse_qs(url.query)
        self.assertEqual(filtros['productId'], ['50299'])
        self.assertEqual(filtros['itemsPerPage'], ['10'])
        self.assertEqual(pedidos[0].get_method(), 'GET')

    def test_sem_vendas_e_resposta_inconsistente(self):
        self.assertEqual(verificar_vendas('teste', self.agora, lambda req, timeout: io.BytesIO(b'{"totalItems":0,"items":[]}')), 0)
        self.assertIsNone(verificar_vendas('teste', self.agora, lambda req, timeout: io.BytesIO(b'{"totalItems":1,"items":[{"product":{"id":"999"}}]}')))
        self.assertIsNone(verificar_vendas('teste', self.agora, lambda req, timeout: io.BytesIO(b'{"totalItems":1,"items":[]}')))
        self.assertIsNone(verificar_vendas('teste', self.agora, lambda req, timeout: io.BytesIO(b'{}')))

    def test_diagnostico_http_nao_expoe_resposta(self):
        def falha(req, timeout):
            raise urllib.error.HTTPError(req.full_url, 422, 'detalhe privado', {}, io.BytesIO(b'dados privados'))
        resultado, diagnostico = diagnosticar_vendas('teste', self.agora, falha)
        self.assertIsNone(resultado)
        self.assertEqual(diagnostico, 'A Eduzz respondeu com o código HTTP 422.')

    def test_diagnostico_cita_somente_categorias_conhecidas(self):
        def falha(req, timeout):
            body = b'{"message":"startDate invalid for pessoa-privada@example.com"}'
            raise urllib.error.HTTPError(req.full_url, 400, 'erro', {}, io.BytesIO(body))
        _, diagnostico = diagnosticar_vendas('token-privado', self.agora, falha)
        self.assertEqual(diagnostico, 'A Eduzz respondeu com o código HTTP 400. Parâmetros mencionados: data inicial.')
        self.assertNotIn('pessoa-privada', diagnostico)
        self.assertNotIn('token-privado', diagnostico)

    def test_tenta_formato_alternativo_quando_ha_erro_400(self):
        chamadas = []
        def abrir(req, timeout):
            chamadas.append(req)
            if len(chamadas) == 1:
                raise urllib.error.HTTPError(req.full_url, 400, 'erro', {}, io.BytesIO(b'erro'))
            return io.BytesIO(b'{"totalItems":0,"items":[]}')
        self.assertEqual(verificar_vendas('teste', self.agora, abrir), 0)
        self.assertEqual(len(chamadas), 2)
        self.assertNotIn('itemsPerPage', parse_qs(urlsplit(chamadas[1].full_url).query))


if __name__ == '__main__':
    unittest.main()
