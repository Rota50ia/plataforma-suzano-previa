#!/usr/bin/env python3
"""Envia duas chamadas fictícias ao webhook de teste, sem reenviar falhas."""
from concurrent.futures import ThreadPoolExecutor
import argparse
from threading import Barrier
from uuid import uuid4

from alunos.transporte_email_teste import ConfiguracaoTeste, EnvioNaoConfirmado, enviar
from testar_receptor_ficticio import CHAVE_FICTICIA, CODIGO, DESTINATARIO

HOST = 'edilson-dark-n8n.7lvlou.easypanel.host'
URLS = {versao: 'https://' + HOST + '/webhook-test/suzano-confirmacao-ensaio-' + versao
        for versao in ('v1', 'v2')}


def ensaiar(transporte=enviar, versao='v1'):
    if versao not in URLS:
        raise ValueError('Versão de ensaio inválida.')
    config = ConfiguracaoTeste(url=URLS[versao], host_autorizado=HOST, destinatario=DESTINATARIO,
                               chave=CHAVE_FICTICIA, habilitado=True)
    identificador = uuid4()
    barreira = Barrier(2, timeout=10)

    def chamar():
        barreira.wait()
        try:
            transporte(config, identificador, CODIGO)
            return 'aceito'
        except EnvioNaoConfirmado as erro:
            return 'não confirmado: ' + str(erro)

    with ThreadPoolExecutor(max_workers=2) as executor:
        resultados = list(executor.map(lambda _: chamar(), range(2)))
    return resultados


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Ensaio de concorrência sem envio de e-mail.')
    parser.add_argument('--versao', choices=('v1', 'v2'), default='v1')
    resultados = ensaiar(versao=parser.parse_args().versao)
    for numero, resultado in enumerate(resultados, 1):
        print(f'Chamada {numero}: {resultado}')
    print('Dados fictícios; nenhum e-mail enviado e nenhuma chamada repetida automaticamente.')
    print('Uma chamada não confirmada, por si só, não prova que chegou ao fluxo nem que a duplicação foi bloqueada.')
