#!/usr/bin/env python3
"""Ensaia o transporte da aplicação no webhook fictício V3, sem Gmail."""
from uuid import uuid4

from alunos.transporte_email_teste import ConfiguracaoTeste, ConfiguracaoInvalida, EnvioNaoConfirmado, enviar
from testar_concorrencia_ensaio_v3 import CHAVE_FICTICIA, URL


def main():
    config = ConfiguracaoTeste(
        url=URL,
        host_autorizado='edilson-dark-n8n.7lvlou.easypanel.host',
        destinatario='aluno@example.test',
        chave=CHAVE_FICTICIA,
        habilitado=True,
    )
    try:
        enviar(config, uuid4(), '123456')
    except (ConfiguracaoInvalida, EnvioNaoConfirmado) as erro:
        print(f'Transporte não confirmado: {erro}')
        print('Não repetir antes de verificar o fluxo e a janela de limite.')
        return 1
    print('Transporte confirmado pelo receptor de ensaio.')
    print('Dados fictícios; este teste não envia e-mail e não comprova entrega.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
