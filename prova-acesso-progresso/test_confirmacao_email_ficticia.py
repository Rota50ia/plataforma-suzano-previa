import tempfile
import unittest
from pathlib import Path

import app
import confirmacao_email_ficticia as confirmacao
from correio_ficticio import CaixaFicticia


class ConfirmacaoEmailFicticiaTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = app.conectar(Path(self.tmp.name) / 'teste.sqlite3')
        app.preparar(self.db)
        confirmacao.preparar_confirmacoes(self.db)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def test_token_unico_vinculado_ao_aluno_e_endereco(self):
        token = confirmacao.emitir(self.db, 'gabi', 'comprador@example.test', 1000)
        self.assertFalse(confirmacao.confirmar(self.db, 'eli', 'comprador@example.test', token, 1001))
        self.assertFalse(confirmacao.confirmar(self.db, 'gabi', 'outro@example.test', token, 1001))
        self.assertTrue(confirmacao.confirmar(self.db, 'gabi', 'comprador@example.test', token, 1002))
        self.assertFalse(confirmacao.confirmar(self.db, 'gabi', 'comprador@example.test', token, 1003))
        self.assertFalse(app.tem_acesso(self.db, 'gabi'))
        registros = str(self.db.execute('SELECT * FROM confirmacoes_email_teste').fetchall())
        self.assertNotIn(token, registros)
        self.assertNotIn('comprador@example.test', registros)

    def test_expiracao_e_nova_emissao_invalidam_token_anterior(self):
        antigo = confirmacao.emitir(self.db, 'gabi', 'a@example.test', 1000)
        novo = confirmacao.emitir(self.db, 'gabi', 'a@example.test', 1001)
        self.assertFalse(confirmacao.confirmar(self.db, 'gabi', 'a@example.test', antigo, 1002))
        self.assertFalse(confirmacao.confirmar(self.db, 'gabi', 'a@example.test', novo, 1901))

    def test_limite_de_tentativas_e_emissoes(self):
        token = confirmacao.emitir(self.db, 'gabi', 'a@example.test', 1000)
        for _ in range(confirmacao.MAX_TENTATIVAS):
            self.assertFalse(confirmacao.confirmar(self.db, 'gabi', 'a@example.test', 'incorreto', 1001))
        self.assertFalse(confirmacao.confirmar(self.db, 'gabi', 'a@example.test', token, 1002))
        confirmacao.emitir(self.db, 'gabi', 'a@example.test', 1003)
        confirmacao.emitir(self.db, 'gabi', 'a@example.test', 1004)
        with self.assertRaises(ValueError):
            confirmacao.emitir(self.db, 'gabi', 'a@example.test', 1005)

    def test_rejeita_dados_reais_e_contas_ativas(self):
        with self.assertRaises(ValueError):
            confirmacao.emitir(self.db, 'gabi', 'pessoa@exemplo.com', 1000)
        with self.assertRaises(ValueError):
            confirmacao.emitir(self.db, 'ana', 'a@example.test', 1000)

    def test_confirmacao_antiga_nao_vale_apos_liberacao(self):
        token = confirmacao.emitir(self.db, 'gabi', 'a@example.test', 1000)
        self.db.execute("UPDATE alunos SET situacao = 'liberado' WHERE id = 'gabi'")
        self.db.commit()
        self.assertFalse(confirmacao.confirmar(self.db, 'gabi', 'a@example.test', token, 1001))

    def test_entrega_ficticia_e_recusa_de_endereco_real(self):
        caixa = CaixaFicticia()
        confirmacao.emitir_e_entregar(self.db, caixa, 'gabi', 1000)
        codigo = caixa.consultar('gabi')
        self.assertTrue(confirmacao.confirmar(self.db, 'gabi', 'gabi@example.test', codigo, 1001))
        with self.assertRaises(ValueError):
            caixa.entregar('gabi', 'pessoa@gmail.com', 'codigo')

    def test_falha_de_entrega_cancela_codigo(self):
        class CaixaComFalha:
            def entregar(self, aluno, endereco, codigo):
                self.codigo = codigo
                raise RuntimeError('falha simulada')
            def remover(self, aluno):
                pass
        caixa = CaixaComFalha()
        with self.assertRaises(ValueError):
            confirmacao.emitir_e_entregar(self.db, caixa, 'gabi', 1000)
        self.assertFalse(confirmacao.confirmar(self.db, 'gabi', 'gabi@example.test', caixa.codigo, 1001))


if __name__ == '__main__':
    unittest.main()
