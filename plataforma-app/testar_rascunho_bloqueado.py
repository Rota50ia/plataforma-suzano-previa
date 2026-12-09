#!/usr/bin/env python3
"""Verifica autenticação do rascunho bloqueado com dados exclusivamente fictícios.

Execute somente depois de conferir no n8n que DESTINO segue não configurado.
Nunca cria ou altera credenciais nem faz repetição automática.
"""
import argparse
import os
from pathlib import Path
import stat
from uuid import uuid4

from alunos.transporte_email_teste import ConfiguracaoInvalida, ConfiguracaoTeste, EnvioNaoConfirmado, enviar

HOST = 'edilson-dark-n8n.7lvlou.easypanel.host'
URLS = {'v1': 'https://' + HOST + '/webhook-test/suzano-confirmacao-teste-v1',
        'v2': 'https://' + HOST + '/webhook-test/suzano-confirmacao-controlada-v2',
        'v3': 'https://' + HOST + '/webhook-test/suzano-confirmacao-controlada-v3'}
PASTA = Path(__file__).resolve().parent / '.secrets'
ARQUIVO = PASTA / 'webhook-teste'


def carregar_chave():
    if PASTA.is_symlink() or not PASTA.is_dir() or stat.S_IMODE(PASTA.stat().st_mode) & 0o077:
        raise ValueError('Pasta privada indisponível ou com permissões inadequadas.')
    fd = os.open(str(ARQUIVO), os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
    with os.fdopen(fd, 'r', encoding='ascii') as arquivo:
        info = os.fstat(arquivo.fileno())
        if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) & 0o077:
            raise ValueError('Credencial privada indisponível ou com permissões inadequadas.')
        chave = arquivo.read(256)
    if len(chave) < 32 or not chave.isascii() or any(c.isspace() for c in chave):
        raise ValueError('Credencial privada inválida.')
    return chave


def main(versao='v1'):
    try:
        if versao not in URLS:
            raise ValueError('Versão inválida.')
        chave = carregar_chave()
        config = ConfiguracaoTeste(url=URLS[versao], host_autorizado=HOST, destinatario='aluno@example.test',
                                   chave=chave, habilitado=True)
        enviar(config, uuid4(), '123456')
    except (OSError, ValueError, ConfiguracaoInvalida):
        print('Não foi possível preparar o teste local; nenhuma credencial foi mostrada.')
        return 1
    except EnvioNaoConfirmado as erro:
        print('Pedido não confirmado:', str(erro))
        print('Confira o bloco Validar pedido no n8n. Nenhuma repetição automática foi feita.')
        return 0
    print('ATENÇÃO: o rascunho confirmou um pedido fictício apesar do bloqueio esperado. Pare e verifique o fluxo.')
    return 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Testa autenticação com rascunho bloqueado e dados fictícios.')
    parser.add_argument('--versao', choices=tuple(URLS), default='v1')
    raise SystemExit(main(parser.parse_args().versao))
