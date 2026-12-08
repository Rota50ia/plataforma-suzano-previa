#!/usr/bin/env python3
"""Instala somente o protótipo separado de limite no PostgreSQL de ensaio."""
import getpass
from pathlib import Path
import sys

from testar_postgres_isolado import sem_variaveis_pg, sondar_tunel

SQL = Path(__file__).resolve().parent.parent / 'integracoes' / 'n8n' / 'limite-receptor-instalacao-ensaio.sql'


def main():
    if sys.prefix == sys.base_prefix or not sondar_tunel():
        print('Ambiente virtual ou túnel de teste indisponível.', file=sys.stderr)
        return 1
    senha = getpass.getpass('Senha do proprietário do banco de teste: ')
    if not senha:
        print('Senha não informada; instalação cancelada.', file=sys.stderr)
        return 1
    try:
        import psycopg
    except ImportError:
        print('Cliente PostgreSQL não instalado.', file=sys.stderr)
        return 1
    try:
        script = SQL.read_text(encoding='utf-8')
        with sem_variaveis_pg():
            with psycopg.connect(host='127.0.0.1', hostaddr='127.0.0.1', port=15432,
                                 dbname='suzano_plataforma_teste', user='suzano_plataforma_teste',
                                 password=senha, connect_timeout=5, autocommit=True) as conexao:
                with conexao.cursor() as cursor:
                    cursor.execute(script)
    except (OSError, UnicodeError, psycopg.Error) as erro:
        print('Ensaio não instalado:', type(erro).__name__, file=sys.stderr)
        return 1
    print('Estrutura de ensaio instalada no banco de teste, com permissões conferidas.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
