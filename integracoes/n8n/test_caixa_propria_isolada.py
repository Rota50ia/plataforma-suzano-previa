"""Verificação estática do futuro ensaio isolado; não acessa n8n ou banco."""
import json
from pathlib import Path
import unittest

PASTA = Path(__file__).resolve().parent


class CaixaPropriaIsoladaTest(unittest.TestCase):
    def test_fluxo_inativo_bloqueado_e_com_destino_proprio(self):
        fluxo = json.loads((PASTA / 'rascunho-caixa-propria-isolado.json').read_text())
        nos = {no['name']: no for no in fluxo['nodes']}
        self.assertFalse(fluxo['active'])
        self.assertTrue(all('credentials' not in no for no in fluxo['nodes']))
        self.assertIn("const DESTINO = 'DESTINATARIO_DE_TESTE_NAO_CONFIGURADO'", nos['Validar pedido']['parameters']['jsCode'])
        self.assertEqual(nos['Receber teste autenticado']['parameters']['authentication'], 'headerAuth')
        self.assertEqual(nos['Receber teste autenticado']['parameters']['path'], 'suzano-confirmacao-caixa-propria-isolado')
        self.assertIn('suzano_receptor_caixa_propria.reservar($1::uuid)', nos['Reservar identificador']['parameters']['query'])
        self.assertEqual(nos['Enviar pelo Gmail']['onError'], 'continueErrorOutput')
        self.assertEqual(fluxo['connections']['Enviar pelo Gmail']['main'][1][0]['node'], 'Responder envio incerto')
        self.assertEqual(fluxo['settings']['saveDataSuccessExecution'], 'none')
        self.assertEqual(fluxo['settings']['saveDataErrorExecution'], 'none')
        self.assertFalse(fluxo['settings']['saveManualExecutions'])

    def test_sql_isola_esquema_e_restringe_a_uma_reserva(self):
        sql = (PASTA / 'limite-caixa-propria-ensaio.sql').read_text()
        self.assertIn("current_database() <> 'suzano_plataforma_teste'", sql)
        self.assertIn("current_user <> 'suzano_plataforma_teste'", sql)
        self.assertIn('CREATE SCHEMA suzano_receptor_caixa_propria;', sql)
        self.assertNotIn('suzano_receptor_ensaio.', sql)
        self.assertIn("interval '1 hour') >= 1", sql)
        self.assertIn('SECURITY DEFINER', sql)
        self.assertIn('REVOKE ALL ON ALL TABLES IN SCHEMA suzano_receptor_caixa_propria FROM PUBLIC', sql)
        self.assertIn('GRANT EXECUTE ON FUNCTION suzano_receptor_caixa_propria.reservar(uuid) TO suzano_receptor_n8n_teste', sql)
        self.assertNotIn('GRANT SELECT', sql)
        self.assertNotIn('GRANT INSERT', sql)


if __name__ == '__main__':
    unittest.main()
