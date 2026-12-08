import os
from unittest import TestCase, mock, skipUnless

try:
    import psycopg
except ImportError:
    psycopg = None
import testar_postgres_isolado as teste


@skipUnless(psycopg is not None, 'Cliente PostgreSQL opcional não instalado')
class TestarPostgresIsoladoTest(TestCase):
    def test_configura_teste_sem_incluir_variaveis_pg_herdadas(self):
        processo = mock.Mock(returncode=0)
        conexao = mock.MagicMock()
        cursor = conexao.__enter__.return_value.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value = ('suzano_plataforma_teste', 'suzano_plataforma_teste',
                                        'suzano_plataforma_teste', False, False, False, False, False, 0)
        with mock.patch.object(teste.sys, 'prefix', '/venv'), \
             mock.patch.object(teste.sys, 'base_prefix', '/python'), \
             mock.patch.object(teste, 'sondar_tunel', return_value=True), \
             mock.patch.object(teste.getpass, 'getpass', return_value='senha-ficticia'), \
             mock.patch.dict(os.environ, {'PGHOST': 'nao-usar', 'PGDATABASE': 'nao-usar'}), \
             mock.patch.object(psycopg, 'connect', return_value=conexao), \
             mock.patch.object(teste.subprocess, 'run', return_value=processo) as executar:
            self.assertEqual(teste.main(), 0)
        ambiente = executar.call_args.kwargs['env']
        self.assertNotIn('PGHOST', ambiente)
        self.assertNotIn('PGDATABASE', ambiente)
        self.assertEqual(ambiente['DJANGO_SETTINGS_MODULE'], 'config.settings_postgres_teste')
        self.assertEqual(ambiente['SUZANO_POSTGRES_TESTE_ATIVO'], 'BANCO_ISOLADO')
        self.assertIn('--keepdb', executar.call_args.args[0])

    def test_sem_senha_nao_inicia_teste(self):
        with mock.patch.object(teste.sys, 'prefix', '/venv'), \
             mock.patch.object(teste.sys, 'base_prefix', '/python'), \
             mock.patch.object(teste, 'sondar_tunel', return_value=True), \
             mock.patch.object(teste.getpass, 'getpass', return_value=''), \
             mock.patch.object(teste.subprocess, 'run') as executar, \
             mock.patch('builtins.print'):
            self.assertEqual(teste.main(), 1)
            executar.assert_not_called()

    def test_banco_incorreto_ou_role_privilegiada_impedem_testes(self):
        conexao = mock.MagicMock()
        cursor = conexao.__enter__.return_value.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value = ('outro', 'suzano_plataforma_teste', 'suzano_plataforma_teste',
                                        True, False, False, False, False, 0)
        with mock.patch.object(teste.sys, 'prefix', '/venv'), \
             mock.patch.object(teste.sys, 'base_prefix', '/python'), \
             mock.patch.object(teste, 'sondar_tunel', return_value=True), \
             mock.patch.object(teste.getpass, 'getpass', return_value='senha-ficticia'), \
             mock.patch.object(psycopg, 'connect', return_value=conexao), \
             mock.patch.object(teste.subprocess, 'run') as executar, mock.patch('builtins.print'):
            self.assertEqual(teste.main(), 1)
            executar.assert_not_called()

    def test_tunel_fechado_nao_pede_senha_nem_inicia_teste(self):
        with mock.patch.object(teste.sys, 'prefix', '/venv'), \
             mock.patch.object(teste.sys, 'base_prefix', '/python'), \
             mock.patch.object(teste, 'sondar_tunel', return_value=False), \
             mock.patch.object(teste.getpass, 'getpass') as senha, \
             mock.patch.object(teste.subprocess, 'run') as executar, mock.patch('builtins.print'):
            self.assertEqual(teste.main(), 1)
            senha.assert_not_called()
            executar.assert_not_called()
