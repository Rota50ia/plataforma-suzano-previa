#!/usr/bin/env python3
"""Envia seis pedidos fictícios simultâneos ao ensaio n8n, sem reenvio."""
from concurrent.futures import ThreadPoolExecutor
import json
from threading import Barrier
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener
from uuid import uuid4

from alunos.transporte_email_teste import SemRedirecionamento

URL = ('https://edilson-dark-n8n.7lvlou.easypanel.host/'
       'webhook-test/suzano-confirmacao-limite-ensaio-v1')
CHAVE = 'ensaio-publico-sem-segredo-somente-dados-ficticios'


def classificar(status, corpo, identificador):
    try:
        dados = json.loads(corpo)
    except (ValueError, UnicodeError):
        return 'inconclusivo'
    if not isinstance(dados, dict):
        return 'inconclusivo'
    if status == 200 and dados.get('aceito') is True and dados.get('id') == identificador:
        return 'aceito'
    if status == 429 and dados.get('aceito') is False and dados.get('mensagem') == 'Limite de teste atingido':
        return 'limitado'
    return 'inconclusivo'


def solicitar(identificador):
    corpo = json.dumps({'id': identificador, 'codigo': '123456', 'destinatario': 'aluno@example.test'}).encode()
    requisicao = Request(URL, data=corpo, method='POST', headers={'Content-Type': 'application/json',
                                                                  'Authorization': 'Bearer ' + CHAVE})
    abrir = build_opener(ProxyHandler({}), SemRedirecionamento()).open
    try:
        with abrir(requisicao, timeout=30) as resposta:
            status, dados = resposta.status, resposta.read(4097)
    except HTTPError as erro:
        status, dados = erro.code, erro.read(4097)
    except (URLError, TimeoutError, OSError):
        return 'inconclusivo'
    if len(dados) > 4096:
        return 'inconclusivo'
    return classificar(status, dados, identificador)


def ensaiar(enviar=solicitar):
    inicio = Barrier(6, timeout=10)

    def executar(_):
        ident = str(uuid4())
        inicio.wait()
        return enviar(ident)

    with ThreadPoolExecutor(max_workers=6) as executor:
        return list(executor.map(executar, range(6)))


if __name__ == '__main__':
    resultados = ensaiar()
    print('Aceitos:', resultados.count('aceito'))
    print('Limitados:', resultados.count('limitado'))
    print('Inconclusivos:', resultados.count('inconclusivo'))
    print('Todos os dados são fictícios; não houve envio de e-mail nem repetição automática.')
    if resultados.count('aceito') == 3 and resultados.count('limitado') == 3:
        print('Resultado esperado observado para este ensaio.')
    else:
        print('Resultado não conclusivo; verifique o fluxo antes de repetir.')
