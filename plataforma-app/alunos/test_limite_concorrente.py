import json
from threading import Barrier, Lock
from unittest import TestCase

import testar_limite_concorrente as cliente


class LimiteConcorrenteTest(TestCase):
    def test_respostas_so_sao_aceitas_quando_correspondem_ao_contrato(self):
        ident = '01234567-89ab-4def-8123-456789abcdef'
        self.assertEqual(cliente.classificar(200, json.dumps({'aceito': True, 'id': ident}).encode(), ident), 'aceito')
        self.assertEqual(cliente.classificar(200, b'{"aceito": true, "id": "outro"}', ident), 'inconclusivo')
        self.assertEqual(cliente.classificar(200, b'erro', ident), 'inconclusivo')
        self.assertEqual(cliente.classificar(429, b'{"aceito":false,"mensagem":"Limite de teste atingido"}', ident), 'limitado')
        self.assertEqual(cliente.classificar(429, b'{"aceito":true}', ident), 'inconclusivo')
        self.assertEqual(cliente.classificar(404, b'{}', ident), 'inconclusivo')

    def test_seis_pedidos_usam_identificadores_unicos_sem_repeticoes(self):
        inicio, trava, ids = Barrier(6, timeout=3), Lock(), []

        def enviar(identificador):
            with trava:
                ids.append(identificador)
                numero = len(ids)
            inicio.wait()
            return 'aceito' if numero <= 3 else 'limitado'

        resultados = cliente.ensaiar(enviar)
        self.assertEqual(len(set(ids)), 6)
        self.assertEqual(resultados.count('aceito'), 3)
        self.assertEqual(resultados.count('limitado'), 3)
