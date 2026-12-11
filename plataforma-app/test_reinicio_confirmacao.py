"""Reinício real em processos separados, com SQLite temporário e transporte fictício."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


RAIZ = Path(__file__).resolve().parent
PREPARAR = '''
import os, sys
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
from django.conf import settings
settings.DATABASES['default']['NAME'] = sys.argv[1]
import django
django.setup()
'''
CONFIG = '''
from alunos.confirmacao_real_teste import emitir, confirmar
from alunos.models import ConfirmacaoRealTeste
from alunos.transporte_email_teste import ConfiguracaoTeste, EnvioNaoConfirmado
from unittest.mock import patch
config = ConfiguracaoTeste(url='https://example.test/receber', host_autorizado='example.test',
    destinatario='aluno@example.test', chave='segredo-' * 6, habilitado=True)
chave = b'k' * 32
'''


class ReinicioConfirmacaoTest(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory(prefix='suzano-reinicio-')
        self.addCleanup(self.pasta.cleanup)
        self.banco = str(Path(self.pasta.name) / 'teste.sqlite3')
        self.executar("from django.core.management import call_command\ncall_command('migrate', verbosity=0)\n")

    def executar(self, codigo, esperado=0):
        resultado = subprocess.run(
            [sys.executable, '-c', PREPARAR + codigo, self.banco], cwd=RAIZ,
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(resultado.returncode, esperado, resultado.stderr)

    def verificar_reinicio(self, estado):
        self.executar(CONFIG + '''
registro = ConfirmacaoRealTeste.objects.get()
assert registro.estado == sys.argv[2]
assert not confirmar(registro.identificador, '123456', chave)
def nao_enviar(*args):
    raise AssertionError('Nova tentativa de envio não deveria ocorrer')
try:
    emitir(config, chave, nao_enviar)
except ValueError:
    pass
else:
    raise AssertionError('A emissão após reinício deveria estar bloqueada')
assert ConfirmacaoRealTeste.objects.count() == 1
'''.replace('sys.argv[2]', repr(estado)))

    def test_encerramento_abrupto_durante_envio_bloqueia_apos_reinicio(self):
        self.executar(CONFIG + '''
def transporte(*args):
    os._exit(73)
with patch('alunos.confirmacao_real_teste.secrets.randbelow', return_value=123456):
    emitir(config, chave, transporte)
''', esperado=73)
        self.verificar_reinicio('enviando')

    def test_envio_incerto_bloqueia_apos_reinicio(self):
        self.executar(CONFIG + '''
def transporte(*args):
    raise EnvioNaoConfirmado('Falha fictícia')
try:
    with patch('alunos.confirmacao_real_teste.secrets.randbelow', return_value=123456):
        emitir(config, chave, transporte)
except EnvioNaoConfirmado:
    pass
else:
    raise AssertionError('Falha simulada não ocorreu')
''')
        self.verificar_reinicio('incerto')


if __name__ == '__main__':
    unittest.main()
