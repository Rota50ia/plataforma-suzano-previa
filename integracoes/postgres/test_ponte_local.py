import importlib.util
from pathlib import Path
import subprocess
import unittest
from unittest import mock

ARQUIVO = Path(__file__).with_name('ponte-local-teste.py')
spec = importlib.util.spec_from_file_location('ponte_teste', ARQUIVO)
ponte = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ponte)


class PonteLocalTest(unittest.TestCase):
    def test_exige_um_unico_conteiner_e_pid_valido(self):
        with mock.patch.object(ponte.subprocess, 'run', side_effect=[
            subprocess.CompletedProcess([], 0, 'abc123abc123\n', ''),
            subprocess.CompletedProcess([], 0, '1234\n', ''),
        ]) as executar:
            self.assertEqual(ponte.pid_atual(), '1234')
            self.assertIn('label=com.docker.swarm.service.name=suzanoblog_confirmacao-teste', executar.call_args_list[0].args[0])
        for saida in ('', 'abc123abc123\ndef456def456\n', 'texto-invalido\n'):
            with self.subTest(saida=saida), mock.patch.object(ponte.subprocess, 'run',
                    return_value=subprocess.CompletedProcess([], 0, saida, '')):
                with self.assertRaises(RuntimeError):
                    ponte.pid_atual()

    def test_ponte_e_restrita_ao_loopback_e_tem_prazo(self):
        self.assertEqual(ponte.ENDERECO, '127.0.0.1')
        self.assertEqual(ponte.PORTA, 15433)
        self.assertLessEqual(ponte.TEMPO_MAXIMO, 20 * 60)


if __name__ == '__main__':
    unittest.main()
