#!/usr/bin/env python3
"""Preparo de ensaio único na própria caixa; não executar antes da revisão."""
import getpass
import os
from pathlib import Path
import secrets
import sys

from alunos.bloqueio_ensaio_email import TentativaJaReservada, reservar

PASTA = Path(__file__).resolve().parent / '.secrets'
DESTINATARIO = 'suzanoexpresspandeiro@gmail.com'


def ensaiar(pasta, config, preparar, emitir, confirmar, ler_codigo, informar=print):
    """Uma tentativa por pasta: não repete mesmo após falha ou interrupção."""
    try:
        reservar(pasta)
    except (OSError, TentativaJaReservada):
        informar('Tentativa indisponível ou já reservada. Não repetir; verificar antes de continuar.')
        return 1
    try:
        preparar()
        chave = secrets.token_bytes(32)
        identificador = emitir(config, chave)
        informar('Receptor aceitou a solicitação. Confira sua caixa de e-mail.')
        codigo = ler_codigo('Digite o código recebido, sem compartilhá-lo: ')
        if confirmar(identificador, codigo, chave):
            informar('Código confirmado uma vez. Nenhum acesso de aluno foi liberado.')
            return 0
        informar('Código não confirmado. Não repetir o envio; verificar antes de continuar.')
        return 1
    except (Exception, KeyboardInterrupt, EOFError):
        informar('Ensaio interrompido ou não confirmado. Não repetir; verificar antes de continuar.')
        return 1


def main():
    if sys.argv[1:] != ['--executar-apos-revisao'] or not sys.stdin.isatty():
        print('Ensaio não iniciado. Requer revisão prévia e Terminal interativo.')
        return 1
    try:
        from testar_rascunho_bloqueado import carregar_chave, HOST
        from alunos.transporte_email_teste import ConfiguracaoTeste
        credencial = carregar_chave()
        url = 'https://' + HOST + '/webhook-test/suzano-confirmacao-caixa-propria-isolado'
        config = ConfiguracaoTeste(url=url, host_autorizado=HOST,
                                   destinatario=DESTINATARIO, chave=credencial, habilitado=True)
    except (OSError, ValueError):
        print('Configuração privada indisponível; nenhuma tentativa foi iniciada.')
        return 1

    servico = {}

    def preparar():
        # Nunca abrir um banco preexistente, incluindo o da demonstração.
        banco = PASTA / 'ensaio-email-proprio.sqlite3'
        fd = os.open(banco, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o600)
        os.close(fd)
        os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
        from django.conf import settings
        settings.DATABASES['default'] = {'ENGINE': 'django.db.backends.sqlite3', 'NAME': banco}
        import django
        django.setup()
        from django.core.management import call_command
        from alunos import confirmacao_real_teste
        call_command('migrate', verbosity=0, interactive=False)
        servico['modulo'] = confirmacao_real_teste

    return ensaiar(PASTA, config, preparar,
                   lambda config, chave: servico['modulo'].emitir(config, chave),
                   lambda ident, codigo, chave: servico['modulo'].confirmar(ident, codigo, chave),
                   getpass.getpass)


if __name__ == '__main__':
    raise SystemExit(main())
