#!/usr/bin/env python3
"""Verifica recusa de destinatário fictício não autorizado no fluxo isolado."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener
from uuid import uuid4

from alunos.transporte_email_teste import SemRedirecionamento
from testar_concorrencia_ensaio_v3 import CHAVE_FICTICIA
from testar_sem_autenticacao_isolado import URL


def main(abrir=None):
    corpo = json.dumps({'id': str(uuid4()), 'codigo': '123456',
                        'destinatario': 'outro@example.test'}).encode()
    pedido = Request(URL, data=corpo, method='POST', headers={
        'Content-Type': 'application/json', 'Authorization': 'Bearer ' + CHAVE_FICTICIA})
    abrir = abrir or build_opener(ProxyHandler({}), SemRedirecionamento()).open
    try:
        with abrir(pedido, timeout=15) as resposta:
            status, dados = resposta.status, resposta.read(4097)
    except HTTPError as erro:
        status, dados = erro.code, erro.read(4097)
    except (URLError, TimeoutError, OSError):
        print('Ensaio inconclusivo: não houve resposta HTTP.')
        return 1
    try:
        resposta = json.loads(dados) if len(dados) <= 4096 else None
    except (ValueError, UnicodeError):
        resposta = None
    print(f'Destinatário fictício não autorizado: HTTP {status}')
    if status == 400 and resposta == {'aceito': False, 'mensagem': 'Pedido nao aceito'}:
        print('Destinatário diferente recusado conforme esperado.')
        return 0
    print('Ensaio inconclusivo ou inesperado; verificar o fluxo antes de repetir.')
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
