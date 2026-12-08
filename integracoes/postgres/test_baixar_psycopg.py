import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

spec = importlib.util.spec_from_file_location('baixar_teste', Path(__file__).with_name('baixar-psycopg-teste.py'))
modulo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modulo)


class BaixarPsycopgTest(unittest.TestCase):
    def test_verifica_hash_e_nao_sobrescreve_arquivo_divergente(self):
        conteudo, nome = b'wheel-ficticio', 'arquivo.whl'
        resumo = hashlib.sha256(conteudo).hexdigest()
        metadados = {'urls': [{'filename': nome, 'url': 'https://files.pythonhosted.org/arquivo.whl',
                              'digests': {'sha256': resumo}, 'size': len(conteudo), 'yanked': False}]}
        def resposta_metadados():
            return io.BytesIO(json.dumps(metadados).encode())
        with tempfile.TemporaryDirectory() as temp, \
             mock.patch.dict(modulo.SHA256_ESPERADO, {nome: resumo}), \
             mock.patch('builtins.print'):
            pasta = Path(temp)
            with mock.patch.object(modulo, 'abrir_https', side_effect=[resposta_metadados(), io.BytesIO(conteudo)]):
                modulo.baixar(pasta, 'ficticio', nome)
            self.assertEqual((pasta / nome).read_bytes(), conteudo)
            (pasta / nome).write_bytes(b'nao-alterar')
            with mock.patch.object(modulo, 'abrir_https', return_value=resposta_metadados()):
                with self.assertRaises(ValueError):
                    modulo.baixar(pasta, 'ficticio', nome)
            self.assertEqual((pasta / nome).read_bytes(), b'nao-alterar')

    def test_endereco_ou_hash_invalido_nao_baixa_arquivo(self):
        nome = 'arquivo.whl'
        resumo = 'a' * 64
        metadados = {'urls': [{'filename': nome, 'url': 'http://files.pythonhosted.org/arquivo.whl',
                              'digests': {'sha256': resumo}, 'size': 10, 'yanked': False}]}
        with tempfile.TemporaryDirectory() as temp, mock.patch.dict(modulo.SHA256_ESPERADO, {nome: resumo}), \
             mock.patch.object(modulo, 'abrir_https', return_value=io.BytesIO(json.dumps(metadados).encode())) as abrir:
            with self.assertRaises(ValueError):
                modulo.baixar(Path(temp), 'ficticio', nome)
            self.assertEqual(abrir.call_count, 1)
            self.assertFalse((Path(temp) / nome).exists())
