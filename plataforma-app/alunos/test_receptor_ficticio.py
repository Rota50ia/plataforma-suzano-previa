import tempfile
from pathlib import Path
from unittest import TestCase, mock
from uuid import UUID

import testar_receptor_ficticio as ensaio


class ReceptorFicticioTest(TestCase):
    def test_identificador_e_criado_e_reutilizado_no_ensaio(self):
        with tempfile.TemporaryDirectory() as temp:
            pasta = Path(temp) / 'privado'
            with mock.patch.object(ensaio, 'PASTA', pasta), mock.patch.object(ensaio, 'IDENTIFICADOR', pasta / 'id'):
                ident = ensaio.preparar_id(False)
                self.assertEqual(str(UUID(ident)), ident)
                self.assertEqual(ensaio.preparar_id(True), ident)

    def test_aceita_apenas_url_de_teste_e_envia_dados_ficticios(self):
        url = 'https://n8n.example.test/webhook-test/suzano-confirmacao-ensaio-v1'
        with mock.patch('sys.argv', ['ensaio', '--host', 'n8n.example.test']), \
             mock.patch('builtins.input', return_value=url), \
             mock.patch.object(ensaio, 'preparar_id', return_value='01234567-89ab-4def-8123-456789abcdef'), \
             mock.patch.object(ensaio, 'enviar') as enviar, mock.patch('builtins.print'):
            self.assertEqual(ensaio.main(), 0)
            config, _, codigo = enviar.call_args.args
            self.assertEqual(config.destinatario, 'aluno@example.test')
            self.assertEqual(codigo, '123456')
        with mock.patch('sys.argv', ['ensaio', '--host', 'n8n.example.test']), \
             mock.patch('builtins.input', return_value=url.replace('/webhook-test/', '/webhook/')), \
             mock.patch.object(ensaio, 'enviar') as enviar, mock.patch('builtins.print'):
            self.assertEqual(ensaio.main(), 1)
            enviar.assert_not_called()
