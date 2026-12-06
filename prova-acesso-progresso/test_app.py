import io
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlencode

import app


class AcessoProgressoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'teste.sqlite3'
        self.db = app.conectar(self.path)
        app.preparar(self.db, date(2026, 12, 6))
        self.hoje = date(2026, 12, 6)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def test_catalogo_existente(self):
        aulas = app.catalogo()
        self.assertEqual(len(aulas), 55)
        self.assertEqual(len({item['ordem'] for item in aulas}), 55)
        self.assertEqual(len([item for item in aulas if item.get('player')]), 54)

    def test_periodo_de_acesso_e_situacao(self):
        self.assertTrue(app.tem_acesso(self.db, 'ana', self.hoje))
        self.assertFalse(app.tem_acesso(self.db, 'caio', self.hoje))
        self.assertFalse(app.tem_acesso(self.db, 'dani', self.hoje))
        self.assertFalse(app.tem_acesso(self.db, 'inexistente', self.hoje))
        inicio, fim = self.db.execute("SELECT inicio, fim FROM alunos WHERE id = 'ana'").fetchone()
        self.assertTrue(app.tem_acesso(self.db, 'ana', date.fromisoformat(inicio)))
        self.assertFalse(app.tem_acesso(self.db, 'ana', date.fromisoformat(fim)))

    def test_progresso_persistente_separado_e_pratica_unica(self):
        app.registrar(self.db, 'ana', 1, 'abrir', self.hoje)
        app.registrar(self.db, 'ana', 2, 'abrir', self.hoje)
        app.registrar(self.db, 'ana', 2, 'praticar', self.hoje)
        app.registrar(self.db, 'ana', 2, 'praticar', self.hoje)
        app.registrar(self.db, 'bia', 1, 'abrir', self.hoje)
        self.db.close()
        self.db = app.conectar(self.path)
        abertas, praticadas, ultima = app.resumo(self.db, 'ana')
        self.assertEqual(abertas, {1, 2})
        self.assertEqual(praticadas, {2})
        self.assertEqual(ultima, 2)
        self.assertEqual(app.resumo(self.db, 'bia'), ({1}, set(), 1))

    def test_bloqueios_nao_alteram_progresso(self):
        indisponivel = next(item['ordem'] for item in app.catalogo() if not item.get('player'))
        for aluno, aula, acao in [('caio', 1, 'abrir'), ('dani', 1, 'praticar'), ('ana', indisponivel, 'abrir'), ('ana', indisponivel, 'praticar'), ('ana', 999, 'abrir'), ('ana', 1, 'inventada')]:
            with self.subTest(aluno=aluno, aula=aula, acao=acao):
                with self.assertRaises(ValueError):
                    app.registrar(self.db, aluno, aula, acao, self.hoje)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM progresso').fetchone()[0], 0)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM praticas').fetchone()[0], 0)


class IntegracaoVisualTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'teste.sqlite3'
        with app.conectar(self.path) as db:
            app.preparar(db)

    def tearDown(self):
        self.tmp.cleanup()

    def request(self, path, aluno='', dados=None):
        class HandlerTeste(app.Handler):
            def send_response(self, status, message=None): self.status = status
            def send_header(self, *args): pass
            def end_headers(self): pass
            def send_error(self, status, *args): self.status = status
        handler = HandlerTeste.__new__(HandlerTeste)
        handler.server = SimpleNamespace(db_path=self.path)
        handler.path = path
        handler.headers = {'Cookie': f'suzano_demo={aluno}'} if aluno else {}
        handler.wfile = io.BytesIO()
        if dados is None:
            handler.do_GET()
        else:
            body = urlencode(dados).encode()
            handler.headers['Content-Length'] = str(len(body))
            handler.rfile = io.BytesIO(body)
            handler.do_POST()
        return handler.status, handler.wfile.getvalue()

    def test_interface_requer_acesso_e_contem_integracao(self):
        pagina = '/site/00-PLANEJAMENTO/prototipo-inicio/index.html'
        self.assertEqual(self.request(pagina)[0], 403)
        self.assertEqual(self.request(pagina, 'caio')[0], 403)
        self.assertEqual(self.request(pagina, 'dani')[0], 403)
        status, corpo = self.request(pagina, 'ana')
        self.assertEqual(status, 200)
        self.assertIn(b'/integracao-local.js', corpo)
        self.assertEqual(self.request('/site/../prova-acesso-progresso/app.py', 'ana')[0], 404)

    def test_integracao_salva_por_conta_e_bloqueia_vencido(self):
        endpoint = '/api/progresso'
        self.assertEqual(self.request(endpoint, 'caio')[0], 403)
        self.assertEqual(self.request(endpoint, 'caio', {'acao': 'abrir', 'aula': 1})[0], 400)
        self.assertEqual(self.request(endpoint, 'ana', {'acao': 'abrir', 'aula': 2})[0], 200)
        for _ in range(2):
            status, corpo = self.request(endpoint, 'ana', {'acao': 'praticar', 'aula': 2})
            self.assertEqual(status, 200)
        resultado = json.loads(corpo)
        self.assertEqual(resultado['xp'], 20)
        self.assertEqual(resultado['ultima'], 2)
        self.assertEqual(resultado['praticadas'], [2])
        self.assertEqual(json.loads(self.request(endpoint, 'bia')[1])['xp'], 0)


if __name__ == '__main__':
    unittest.main()
