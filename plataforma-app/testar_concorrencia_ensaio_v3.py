#!/usr/bin/env python3
"""Envia seis pedidos fictícios simultâneos ao ensaio V3 sem e-mail."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from threading import Barrier
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener
from uuid import uuid4

from alunos.transporte_email_teste import SemRedirecionamento
from testar_limite_concorrente import classificar

URL = ('https://edilson-dark-n8n.7lvlou.easypanel.host/'
       'webhook-test/suzano-confirmacao-ensaio-v3')
CHAVE_FICTICIA = 'ensaio-publico-sem-segredo-somente-dados-ficticios'


def solicitar(ident, abrir=None):
    corpo = json.dumps({'id': ident, 'codigo': '123456', 'destinatario': 'aluno@example.test'}).encode()
    pedido = Request(URL, data=corpo, method='POST', headers={
        'Content-Type': 'application/json', 'Authorization': 'Bearer ' + CHAVE_FICTICIA})
    abrir = abrir or build_opener(ProxyHandler({}), SemRedirecionamento()).open
    try:
        with abrir(pedido, timeout=30) as resposta:
            status, dados = resposta.status, resposta.read(4097)
    except HTTPError as erro:
        status, dados = erro.code, erro.read(4097)
    except (URLError, TimeoutError, OSError):
        return 'inconclusivo', 'sem resposta HTTP'
    if len(dados) > 4096:
        return 'inconclusivo', f'HTTP {status}'
    return classificar(status, dados, ident), f'HTTP {status}'


def ensaiar():
    inicio = Barrier(6, timeout=10)
    def executar(_):
        ident = str(uuid4())
        inicio.wait()
        return solicitar(ident)
    with ThreadPoolExecutor(max_workers=6) as executor:
        return list(executor.map(executar, range(6)))


def main():
    resultados = ensaiar()
    contagem = Counter(resultado for resultado, _ in resultados)
    statuses = Counter(status for _, status in resultados)
    aceitos, limitados, inconclusivos = (contagem['aceito'], contagem['limitado'], contagem['inconclusivo'])
    print('Aceitos:', aceitos)
    print('Limitados:', limitados)
    print('Inconclusivos:', inconclusivos)
    for status, total in sorted(statuses.items()):
        print(f'{status}: {total}')
    if inconclusivos:
        print('Ensaio inconclusivo: houve resposta inesperada ou falha de conexão.')
    elif aceitos > 3:
        print('ATENÇÃO: mais pedidos foram aceitos que o limite do ensaio. Pare e revise o fluxo.')
    elif aceitos == 3 and limitados == 3:
        print('Três pedidos aceitos e três limitados; confira também os blocos no n8n.')
    else:
        print('O resultado depende de reservas anteriores na janela; confira antes de tirar conclusões.')
    print('Dados fictícios; não houve repetição automática.')


if __name__ == '__main__':
    main()
