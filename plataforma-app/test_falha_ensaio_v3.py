"""Verifica o ensaio fictício sem acessar n8n ou Gmail."""
import contextlib
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import testar_falha_ensaio_v3 as cliente


class EnsaioFalhaV3Test(unittest.TestCase):
    def test_fluxo_isolado_encaminha_falha_para_resposta_segura(self):
        arquivo = Path(__file__).resolve().parent.parent / 'integracoes/n8n/ensaio-v3-falha-sem-email.json'
        fluxo = json.loads(arquivo.read_text(encoding='utf-8'))
        nos = {no['name']: no for no in fluxo['nodes']}
        self.assertFalse(fluxo['active'])
        self.assertTrue(all('credentials' not in no for no in fluxo['nodes']))
        self.assertFalse(any(no['type'] in ('n8n-nodes-base.httpRequest', 'n8n-nodes-base.gmail')
                             for no in fluxo['nodes']))
        self.assertEqual(nos['Receber teste autenticado']['parameters']['path'],
                         'suzano-confirmacao-ensaio-v3-falha')
        self.assertEqual(nos['Receber teste autenticado']['parameters']['authentication'], 'headerAuth')
        self.assertEqual(nos['Simular envio']['onError'], 'continueErrorOutput')
        self.assertEqual(fluxo['connections']['Simular envio']['main'][1][0]['node'],
                         'Responder envio incerto')
        resposta = nos['Responder envio incerto']['parameters']
        self.assertEqual(resposta['options']['responseCode'], 503)
        self.assertEqual(json.loads(resposta['responseBody']),
                         {'aceito': False, 'mensagem': 'Envio nao confirmado'})

    def test_repete_identificador_apenas_apos_falha_esperada_e_intervencao(self):
        respostas = [(503, {'aceito': False, 'mensagem': 'Envio nao confirmado'}),
                     (409, {'aceito': False, 'mensagem': 'Reserva nao confirmada'})]
        with patch.object(cliente, 'solicitar', side_effect=respostas) as solicitar, \
             patch('builtins.input', return_value='') as continuar, \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cliente.main(), 0)
        self.assertEqual(solicitar.call_count, 2)
        self.assertEqual(solicitar.call_args_list[0], solicitar.call_args_list[1])
        continuar.assert_called_once()

    def test_resposta_inconclusiva_ou_interrupcao_nao_repetem(self):
        for resposta, interrupcao in [((429, {}), False),
                                      ((503, {'aceito': False, 'mensagem': 'Envio nao confirmado'}), True)]:
            with self.subTest(resposta=resposta, interrupcao=interrupcao), \
                 patch.object(cliente, 'solicitar', return_value=resposta) as solicitar, \
                 patch('builtins.input', side_effect=EOFError if interrupcao else None), \
                 contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(cliente.main(), 1)
            self.assertEqual(solicitar.call_count, 1)


if __name__ == '__main__':
    unittest.main()
