#!/usr/bin/env python3
"""Ensaia identificadores duplicados no V3 fictício, sem Gmail ou reenvio."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from threading import Barrier
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener
from uuid import uuid4

from alunos.transporte_email_teste import SemRedirecionamento
from testar_concorrencia_ensaio_v3 import CHAVE_FICTICIA, URL


def classificar(status, bruto, identificador):
    try:
        dados = json.loads(bruto) if len(bruto) <= 4096 else None
    except (ValueError, UnicodeError):
        return 'inconclusivo'
    if not isinstance(dados, dict):
        return 'inconclusivo'
    if status == 200 and dados.get('aceito') is True and dados.get('id') == identificador:
        return 'aceito'
    if status == 409 and dados.get('aceito') is False and dados.get('mensagem') == 'Reserva nao confirmada':
        return 'duplicado'
    if status == 429 and dados.get('aceito') is False and dados.get('mensagem') == 'Limite de teste atingido':
        return 'limitado'
    return 'inconclusivo'


def solicitar(identificador, abrir=None):
    corpo = json.dumps({'id': identificador, 'codigo': '123456',
                        'destinatario': 'aluno@example.test'}).encode()
    pedido = Request(URL, data=corpo, method='POST', headers={
        'Content-Type': 'application/json', 'Authorization': 'Bearer ' + CHAVE_FICTICIA})
    abrir = abrir or build_opener(ProxyHandler({}), SemRedirecionamento()).open
    try:
        with abrir(pedido, timeout=30) as resposta:
            status, bruto = resposta.status, resposta.read(4097)
    except HTTPError as erro:
        status, bruto = erro.code, erro.read(4097)
    except (URLError, TimeoutError, OSError):
        return 'inconclusivo'
    return classificar(status, bruto, identificador)


def ensaiar(enviar=solicitar):
    identificador = str(uuid4())
    inicio = Barrier(6, timeout=10)

    def executar(_):
        inicio.wait()
        return enviar(identificador)

    with ThreadPoolExecutor(max_workers=6) as executor:
        return list(executor.map(executar, range(6)))


def main():
    resultado = Counter(ensaiar())
    for chave in ('aceito', 'duplicado', 'limitado', 'inconclusivo'):
        print(f'{chave.capitalize()}: {resultado[chave]}')
    if resultado['aceito'] == 1 and resultado['duplicado'] == 5:
        print('Resultado esperado observado; confirme o fluxo sem e-mail no n8n.')
    else:
        print('Resultado inconclusivo ou inesperado; confira a janela e o fluxo antes de repetir.')
    print('Dados fictícios; nenhum e-mail ou reenvio automático.')


if __name__ == '__main__':
    main()
