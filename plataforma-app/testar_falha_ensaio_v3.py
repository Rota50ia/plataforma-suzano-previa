#!/usr/bin/env python3
"""Testa falha simulada e duplicação no ensaio V3, sem enviar e-mail."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener
from uuid import uuid4

from alunos.transporte_email_teste import SemRedirecionamento

URL = ('https://edilson-dark-n8n.7lvlou.easypanel.host/'
       'webhook-test/suzano-confirmacao-ensaio-v3-falha')
CHAVE_FICTICIA = 'ensaio-publico-sem-segredo-somente-dados-ficticios'


def solicitar(identificador):
    corpo = json.dumps({'id': identificador, 'codigo': '123456',
                        'destinatario': 'aluno@example.test'}).encode()
    pedido = Request(URL, data=corpo, method='POST', headers={
        'Content-Type': 'application/json', 'Authorization': 'Bearer ' + CHAVE_FICTICIA})
    try:
        with build_opener(ProxyHandler({}), SemRedirecionamento()).open(pedido, timeout=30) as resposta:
            status, dados = resposta.status, resposta.read(4097)
    except HTTPError as erro:
        status, dados = erro.code, erro.read(4097)
    except (URLError, TimeoutError, OSError):
        return None, None
    try:
        return status, json.loads(dados) if len(dados) <= 4096 else None
    except (ValueError, UnicodeError):
        return status, None


def main():
    identificador = str(uuid4())
    status, dados = solicitar(identificador)
    print('Falha simulada: HTTP', status if status is not None else 'sem resposta')
    if status != 503 or dados != {'aceito': False, 'mensagem': 'Envio nao confirmado'}:
        print('Resultado inconclusivo; nenhuma segunda solicitação foi enviada.')
        return 1
    try:
        input('No n8n, coloque o mesmo ensaio em Test workflow novamente; depois pressione Enter aqui. ')
    except (EOFError, KeyboardInterrupt):
        print('\nEnsaio interrompido; nenhuma repetição foi enviada.')
        return 1
    status, dados = solicitar(identificador)
    print('Repetição controlada: HTTP', status if status is not None else 'sem resposta')
    if status == 409 and dados == {'aceito': False, 'mensagem': 'Reserva nao confirmada'}:
        print('Falha simulada e recusa do mesmo identificador observadas.')
        return 0
    print('Repetição inconclusiva; confira o fluxo antes de tentar novamente.')
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
