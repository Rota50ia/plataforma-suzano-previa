#!/usr/bin/env python3
"""Executa testes destrutivos apenas no banco PostgreSQL dedicado de ensaio.

O banco e a role devem ser exclusivos para esta prova. A senha é digitada
localmente, não é gravada e não deve ser compartilhada na conversa.
"""
import getpass
from contextlib import contextmanager
import os
from pathlib import Path
import socket
import struct
import subprocess
import sys


@contextmanager
def sem_variaveis_pg():
    anteriores = {chave: valor for chave, valor in os.environ.items() if chave.upper().startswith('PG')}
    try:
        for chave in anteriores:
            os.environ.pop(chave, None)
        yield
    finally:
        os.environ.update(anteriores)


def sondar_tunel():
    try:
        with socket.create_connection(('127.0.0.1', 15432), timeout=5) as conexao:
            conexao.sendall(struct.pack('!II', 8, 80877103))
            return conexao.recv(1) in (b'S', b'N')
    except OSError:
        return False


def main():
    if sys.prefix == sys.base_prefix:
        print('Execute com o Python do ambiente virtual da aplicação.', file=sys.stderr)
        return 1
    if not sondar_tunel():
        print('Túnel de teste indisponível; reabra a ponte e o túnel antes de continuar.', file=sys.stderr)
        return 1
    senha = getpass.getpass('Senha da role PostgreSQL de teste: ')
    if not senha:
        print('Senha não informada; teste cancelado.', file=sys.stderr)
        return 1
    try:
        import psycopg
    except ImportError:
        print('Cliente PostgreSQL indisponível no ambiente virtual.', file=sys.stderr)
        return 1
    try:
        with sem_variaveis_pg():
            with psycopg.connect(host='127.0.0.1', hostaddr='127.0.0.1', port=15432,
                                 dbname='suzano_plataforma_teste', user='suzano_plataforma_teste',
                                 password=senha, connect_timeout=5) as conexao:
                with conexao.cursor() as cursor:
                    cursor.execute('''
                        SELECT current_database(), current_user,
                               (SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = current_database()),
                               r.rolsuper, r.rolcreatedb, r.rolcreaterole, r.rolreplication, r.rolbypassrls,
                               (SELECT count(*) FROM pg_auth_members WHERE member = r.oid)
                        FROM pg_roles r WHERE r.rolname = current_user
                    ''')
                    dados = cursor.fetchone()
        esperado = ('suzano_plataforma_teste', 'suzano_plataforma_teste', 'suzano_plataforma_teste',
                    False, False, False, False, False, 0)
        if dados != esperado:
            print('Banco ou permissões diferentes do esperado; teste cancelado.', file=sys.stderr)
            return 1
    except psycopg.Error as erro:
        print('Não foi possível conferir o banco de teste:', type(erro).__name__, file=sys.stderr)
        return 1
    ambiente = {chave: valor for chave, valor in os.environ.items() if not chave.upper().startswith('PG')}
    ambiente['SUZANO_POSTGRES_TESTE_ATIVO'] = 'BANCO_ISOLADO'
    ambiente['SUZANO_POSTGRES_TESTE_SENHA'] = senha
    ambiente['DJANGO_SETTINGS_MODULE'] = 'config.settings_postgres_teste'
    pasta = Path(__file__).resolve().parent
    # O nome e a role são fixos na configuração, e --keepdb preserva o banco
    # existente dedicado. Os testes podem apagar tabelas e dados desse banco.
    comando = [sys.executable, 'manage.py', 'test', '--keepdb', '--noinput',
               'alunos.test_confirmacao_real_teste', 'alunos.test_concorrencia_processos',
               'alunos.test_limite_receptor_postgres']
    try:
        return subprocess.run(comando, cwd=pasta, env=ambiente, check=False).returncode
    except OSError:
        print('Não foi possível iniciar os testes.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
