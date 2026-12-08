import io
import json
import unittest
import urllib.error
from urllib.parse import parse_qs, urlsplit

from testar_compra_eduzz import consultar, intervalo_mes


class TestarCompraEduzzTest(unittest.TestCase):
    def venda(self, ident='1', email='teste@example.test', produto='50299', status='paid'):
        return {'id': ident, 'buyer': {'email': email}, 'product': {'id': produto}, 'status': status}

    def resposta(self, total, pages, items):
        return io.BytesIO(json.dumps({'totalItems': total, 'pages': pages, 'items': items}).encode())

    def test_filtra_email_produto_mes_e_resumo_minimo(self):
        pedidos = []
        def abrir(req, timeout):
            pedidos.append(req)
            return self.resposta(1, 1, [self.venda()])
        resultado = consultar('token-teste', 'teste@example.test', '2028-02', abrir)
        self.assertEqual(dict(resultado), {'paid': 1})
        filtros = parse_qs(urlsplit(pedidos[0].full_url).query)
        self.assertEqual(filtros['productId'], ['50299'])
        self.assertEqual(filtros['buyerEmail'], ['teste@example.test'])
        self.assertIn('2028-02-29', filtros['endDate'][0])
        self.assertNotIn('teste@example.test', repr(resultado))

    def test_resultados_inconsistentes_sao_inconclusivos(self):
        casos = [self.resposta(1, 1, [self.venda(email='outro@example.test')]),
                 self.resposta(1, 1, [self.venda(produto='1')]), self.resposta(2, 1, [self.venda()]),
                 self.resposta(1, 11, [self.venda()])]
        for resposta in casos:
            with self.subTest(resposta=resposta):
                self.assertIsNone(consultar('token-teste', 'teste@example.test', '2026-12', lambda req, timeout: resposta))

    def test_paginas_completas_e_resultado_vazio(self):
        def abrir(req, timeout):
            page = parse_qs(urlsplit(req.full_url).query)['page'][0]
            return self.resposta(2, 2, [self.venda(ident=page, status='refunded' if page == '2' else 'paid')])
        self.assertEqual(dict(consultar('token', 'teste@example.test', '2026-12', abrir)), {'paid': 1, 'refunded': 1})
        self.assertEqual(dict(consultar('token', 'teste@example.test', '2026-12', lambda req, timeout: self.resposta(0, 0, []))), {})

    def test_datas_e_email_invalidos(self):
        for mes in ('2026-13', 'dezembro', '2026-00'):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                intervalo_mes(mes)
        with self.assertRaises(ValueError):
            consultar('token', 'email-invalido', '2026-12')

    def test_diagnostico_nao_inclui_segredos_nem_dados_da_venda(self):
        def falhar(req, timeout):
            raise urllib.error.HTTPError(req.full_url, 401, 'dado sensível', None, None)
        diagnostico = []
        self.assertIsNone(consultar('token-secreto', 'teste@example.test', '2026-12', falhar, diagnostico))
        self.assertEqual(diagnostico, ['A Eduzz recusou a consulta com HTTP 401.'])
        self.assertNotIn('token-secreto', str(diagnostico))
        self.assertNotIn('teste@example.test', str(diagnostico))
        diagnostico = []
        self.assertIsNone(consultar('token', 'teste@example.test', '2026-12',
                                     lambda req, timeout: self.resposta(1, 1, [self.venda(email='diferente@example.test')]), diagnostico))
        self.assertEqual(diagnostico, ['Uma venda retornada não corresponde ao produto e e-mail consultados.'])


if __name__ == '__main__':
    unittest.main()
