import stat
import tempfile
from pathlib import Path
from unittest import TestCase, mock

import preparar_credencial_webhook as preparo


class CredencialLocalTest(TestCase):
    def test_gera_em_pasta_privada_e_preserva_chave_existente(self):
        with tempfile.TemporaryDirectory() as temp:
            pasta = Path(temp) / 'segredos'
            arquivo = pasta / 'webhook-teste'
            with mock.patch.object(preparo, 'PASTA', pasta), mock.patch.object(preparo, 'ARQUIVO', arquivo):
                primeira = preparo.carregar_ou_criar()
                segunda = preparo.carregar_ou_criar()
            self.assertEqual(primeira, segunda)
            self.assertGreaterEqual(len(primeira), 32)
            self.assertEqual(stat.S_IMODE(pasta.stat().st_mode), 0o700)
            self.assertEqual(stat.S_IMODE(arquivo.stat().st_mode), 0o600)

    def test_rejeita_pasta_acessivel_a_outros_usuarios(self):
        with tempfile.TemporaryDirectory() as temp:
            pasta = Path(temp) / 'aberta'
            pasta.mkdir(mode=0o755)
            with mock.patch.object(preparo, 'PASTA', pasta), mock.patch.object(preparo, 'ARQUIVO', pasta / 'x'):
                with self.assertRaises(RuntimeError):
                    preparo.carregar_ou_criar()
