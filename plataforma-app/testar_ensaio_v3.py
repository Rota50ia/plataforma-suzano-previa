#!/usr/bin/env python3
"""Uma solicitação fictícia ao ensaio V3 sem e-mail, sem repetição automática."""
import argparse
import json
import os
from pathlib import Path
import stat
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener
from uuid import UUID, uuid4

from alunos.transporte_email_teste import SemRedirecionamento

URL = ('https://edilson-dark-n8n.7lvlou.easypanel.host/'
       'webhook-test/suzano-confirmacao-ensaio-v3')
CHAVE_FICTICIA = 'ensaio-publico-sem-segredo-somente-dados-ficticios'
PASTA = Path(__file__).resolve().parent / '.secrets'
ULTIMO_ID = PASTA / 'ultimo-id-ensaio-v3-aceito'


def preparar_pasta():
    PASTA.mkdir(mode=0o700, exist_ok=True)
    if PASTA.is_symlink() or not PASTA.is_dir() or stat.S_IMODE(PASTA.stat().st_mode) & 0o077:
        raise ValueError('Pasta local de teste inválida.')


def ler_id():
    fd = os.open(ULTIMO_ID, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
    with os.fdopen(fd, encoding='ascii') as arquivo:
        if not stat.S_ISREG(os.fstat(arquivo.fileno()).st_mode):
            raise ValueError('Registro do ensaio inválido.')
        return str(UUID(arquivo.read(80)))


def guardar_id(identificador):
    fd = os.open(ULTIMO_ID, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, 'O_NOFOLLOW', 0), 0o600)
    with os.fdopen(fd, 'w', encoding='ascii') as arquivo:
        arquivo.write(identificador)


def ensaiar(repetir=False, abrir=None):
    preparar_pasta()
    ident = ler_id() if repetir else str(uuid4())
    corpo = json.dumps({'id': ident, 'destinatario': 'aluno@example.test', 'codigo': '123456'}).encode()
    pedido = Request(URL, data=corpo, method='POST', headers={
        'Content-Type': 'application/json', 'Accept': 'application/json',
        'Authorization': 'Bearer ' + CHAVE_FICTICIA})
    abrir = abrir or build_opener(ProxyHandler({}), SemRedirecionamento()).open
    try:
        with abrir(pedido, timeout=30) as resposta:
            status, bruto = resposta.status, resposta.read(4097)
    except HTTPError as erro:
        status, bruto = erro.code, erro.read(4097)
    except (URLError, TimeoutError, OSError):
        print('Não foi possível confirmar a resposta. Nenhuma repetição automática foi feita.')
        return 1
    print('Resposta HTTP:', status)
    try:
        if len(bruto) > 4096:
            raise ValueError('resposta extensa')
        dados = json.loads(bruto)
    except (ValueError, UnicodeError):
        print('Resposta não pôde ser interpretada; confira o fluxo antes de repetir.')
        return 1
    if not isinstance(dados, dict):
        print('Resposta inesperada; confira o fluxo antes de repetir.')
        return 1
    if not repetir and status == 200 and dados.get('aceito') is True and dados.get('id') == ident:
        guardar_id(ident)
        print('Pedido fictício aceito e identificador confirmado. Confira que o fluxo executado é o ensaio sem e-mail.')
        return 0
    if repetir and status == 409 and dados.get('aceito') is False and dados.get('mensagem') == 'Reserva nao confirmada':
        print('Repetição fictícia recusada como esperado.')
        return 0
    if status == 429:
        print('Limite do ensaio atingido; aguarde e confira antes de tentar novamente.')
    else:
        print('Resultado diferente do esperado; confira os blocos executados antes de repetir.')
    return 1


def main():
    parser = argparse.ArgumentParser(description='Ensaio V3 fictício sem e-mail.')
    parser.add_argument('--repetir', action='store_true', help='Repetir somente o último identificador aceito.')
    args = parser.parse_args()
    try:
        return ensaiar(args.repetir)
    except (OSError, ValueError):
        print('Não foi possível preparar o teste ou ler o último identificador aceito.')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
