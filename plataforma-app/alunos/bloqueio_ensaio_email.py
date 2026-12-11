"""Barreira local de uso único para futuro ensaio de e-mail próprio.

Não envia mensagens nem oferece desbloqueio. Não substitui proteção no servidor.
"""
import os
from pathlib import Path
import stat


class TentativaJaReservada(Exception):
    pass


def reservar(pasta):
    """Reserva uma única tentativa; mesmo uma interrupção mantém o bloqueio."""
    pasta = Path(pasta)
    info = pasta.lstat()
    if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
            or stat.S_IMODE(info.st_mode) & 0o077):
        raise PermissionError('Pasta privada indisponível ou com permissões inadequadas.')
    caminho = pasta / 'envio-proprio-unica-tentativa.reservado'
    opcoes = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0)
    try:
        fd = os.open(caminho, opcoes, 0o600)
    except FileExistsError:
        raise TentativaJaReservada('Já existe uma tentativa reservada; não repetir.') from None
    with os.fdopen(fd, 'wb') as arquivo:
        arquivo.write(b'tentativa unica reservada\n')
        arquivo.flush()
        os.fsync(arquivo.fileno())
    return caminho
