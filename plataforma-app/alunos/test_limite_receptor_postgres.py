"""Protótipo de limite: somente banco dedicado, sem n8n, Gmail ou dados reais."""
import multiprocessing
from pathlib import Path
from queue import Empty
from unittest import skipUnless
from uuid import uuid4

from django.conf import settings
from django.db import DatabaseError, connection, transaction
from django.test import TransactionTestCase

from .processos_limite_ensaio import reservar

SQL = Path(__file__).resolve().parents[2] / 'integracoes' / 'n8n' / 'limite-receptor-ensaio.sql'


@skipUnless(connection.vendor == 'postgresql', 'Requer PostgreSQL isolado de teste')
class LimiteReceptorPostgresTest(TransactionTestCase):
    def setUp(self):
        banco = settings.DATABASES['default']
        if (banco['NAME'] != 'suzano_plataforma_teste' or banco['USER'] != 'suzano_plataforma_teste'
                or banco['HOST'] != '127.0.0.1' or str(banco['PORT']) != '15432'):
            self.fail('Banco diferente do banco isolado de teste.')
        self.esquema = 'ensaio_limite_' + uuid4().hex
        self.identificador_sql = connection.ops.quote_name(self.esquema)
        script = SQL.read_text(encoding='utf-8').replace('__ESQUEMA__', self.identificador_sql)
        with transaction.atomic(), connection.cursor() as cursor:
            cursor.execute(script)
        self.addCleanup(self.remover_esquema)

    def remover_esquema(self):
        with connection.cursor() as cursor:
            cursor.execute('DROP SCHEMA ' + self.identificador_sql + ' CASCADE')

    def reservar(self, identificador):
        with connection.cursor() as cursor:
            valor = None if identificador is None else str(identificador)
            cursor.execute('SELECT ' + self.identificador_sql + '.reservar(%s::uuid)', [valor])
            return cursor.fetchone()[0]

    def test_limite_duplicacao_e_expiracao_da_janela(self):
        self.assertEqual(self.reservar(None), 'invalido')
        identificadores = [uuid4() for _ in range(4)]
        for ident in identificadores[:3]:
            self.assertEqual(self.reservar(ident), 'aceito')
        self.assertEqual(self.reservar(identificadores[0]), 'duplicado')
        self.assertEqual(self.reservar(identificadores[3]), 'limite')
        with connection.cursor() as cursor:
            cursor.execute('UPDATE ' + self.identificador_sql + '.reservas '
                           "SET criado_em = clock_timestamp() - interval '61 minutes' WHERE identificador = %s::uuid",
                           [str(identificadores[0])])
        self.assertEqual(self.reservar(identificadores[3]), 'aceito')
        self.assertEqual(self.reservar(identificadores[0]), 'duplicado')

    def test_sem_controle_nao_reserva(self):
        with connection.cursor() as cursor:
            cursor.execute('DELETE FROM ' + self.identificador_sql + '.controle')
        with self.assertRaises(DatabaseError):
            self.reservar(uuid4())
        with connection.cursor() as cursor:
            cursor.execute('SELECT count(*) FROM ' + self.identificador_sql + '.reservas')
            self.assertEqual(cursor.fetchone()[0], 0)

    def test_reserva_revertida_nao_conta_como_confirmada(self):
        identificador = uuid4()
        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                self.assertEqual(self.reservar(identificador), 'aceito')
                raise RuntimeError('Reversão fictícia')
        self.assertEqual(self.reservar(identificador), 'aceito')

    def test_isolamento_diferente_do_esperado_nao_reserva(self):
        with self.assertRaises(DatabaseError):
            with transaction.atomic(), connection.cursor() as cursor:
                cursor.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ')
                self.reservar(uuid4())
        with connection.cursor() as cursor:
            cursor.execute('SELECT count(*) FROM ' + self.identificador_sql + '.reservas')
            self.assertEqual(cursor.fetchone()[0], 0)

    def reservar_em_processos(self, identificadores):
        contexto = multiprocessing.get_context('spawn')
        inicio, resultados = contexto.Barrier(len(identificadores)), contexto.Queue()
        processos = [contexto.Process(target=reservar, args=(inicio, self.esquema, str(ident), resultados))
                     for ident in identificadores]
        try:
            for processo in processos:
                processo.start()
            for processo in processos:
                processo.join(45)
                self.assertFalse(processo.is_alive(), 'Processo de ensaio não terminou.')
                self.assertEqual(processo.exitcode, 0)
            try:
                recebidos = [resultados.get(timeout=5) for _ in processos]
            except Empty:
                self.fail('Faltou resultado de um processo de ensaio.')
            return recebidos
        finally:
            for processo in processos:
                if processo.is_alive():
                    processo.terminate()
                    processo.join(5)

    def test_seis_pedidos_simultaneos_aceitam_no_maximo_tres(self):
        self.assertCountEqual(self.reservar_em_processos([uuid4() for _ in range(6)]),
                              ['aceito'] * 3 + ['limite'] * 3)

    def test_duplicatas_simultaneas_criam_uma_unica_reserva(self):
        identificador = uuid4()
        self.assertCountEqual(self.reservar_em_processos([identificador] * 4),
                              ['aceito'] + ['duplicado'] * 3)
