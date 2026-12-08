from unittest import TestCase, mock, skipUnless

try:
    import psycopg
except ImportError:
    psycopg = None

import verificar_receptor_ensaio as verificador


@skipUnless(psycopg is not None, 'Cliente PostgreSQL opcional não instalado')
class VerificarReceptorEnsaioTest(TestCase):
    def verificar_com_dados(self, dados, esperado):
        conexao = mock.MagicMock()
        cursor = conexao.__enter__.return_value.cursor.return_value.__enter__.return_value
        cursor.fetchone.side_effect = [dados, ('invalido',)]
        with mock.patch.object(verificador.sys, 'prefix', '/venv'), \
             mock.patch.object(verificador.sys, 'base_prefix', '/python'), \
             mock.patch.object(verificador, 'sondar_tunel', return_value=True), \
             mock.patch.object(verificador.getpass, 'getpass', return_value='senha-ficticia'), \
             mock.patch.object(psycopg, 'connect', return_value=conexao) as conectar, \
             mock.patch('builtins.print') as saida:
            self.assertEqual(verificador.main(), esperado)
        self.assertEqual(conectar.call_args.kwargs['dbname'], 'suzano_plataforma_teste')
        self.assertEqual(conectar.call_args.kwargs['user'], 'suzano_receptor_n8n_teste')
        self.assertNotIn('senha-ficticia', str(saida.call_args_list))
        return cursor

    def test_confere_role_e_chama_funcao_com_valor_invalido_sem_reservar(self):
        dados = ('suzano_plataforma_teste', 'suzano_receptor_n8n_teste', 'suzano_plataforma_teste',
                 False, False, False, False, False, False, 0, True, False, True, False, False, False, False)
        cursor = self.verificar_com_dados(dados, 0)
        self.assertIn('reservar(NULL::uuid)', cursor.execute.call_args_list[-1].args[0])

    def test_acesso_direto_a_tabelas_interrompe_verificacao(self):
        dados = ('suzano_plataforma_teste', 'suzano_receptor_n8n_teste', 'suzano_plataforma_teste',
                 False, False, False, False, False, False, 0, True, False, True, True, False, False, False)
        cursor = self.verificar_com_dados(dados, 1)
        self.assertEqual(cursor.execute.call_count, 1)
