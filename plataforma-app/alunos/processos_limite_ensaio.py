"""Trabalhador PostgreSQL isolado para testar reservas em processos distintos."""
import re


def reservar(inicio, esquema, identificador, resultados):
    import django
    django.setup()
    from django.db import close_old_connections, connection

    try:
        if not re.fullmatch(r'ensaio_limite_[a-f0-9]{32}', esquema):
            raise ValueError('Esquema de ensaio inválido.')
        inicio.wait(30)
        with connection.cursor() as cursor:
            cursor.execute('SELECT ' + connection.ops.quote_name(esquema) + '.reservar(%s::uuid)', [identificador])
            resultados.put(cursor.fetchone()[0])
    except Exception as erro:
        resultados.put('erro:' + type(erro).__name__)
    finally:
        close_old_connections()
