#!/usr/bin/env python3
"""Ensaia confirmação isolada em memória com receptor V3 fictício, sem Gmail."""
import os
import secrets

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

from django.conf import settings

# Nunca abrir nem migrar o banco da demonstração.
settings.DATABASES['default']['NAME'] = ':memory:'

import django
django.setup()

from django.core.management import call_command
from alunos import confirmacao_real_teste as servico
from alunos.transporte_email_teste import ConfiguracaoTeste, ConfiguracaoInvalida, EnvioNaoConfirmado, enviar
from testar_concorrencia_ensaio_v3 import CHAVE_FICTICIA, URL


def main():
    call_command('migrate', verbosity=0, interactive=False)
    config = ConfiguracaoTeste(
        url=URL, host_autorizado='edilson-dark-n8n.7lvlou.easypanel.host',
        destinatario='aluno@example.test', chave=CHAVE_FICTICIA, habilitado=True,
    )
    chave = secrets.token_bytes(32)
    codigos = []

    def transporte(configuracao, identificador, codigo):
        codigos.append(codigo)  # Apenas em memória, para conferir o uso único.
        enviar(configuracao, identificador, codigo)

    try:
        identificador = servico.emitir(config, chave, transporte)
        primeiro = servico.confirmar(identificador, codigos[0], chave)
        segundo = servico.confirmar(identificador, codigos[0], chave)
    except (ConfiguracaoInvalida, EnvioNaoConfirmado, ValueError) as erro:
        print(f'Ensaio não confirmado: {erro}')
        print('Não repetir antes de verificar o fluxo e a janela de limite.')
        return 1
    if not primeiro or segundo:
        print('Resultado inesperado na confirmação; não repetir antes de investigar.')
        return 1
    print('Emissão aceita, confirmação realizada e segunda utilização recusada.')
    print('Dados fictícios, banco em memória e nenhum e-mail; não houve liberação de aluno.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
