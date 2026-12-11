"""Ensaio do controlador local, exclusivamente com envio fictício."""
import tempfile
import unittest
import subprocess
import sys
from unittest.mock import Mock

from ensaio_email_proprio import ensaiar


class EnsaioEmailProprioTest(unittest.TestCase):
    def test_sucesso_reserva_e_nao_exibe_codigo(self):
        with tempfile.TemporaryDirectory() as pasta:
            mensagens, chamadas = [], []
            def emitir(config, chave):
                chamadas.append('envio fictício')
                return 'id-ficticio'
            def confirmar(identificador, codigo, chave):
                return identificador == 'id-ficticio' and codigo == '987654'
            resultado = ensaiar(pasta, None, lambda: None, emitir, confirmar,
                                lambda _: '987654', mensagens.append)
            self.assertEqual(resultado, 0)
            self.assertEqual(chamadas, ['envio fictício'])
            self.assertNotIn('987654', ' '.join(mensagens))
            self.assertEqual(ensaiar(pasta, None, lambda: None, emitir, confirmar,
                                     lambda _: '987654', mensagens.append), 1)
            self.assertEqual(chamadas, ['envio fictício'])

    def test_falha_ou_interrupcao_nunca_dispara_repeticao(self):
        for erro in (TimeoutError('privado fictício'), KeyboardInterrupt()):
            with self.subTest(erro=type(erro).__name__), tempfile.TemporaryDirectory() as pasta:
                mensagens = []
                emitir = Mock(side_effect=erro)
                self.assertEqual(ensaiar(pasta, None, lambda: None, emitir, Mock(), Mock(), mensagens.append), 1)
                self.assertEqual(ensaiar(pasta, None, lambda: None, emitir, Mock(), Mock(), mensagens.append), 1)
                self.assertEqual(emitir.call_count, 1)
                self.assertNotIn('privado fictício', ' '.join(mensagens))

    def test_falha_de_preparacao_bloqueia_envio_e_repeticao(self):
        with tempfile.TemporaryDirectory() as pasta:
            emitir, mensagens = Mock(), []
            preparar = Mock(side_effect=RuntimeError('falha'))
            self.assertEqual(ensaiar(pasta, None, preparar, emitir, Mock(), Mock(), mensagens.append), 1)
            self.assertEqual(ensaiar(pasta, None, preparar, emitir, Mock(), Mock(), mensagens.append), 1)
            emitir.assert_not_called()
            preparar.assert_called_once()

    def test_programa_completo_usa_banco_privado_e_transporte_ficticio(self):
        script = r'''
import os, sqlite3, sys
from pathlib import Path
from unittest.mock import patch
import ensaio_email_proprio as programa
import testar_rascunho_bloqueado as credenciais
import django.core.management as gerenciamento

programa.PASTA = Path(sys.argv[1])
codigo_gerado = []
original = gerenciamento.call_command
def migrar_e_simular(*args, **kwargs):
    resultado = original(*args, **kwargs)
    from alunos import confirmacao_real_teste as servico
    emitir_real = servico.emitir
    def emitir_ficticio(config, chave):
        return emitir_real(config, chave, lambda c, i, codigo: codigo_gerado.append(codigo))
    servico.emitir = emitir_ficticio
    return resultado

with patch.object(sys.stdin, 'isatty', return_value=True), \
     patch.object(sys, 'argv', ['ensaio_email_proprio.py', '--executar-apos-revisao']), \
     patch.object(credenciais, 'carregar_chave', return_value='x' * 32), \
     patch.object(gerenciamento, 'call_command', side_effect=migrar_e_simular), \
     patch.object(programa.getpass, 'getpass', side_effect=lambda _: codigo_gerado[-1]):
    assert programa.main() == 0
    assert programa.main() == 1

banco = programa.PASTA / 'ensaio-email-proprio.sqlite3'
assert banco.stat().st_mode & 0o777 == 0o600
with sqlite3.connect(banco) as conexao:
    resumo, estado = conexao.execute('SELECT resumo, estado FROM alunos_confirmacaorealteste').fetchone()
assert estado == 'confirmado' and codigo_gerado[0] != resumo
assert len(codigo_gerado) == 1
'''
        with tempfile.TemporaryDirectory() as pasta:
            resultado = subprocess.run([sys.executable, '-c', script, pasta], capture_output=True, text=True,
                                       timeout=30)
            self.assertEqual(resultado.returncode, 0, resultado.stderr)


if __name__ == '__main__':
    unittest.main()
