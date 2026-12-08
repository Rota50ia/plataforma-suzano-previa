#!/usr/bin/env python3
"""Confere acesso da role limitada, sem inserir reservas nem expor senhas."""
import getpass
import sys
from testar_postgres_isolado import sem_variaveis_pg, sondar_tunel


def main():
    if sys.prefix == sys.base_prefix or not sondar_tunel():
        print('Ambiente virtual ou túnel de teste indisponível.', file=sys.stderr)
        return 1
    senha = getpass.getpass('Senha do usuário do receptor fictício: ')
    if not senha:
        print('Senha não informada; verificação cancelada.', file=sys.stderr)
        return 1
    try:
        import psycopg
    except ImportError:
        print('Cliente PostgreSQL não instalado.', file=sys.stderr)
        return 1
    try:
        with sem_variaveis_pg():
            with psycopg.connect(host='127.0.0.1', hostaddr='127.0.0.1', port=15432,
                                 dbname='suzano_plataforma_teste', user='suzano_receptor_n8n_teste',
                                 password=senha, connect_timeout=5, autocommit=True) as conexao:
                with conexao.cursor() as cursor:
                    cursor.execute('''
                      SELECT current_database(), current_user,
                             (SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = current_database()),
                             r.rolsuper, r.rolcreatedb, r.rolcreaterole, r.rolreplication, r.rolbypassrls,
                             r.rolinherit, (SELECT count(*) FROM pg_auth_members WHERE member = r.oid),
                             has_schema_privilege(current_user, 'suzano_receptor_ensaio', 'USAGE'),
                             has_schema_privilege(current_user, 'suzano_receptor_ensaio', 'CREATE'),
                             has_function_privilege(current_user, 'suzano_receptor_ensaio.reservar(uuid)', 'EXECUTE'),
                             has_table_privilege(current_user, 'suzano_receptor_ensaio.controle',
                                                 'SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER'),
                             has_table_privilege(current_user, 'suzano_receptor_ensaio.reservas',
                                                 'SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER'),
                             has_any_column_privilege(current_user, 'suzano_receptor_ensaio.controle', 'SELECT, INSERT, UPDATE, REFERENCES'),
                             has_any_column_privilege(current_user, 'suzano_receptor_ensaio.reservas', 'SELECT, INSERT, UPDATE, REFERENCES')
                      FROM pg_roles r WHERE r.rolname = current_user
                    ''')
                    dados = cursor.fetchone()
                    esperado = ('suzano_plataforma_teste', 'suzano_receptor_n8n_teste', 'suzano_plataforma_teste',
                                False, False, False, False, False, False, 0, True, False, True, False, False, False, False)
                    if dados != esperado:
                        print('Banco ou permissões diferentes do esperado; verificação interrompida.', file=sys.stderr)
                        return 1
                    cursor.execute('SELECT suzano_receptor_ensaio.reservar(NULL::uuid)')
                    if cursor.fetchone() != ('invalido',):
                        print('A função retornou resultado inesperado; verificação interrompida.', file=sys.stderr)
                        return 1
    except psycopg.Error as erro:
        print('Não foi possível verificar o receptor:', type(erro).__name__, file=sys.stderr)
        return 1
    print('Role restrita confirmada: função acessível e tabelas sem acesso direto.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
