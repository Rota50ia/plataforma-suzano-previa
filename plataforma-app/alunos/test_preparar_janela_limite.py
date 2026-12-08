from unittest import TestCase, mock, skipUnless

try:
    import psycopg
except ImportError:
    psycopg = None

import preparar_janela_limite_ensaio as preparo

IDS = ['01234567-89ab-4def-8123-456789abcdef', '11234567-89ab-4def-8123-456789abcdef',
       '21234567-89ab-4def-8123-456789abcdef']


@skipUnless(psycopg is not None, 'Cliente PostgreSQL opcional não instalado')
class PrepararJanelaLimiteTest(TestCase):
    def test_exige_tres_identificadores_distintos(self):
        self.assertEqual(preparo.identificadores_validos(IDS), IDS)
        with self.assertRaises(ValueError):
            preparo.identificadores_validos([IDS[0]] * 3)
        with self.assertRaises(ValueError):
            preparo.identificadores_validos(['invalido'])

    def test_reservas_diferentes_nao_sao_alteradas(self):
        conexao = mock.MagicMock()
        cursor = conexao.__enter__.return_value.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value = ('suzano_plataforma_teste', 'suzano_plataforma_teste')
        cursor.rowcount = 1
        cursor.fetchall.return_value = [(IDS[0],), (IDS[1],)]
        with mock.patch.object(preparo.sys, 'argv', ['preparo'] + IDS), \
             mock.patch.object(preparo.sys, 'prefix', '/venv'), \
             mock.patch.object(preparo.sys, 'base_prefix', '/python'), \
             mock.patch.object(preparo, 'sondar_tunel', return_value=True), \
             mock.patch.object(preparo.getpass, 'getpass', return_value='senha-ficticia'), \
             mock.patch.object(psycopg, 'connect', return_value=conexao), \
             mock.patch('builtins.print'):
            self.assertEqual(preparo.main(), 1)
        consultas = [chamada.args[0] for chamada in cursor.execute.call_args_list]
        self.assertFalse(any('UPDATE suzano_receptor_ensaio.reservas' in sql for sql in consultas))
