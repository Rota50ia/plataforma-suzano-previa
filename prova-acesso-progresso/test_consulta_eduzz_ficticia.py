import unittest
from datetime import datetime, timezone

from consulta_eduzz_ficticia import ConsultaInconclusiva, consultar_vendas_ficticias


class ConsultaEduzzFicticiaTest(unittest.TestCase):
    def setUp(self):
        self.inicio = datetime(2020, 1, 1, tzinfo=timezone.utc)
        self.fim = datetime(2026, 12, 6, tzinfo=timezone.utc)

    def consultar(self, transporte, email='comprador@example.test', **kwargs):
        return consultar_vendas_ficticias(transporte, email, self.inicio, self.fim, **kwargs)

    def test_paginacao_filtros_e_saida_minima(self):
        chamadas = []
        def transportar(filtros):
            chamadas.append(filtros)
            return {'pages': 2, 'items': [{'id': str(filtros['page']), 'product': {'id': 50299},
                    'status': 'paid' if filtros['page'] == 1 else 'refunded',
                    'buyer': {'name': 'Não deve aparecer'}, 'paidAt': None}]}
        resultado = self.consultar(transportar)
        self.assertEqual([x['page'] for x in chamadas], [1, 2])
        self.assertEqual(chamadas[0]['productId'], '50299')
        self.assertEqual([v['status'] for v in resultado['vendas']], ['paid', 'refunded'])
        self.assertNotIn('buyer', resultado['vendas'][0])
        self.assertEqual(resultado['conclusao'], 'revisao_humana')

    def test_sem_venda_nao_conclui_inelegibilidade(self):
        resultado = self.consultar(lambda _: {'pages': 0, 'items': []})
        self.assertEqual(resultado['vendas'], [])
        self.assertEqual(resultado['conclusao'], 'revisao_humana')

    def test_falhas_nunca_sao_confundidas_com_ausencia_de_venda(self):
        exemplos = [lambda _: {}, lambda _: {'pages': 1, 'items': [{'id': '1', 'status': 'paid', 'product': {'id': 123}}]},
                    lambda _: {'pages': 2, 'items': []}]
        for transporte in exemplos:
            with self.subTest(transporte=transporte), self.assertRaises(ConsultaInconclusiva):
                self.consultar(transporte, limite_paginas=1)

    def test_nao_aceita_email_real_ou_intervalo_sem_fuso(self):
        with self.assertRaises(ValueError):
            self.consultar(lambda _: {}, email='pessoa@dominio.com')
        with self.assertRaises(ValueError):
            consultar_vendas_ficticias(lambda _: {}, 'teste@example.test', datetime(2020, 1, 1), self.fim)


if __name__ == '__main__':
    unittest.main()
