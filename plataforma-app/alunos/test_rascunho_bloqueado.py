import os
from pathlib import Path
import tempfile
from unittest import TestCase, mock

import testar_rascunho_bloqueado as teste
from alunos.transporte_email_teste import EnvioNaoConfirmado


class RascunhoBloqueadoTest(TestCase):
    def test_chave_existente_e_lida_sem_criar_arquivo(self):
        with tempfile.TemporaryDirectory() as temp:
            pasta = Path(temp) / 'privado'
            pasta.mkdir(mode=0o700)
            arquivo = pasta / 'chave'
            with mock.patch.object(teste, 'PASTA', pasta), mock.patch.object(teste, 'ARQUIVO', arquivo):
                with self.assertRaises(OSError):
                    teste.carregar_chave()
                self.assertFalse(arquivo.exists())
                arquivo.write_text('x' * 48, encoding='ascii')
                os.chmod(arquivo, 0o600)
                self.assertEqual(teste.carregar_chave(), 'x' * 48)
                os.chmod(arquivo, 0o644)
                with self.assertRaises(ValueError):
                    teste.carregar_chave()

    def test_teste_usa_destinatario_ficticio_sem_revelar_chave(self):
        chave = 'segredo-ficticio-' * 4
        with mock.patch.object(teste, 'carregar_chave', return_value=chave), \
             mock.patch.object(teste, 'enviar', side_effect=EnvioNaoConfirmado('O receptor respondeu com HTTP 403.')) as envio, \
             mock.patch('builtins.print') as saida:
            self.assertEqual(teste.main(), 0)
            self.assertEqual(envio.call_count, 1)
            self.assertEqual(envio.call_args.args[0].destinatario, 'aluno@example.test')
            self.assertNotIn(chave, str(saida.call_args_list))

    def test_aceitacao_inesperada_interrompe(self):
        with mock.patch.object(teste, 'carregar_chave', return_value='x' * 48), \
             mock.patch.object(teste, 'enviar'), mock.patch('builtins.print'):
            self.assertEqual(teste.main(), 1)

    def test_v2_tem_caminho_de_teste_fixo(self):
        with mock.patch.object(teste, 'carregar_chave', return_value='x' * 48), \
             mock.patch.object(teste, 'enviar', side_effect=EnvioNaoConfirmado('HTTP 400')) as envio, \
             mock.patch('builtins.print'):
            self.assertEqual(teste.main('v2'), 0)
            self.assertTrue(envio.call_args.args[0].url.endswith('/webhook-test/suzano-confirmacao-controlada-v2'))

    def test_v3_tem_caminho_de_teste_fixo(self):
        with mock.patch.object(teste, 'carregar_chave', return_value='x' * 48), \
             mock.patch.object(teste, 'enviar', side_effect=EnvioNaoConfirmado('HTTP 400')) as envio, \
             mock.patch('builtins.print'):
            self.assertEqual(teste.main('v3'), 0)
            self.assertTrue(envio.call_args.args[0].url.endswith('/webhook-test/suzano-confirmacao-controlada-v3'))
