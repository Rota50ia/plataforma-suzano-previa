from unittest import TestCase, mock, skipUnless

try:
    import psycopg
except ImportError:
    psycopg = None

import instalar_receptor_ensaio as instalador


@skipUnless(psycopg is not None, 'Cliente PostgreSQL opcional não instalado')
class InstalarReceptorEnsaioTest(TestCase):
    def test_usa_banco_e_usuario_de_teste_fixos(self):
        conexao = mock.MagicMock()
        cursor = conexao.__enter__.return_value.cursor.return_value.__enter__.return_value
        with mock.patch.object(instalador.sys, 'prefix', '/venv'), \
             mock.patch.object(instalador.sys, 'base_prefix', '/python'), \
             mock.patch.object(instalador, 'sondar_tunel', return_value=True), \
             mock.patch.object(instalador.getpass, 'getpass', return_value='senha-ficticia'), \
             mock.patch.object(psycopg, 'connect', return_value=conexao) as conectar, \
             mock.patch('builtins.print'):
            self.assertEqual(instalador.main(), 0)
        self.assertEqual(conectar.call_args.kwargs['hostaddr'], '127.0.0.1')
        self.assertEqual(conectar.call_args.kwargs['dbname'], 'suzano_plataforma_teste')
        self.assertEqual(conectar.call_args.kwargs['user'], 'suzano_plataforma_teste')
        sql = cursor.execute.call_args.args[0]
        self.assertIn("current_database() <> 'suzano_plataforma_teste'", sql)
        self.assertIn('GRANT EXECUTE ON FUNCTION', sql)

    def test_tunel_fechado_nao_pede_senha(self):
        with mock.patch.object(instalador.sys, 'prefix', '/venv'), \
             mock.patch.object(instalador.sys, 'base_prefix', '/python'), \
             mock.patch.object(instalador, 'sondar_tunel', return_value=False), \
             mock.patch.object(instalador.getpass, 'getpass') as senha, \
             mock.patch('builtins.print'):
            self.assertEqual(instalador.main(), 1)
        senha.assert_not_called()
