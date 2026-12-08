#!/usr/bin/env python3
"""Prepara uma credencial local de teste e copia o cabeçalho ao clipboard do Mac.

Não exibe nem envia a credencial pela rede. Não altera um segredo existente.
"""
import os
from pathlib import Path
import secrets
import stat
import subprocess
import sys

PASTA = Path(__file__).resolve().parent / '.secrets'
ARQUIVO = PASTA / 'webhook-teste'


def carregar_ou_criar():
    PASTA.mkdir(mode=0o700, exist_ok=True)
    if PASTA.is_symlink() or not PASTA.is_dir():
        raise RuntimeError('A pasta privada de credenciais é inválida.')
    if stat.S_IMODE(PASTA.stat().st_mode) & 0o077:
        raise RuntimeError('A pasta privada está acessível por outros usuários.')
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0)
    try:
        fd = os.open(str(ARQUIVO), flags, 0o600)
    except FileExistsError:
        pass
    else:
        with os.fdopen(fd, 'w', encoding='ascii') as arquivo:
            arquivo.write(secrets.token_urlsafe(48))
    fd = os.open(str(ARQUIVO), os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
    with os.fdopen(fd, 'r', encoding='ascii') as arquivo:
        metadados = os.fstat(arquivo.fileno())
        if not stat.S_ISREG(metadados.st_mode) or stat.S_IMODE(metadados.st_mode) & 0o077:
            raise RuntimeError('O arquivo privado tem permissões inadequadas.')
        chave = arquivo.read(256)
    if len(chave) < 32 or not chave.isascii() or any(c.isspace() for c in chave):
        raise RuntimeError('A credencial local é inválida.')
    return chave


def main():
    try:
        chave = carregar_ou_criar()
        subprocess.run(['/usr/bin/pbcopy'], input=('Bearer ' + chave).encode('ascii'), check=True)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
        print('Não foi possível preparar a credencial no Mac. Nenhum segredo foi exibido.', file=sys.stderr)
        return 1
    print('Credencial de teste pronta e copiada. Cole somente no campo secreto do n8n.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
