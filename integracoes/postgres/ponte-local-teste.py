#!/usr/bin/env python3
"""Ponte temporária de loopback até o PostgreSQL isolado do Easypanel.

Executar no servidor como root, somente para ensaio, e encerrar com Ctrl+C.
Não recebe, mostra ou armazena credenciais ou conteúdo das conexões.
"""
import re
import shutil
import socket
import subprocess
import sys
import time

SERVICO = 'suzanoblog_confirmacao-teste'
ENDERECO = '127.0.0.1'
PORTA = 15433
TEMPO_MAXIMO = 20 * 60


def pid_atual():
    resultado = subprocess.run(
        ['docker', 'ps', '--filter', 'label=com.docker.swarm.service.name=' + SERVICO,
         '--format', '{{.ID}}'], capture_output=True, text=True, timeout=10, check=True)
    ids = resultado.stdout.splitlines()
    if len(ids) != 1 or not re.fullmatch(r'[0-9a-f]{12,64}', ids[0]):
        raise RuntimeError('O serviço de teste não possui exatamente um contêiner ativo.')
    resultado = subprocess.run(['docker', 'inspect', '--format', '{{.State.Pid}}', ids[0]],
                               capture_output=True, text=True, timeout=10, check=True)
    pid = resultado.stdout.strip()
    if not pid.isdigit() or int(pid) < 2:
        raise RuntimeError('Não foi possível identificar a rede do contêiner de teste.')
    return pid


def main():
    if not all(shutil.which(nome) for nome in ('docker', 'nsenter', 'nc')):
        raise RuntimeError('Docker, nsenter ou nc indisponível.')
    pid = pid_atual()
    verificacao = subprocess.run(['nsenter', '--target', pid, '--net', '--', 'nc', '-z', '-w', '3',
                                  ENDERECO, '5432'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                 timeout=8)
    if verificacao.returncode != 0:
        raise RuntimeError('O PostgreSQL de teste não respondeu na rede do contêiner.')

    filhos = []
    limite = time.monotonic() + TEMPO_MAXIMO
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
        servidor.bind((ENDERECO, PORTA))
        servidor.listen(8)
        servidor.settimeout(1)
        print(f'Ponte de teste ativa em {ENDERECO}:{PORTA}; encerra em até 20 minutos ou com Ctrl+C.', flush=True)
        try:
            while time.monotonic() < limite:
                filhos[:] = [filho for filho in filhos if filho.poll() is None]
                try:
                    cliente, _ = servidor.accept()
                except socket.timeout:
                    continue
                with cliente:
                    if pid_atual() != pid:
                        print('O contêiner mudou; ponte encerrada.', file=sys.stderr, flush=True)
                        break
                    filhos.append(subprocess.Popen(
                        ['nsenter', '--target', pid, '--net', '--', 'nc', ENDERECO, '5432'],
                        stdin=cliente, stdout=cliente, stderr=subprocess.DEVNULL, close_fds=True))
        finally:
            for filho in filhos:
                if filho.poll() is None:
                    filho.terminate()
            for filho in filhos:
                try:
                    filho.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    filho.kill()
                    filho.wait()
    print('Ponte de teste encerrada.', flush=True)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nPonte de teste encerrada.', flush=True)
    except (OSError, RuntimeError, subprocess.SubprocessError) as erro:
        print('Não foi possível iniciar ou manter a ponte:', type(erro).__name__, file=sys.stderr)
        raise SystemExit(1)
