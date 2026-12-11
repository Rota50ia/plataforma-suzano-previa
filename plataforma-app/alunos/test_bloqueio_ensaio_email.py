"""Testes locais da barreira de tentativa; sem envio ou rede."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest import TestCase

from .bloqueio_ensaio_email import TentativaJaReservada, reservar


class BloqueioEnsaioEmailTest(TestCase):
    def test_impede_segunda_tentativa_e_nao_guarda_dados(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = reservar(diretorio)
            self.assertEqual(caminho.stat().st_mode & 0o777, 0o600)
            self.assertEqual(caminho.read_bytes(), b'tentativa unica reservada\n')
            with self.assertRaises(TentativaJaReservada):
                reservar(diretorio)

    def test_recusa_pasta_sem_protecao_ou_link(self):
        with tempfile.TemporaryDirectory() as diretorio:
            pasta = Path(diretorio) / 'teste'
            pasta.mkdir(mode=0o755)
            with self.assertRaises(PermissionError):
                reservar(pasta)
            pasta.chmod(0o700)
            link = Path(diretorio) / 'link'
            link.symlink_to(pasta, target_is_directory=True)
            with self.assertRaises(PermissionError):
                reservar(link)

    def test_interrupcao_do_processo_mantem_bloqueio(self):
        with tempfile.TemporaryDirectory() as diretorio:
            script = ('import os,sys; from alunos.bloqueio_ensaio_email import reservar; '
                      'reservar(sys.argv[1]); os._exit(17)')
            processo = subprocess.run([sys.executable, '-c', script, diretorio], check=False)
            self.assertEqual(processo.returncode, 17)
            with self.assertRaises(TentativaJaReservada):
                reservar(diretorio)

    def test_criacoes_simultaneas_reservam_apenas_uma_tentativa(self):
        with tempfile.TemporaryDirectory() as diretorio:
            script = ('import sys; from alunos.bloqueio_ensaio_email import reservar, TentativaJaReservada\n'
                      'try: reservar(sys.argv[1])\n'
                      'except TentativaJaReservada: sys.exit(2)\n')
            processos = [subprocess.Popen([sys.executable, '-c', script, diretorio]) for _ in range(2)]
            self.assertCountEqual([p.wait(timeout=10) for p in processos], [0, 2])
