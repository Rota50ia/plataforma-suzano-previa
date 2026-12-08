#!/usr/bin/env python3
"""Envelhece somente três reservas fictícias previamente identificadas.

Opera apenas no banco e esquema dedicados ao ensaio. Não remove registros,
não envia mensagens e cancela a transação caso haja qualquer divergência.
"""
import getpass
import sys
from uuid import UUID

from testar_postgres_isolado import sem_variaveis_pg, sondar_tunel


def identificadores_validos(argumentos):
    if len(argumentos) != 3:
        raise ValueError('É necessário informar exatamente três identificadores fictícios.')
    ids = [str(UUID(valor)) for valor in argumentos]
    if len(set(ids)) != 3:
        raise ValueError('Os três identificadores devem ser diferentes.')
    return ids


def main():
    try:
        ids = identificadores_validos(sys.argv[1:])
    except ValueError:
        print('Identificadores fictícios inválidos; operação cancelada.', file=sys.stderr)
        return 1
    if sys.prefix == sys.base_prefix or not sondar_tunel():
        print('Ambiente virtual ou túnel de teste indisponível.', file=sys.stderr)
        return 1
    senha = getpass.getpass('Senha do proprietário do banco de teste: ')
    if not senha:
        print('Senha não informada; operação cancelada.', file=sys.stderr)
        return 1
    try:
        import psycopg
    except ImportError:
        print('Cliente PostgreSQL não instalado.', file=sys.stderr)
        return 1
    try:
        with sem_variaveis_pg():
            with psycopg.connect(host='127.0.0.1', hostaddr='127.0.0.1', port=15432,
                                 dbname='suzano_plataforma_teste', user='suzano_plataforma_teste',
                                 password=senha, connect_timeout=5) as conexao:
                with conexao.cursor() as cursor:
                    cursor.execute('SELECT current_database(), current_user')
                    if cursor.fetchone() != ('suzano_plataforma_teste', 'suzano_plataforma_teste'):
                        raise ValueError('Banco ou usuário diferente do esperado.')
                    cursor.execute('UPDATE suzano_receptor_ensaio.controle SET versao = versao + 1 WHERE id = 1')
                    if cursor.rowcount != 1:
                        raise ValueError('Controle indisponível.')
                    cursor.execute("SELECT identificador::text FROM suzano_receptor_ensaio.reservas "
                                   "WHERE criado_em > clock_timestamp() - interval '1 hour'")
                    recentes = {linha[0] for linha in cursor.fetchall()}
                    if recentes != set(ids):
                        raise ValueError('As reservas recentes não correspondem ao ensaio informado.')
                    cursor.execute("UPDATE suzano_receptor_ensaio.reservas "
                                   "SET criado_em = clock_timestamp() - interval '61 minutes' "
                                   'WHERE identificador = ANY(%s::uuid[])', (ids,))
                    if cursor.rowcount != 3:
                        raise ValueError('Quantidade de reservas diferente do esperado.')
    except (ValueError, psycopg.Error) as erro:
        print('Janela não preparada; nenhuma mudança foi confirmada:', type(erro).__name__, file=sys.stderr)
        return 1
    print('Três reservas fictícias anteriores foram movidas para fora da janela de teste.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
