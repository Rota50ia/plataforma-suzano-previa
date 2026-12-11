#!/usr/bin/env python3
"""Verifica bloqueio do novo rascunho apenas com dados fictícios."""
from uuid import uuid4

from alunos.transporte_email_teste import ConfiguracaoInvalida, ConfiguracaoTeste, EnvioNaoConfirmado, enviar
from testar_rascunho_bloqueado import HOST, carregar_chave


def main():
    try:
        chave = carregar_chave()
        config = ConfiguracaoTeste(
            url='https://' + HOST + '/webhook-test/suzano-confirmacao-caixa-propria-isolado',
            host_autorizado=HOST, destinatario='aluno@example.test', chave=chave, habilitado=True,
        )
        enviar(config, uuid4(), '123456')
    except EnvioNaoConfirmado as erro:
        if str(erro) == 'O receptor respondeu com HTTP 400.':
            print('HTTP 400: pedido fictício recusado. Confira o caminho de validação no n8n.')
            return 0
        print('Resultado inconclusivo:', str(erro))
        return 1
    except (OSError, ValueError, ConfiguracaoInvalida):
        print('Preparação privada indisponível; nenhuma credencial foi exibida.')
        return 1
    print('ATENÇÃO: pedido fictício foi aceito. Pare e confira o bloqueio antes de continuar.')
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
