#!/usr/bin/env python3
"""Verifica recusa sem credencial no webhook isolado, com dados fictícios."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener
from uuid import uuid4

from alunos.transporte_email_teste import SemRedirecionamento

URL = ('https://edilson-dark-n8n.7lvlou.easypanel.host/'
       'webhook-test/suzano-confirmacao-ensaio-isolado-sem-limite')


def main(abrir=None):
    dados = json.dumps({'id': str(uuid4()), 'codigo': '123456',
                        'destinatario': 'aluno@example.test'}).encode()
    pedido = Request(URL, data=dados, method='POST', headers={'Content-Type': 'application/json'})
    abrir = abrir or build_opener(ProxyHandler({}), SemRedirecionamento()).open
    try:
        with abrir(pedido, timeout=15) as resposta:
            status = resposta.status
    except HTTPError as erro:
        status = erro.code
    except (URLError, TimeoutError, OSError):
        print('Ensaio inconclusivo: não houve resposta HTTP.')
        return 1
    print(f'Resposta sem credencial: HTTP {status}')
    if status in (401, 403):
        print('Chamada sem credencial recusada; a camada de recusa não foi identificada.')
        return 0
    print('Ensaio inconclusivo ou inesperado; verificar o fluxo antes de repetir.')
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
