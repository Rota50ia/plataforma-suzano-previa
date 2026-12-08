#!/usr/bin/env python3
"""Ensaio sem e-mail: um pedido por execução, sem repetição automática."""
import argparse
import os
from pathlib import Path
import stat
from urllib.parse import urlsplit
from uuid import UUID, uuid4

from alunos.transporte_email_teste import ConfiguracaoInvalida, ConfiguracaoTeste, EnvioNaoConfirmado, enviar

DESTINATARIO = 'aluno@example.test'
CODIGO = '123456'
CHAVE_FICTICIA = 'ensaio-publico-sem-segredo-somente-dados-ficticios'
CAMINHO = '/webhook-test/suzano-confirmacao-ensaio-v1'
PASTA = Path(__file__).resolve().parent / '.secrets'
IDENTIFICADOR = PASTA / 'ultimo-id-ensaio'


def preparar_id(repetir):
    PASTA.mkdir(mode=0o700, exist_ok=True)
    if PASTA.is_symlink() or not PASTA.is_dir() or stat.S_IMODE(PASTA.stat().st_mode) & 0o077:
        raise ValueError('Pasta local de teste inválida.')
    if repetir:
        fd = os.open(str(IDENTIFICADOR), os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
        with os.fdopen(fd, 'r', encoding='ascii') as arquivo:
            return str(UUID(arquivo.read(80)))
    ident = str(uuid4())
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, 'O_NOFOLLOW', 0)
    fd = os.open(str(IDENTIFICADOR), flags, 0o600)
    with os.fdopen(fd, 'w', encoding='ascii') as arquivo:
        arquivo.write(ident)
    return ident


def main():
    parser = argparse.ArgumentParser(description='Ensaio n8n com dados fictícios e sem envio de e-mail.')
    parser.add_argument('--host', required=True, help='host autorizado da instalação n8n')
    parser.add_argument('--repetir', action='store_true', help='reutilizar o último identificador de ensaio')
    args = parser.parse_args()
    url = input('Cole a URL de TESTE do webhook de ensaio: ').strip()
    try:
        partes = urlsplit(url)
        if (partes.scheme != 'https' or partes.hostname != args.host.lower() or partes.path != CAMINHO
                or partes.username or partes.password or partes.query or partes.fragment or partes.port not in (None, 443)):
            raise ValueError('A URL não corresponde ao webhook de ensaio esperado.')
        ident = preparar_id(args.repetir)
        config = ConfiguracaoTeste(url=url, host_autorizado=args.host, destinatario=DESTINATARIO,
                                   chave=CHAVE_FICTICIA, habilitado=True)
        print('Identificador fictício:', ident)
        enviar(config, ident, CODIGO)
    except (ValueError, OSError, ConfiguracaoInvalida) as erro:
        print('Não foi possível iniciar o ensaio:', str(erro))
        return 1
    except EnvioNaoConfirmado as erro:
        print('A resposta não confirmou o ensaio.', str(erro))
        print('Nenhum reenvio automático foi realizado. Verifique o fluxo antes de tentar novamente.')
        return 1
    print('Ensaio aceito. Nenhum e-mail foi enviado.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
