import io
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from urllib.parse import urlencode

import app
import confirmacao_email_ficticia as confirmacao


def confirmar_email_ficticio(db, aluno):
    endereco = confirmacao.email_da_conta(aluno)
    codigo = confirmacao.emitir(db, aluno, endereco)
    assert confirmacao.confirmar(db, aluno, endereco, codigo)


class AcessoProgressoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'teste.sqlite3'
        self.db = app.conectar(self.path)
        app.preparar(self.db, date(2026, 12, 6))
        for aluno in ('dani', 'eli', 'gabi'):
            confirmar_email_ficticio(self.db, aluno)
        self.hoje = date(2026, 12, 6)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def test_catalogo_existente(self):
        aulas = app.catalogo()
        self.assertEqual(len(aulas), 55)
        self.assertEqual(len({item['ordem'] for item in aulas}), 55)
        self.assertEqual(len([item for item in aulas if item.get('player')]), 54)

    def test_produto_iniciante_informado(self):
        produtos = app.produtos_eduzz()
        self.assertTrue(any(item['id'] == '50299' and 'INICIANTE' in item['nome'] for item in produtos))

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

    def test_liberacao_exige_as_tres_conferencias(self):
        for conferencias in [set(), {'identidade', 'vinculo'}, {'identidade', 'direito'}, {'vinculo', 'direito'}]:
            with self.subTest(conferencias=conferencias):
                with self.assertRaises(ValueError):
                    app.liberar_ficticio(self.db, 'dani', conferencias, self.hoje)
        self.assertFalse(app.tem_acesso(self.db, 'dani', self.hoje))
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM liberacoes_ficticias').fetchone()[0], 0)

    def test_liberacao_tem_prazo_individual_e_nao_renova(self):
        checks = {'identidade', 'vinculo', 'direito'}
        inicio, fim = app.liberar_ficticio(self.db, 'dani', checks, self.hoje, 'mesma_pessoa', 'confirmado_ficticio', True)
        self.assertEqual((inicio, fim), (date(2026, 12, 6), date(2028, 12, 6)))
        self.assertTrue(app.tem_acesso(self.db, 'dani', inicio))
        self.assertTrue(app.tem_acesso(self.db, 'dani', date(2028, 12, 5)))
        self.assertFalse(app.tem_acesso(self.db, 'dani', fim))
        for aluno in ('dani', 'caio', 'ana', 'inexistente'):
            with self.subTest(aluno=aluno):
                with self.assertRaises(ValueError):
                    app.liberar_ficticio(self.db, aluno, checks, date(2029, 1, 1), 'mesma_pessoa', 'confirmado_ficticio', True)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM liberacoes_ficticias').fetchone()[0], 1)

    def test_comprador_diferente_exige_conferencia_do_vinculo(self):
        checks = {'identidade', 'vinculo', 'direito'}
        with self.assertRaises(ValueError):
            app.liberar_ficticio(self.db, 'gabi', checks, self.hoje)
        with self.assertRaises(ValueError):
            app.liberar_ficticio(self.db, 'gabi', checks - {'vinculo'}, self.hoje, 'pessoas_diferentes', 'confirmado_ficticio', True)
        self.assertFalse(app.tem_acesso(self.db, 'gabi', self.hoje))
        app.liberar_ficticio(self.db, 'gabi', checks, self.hoje, 'pessoas_diferentes', 'confirmado_ficticio', True)
        self.assertTrue(app.tem_acesso(self.db, 'gabi', self.hoje))
        self.assertEqual(self.db.execute("SELECT relacao FROM vinculos_ficticios WHERE aluno='gabi'").fetchone()[0], 'pessoas_diferentes')

    def test_email_e_revisao_humana_necessarios_no_piloto(self):
        checks = {'identidade', 'vinculo', 'direito'}
        for email, revisado in [('pendente', True), ('confirmado_ficticio', False), ('revisao_whatsapp', False)]:
            with self.subTest(email=email, revisado=revisado), self.assertRaises(ValueError):
                app.liberar_ficticio(self.db, 'gabi', checks, self.hoje, 'mesma_pessoa', email, revisado)
        self.assertFalse(app.tem_acesso(self.db, 'gabi', self.hoje))
        app.liberar_ficticio(self.db, 'gabi', checks, self.hoje, 'mesma_pessoa', 'revisao_whatsapp', True)
        self.assertTrue(app.tem_acesso(self.db, 'gabi', self.hoje))
        self.assertEqual(self.db.execute("SELECT email, revisao_humana FROM verificacoes_ficticias WHERE aluno='gabi'").fetchone(), ('revisao_whatsapp', 1))

    def test_data_bissexta(self):
        self.assertEqual(app.data_fim_dois_anos(date(2028, 2, 29)), date(2030, 2, 28))


class IntegracaoVisualTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'teste.sqlite3'
        with closing(app.conectar(self.path)) as db, db:
            app.preparar(db)
            for aluno in ('dani', 'eli', 'gabi'):
                confirmar_email_ficticio(db, aluno)
        self.server = SimpleNamespace(db_path=self.path, caixa_ficticia=app.CaixaFicticia())

    def tearDown(self):
        self.tmp.cleanup()

    def request(self, path, aluno='', dados=None):
        class HandlerTeste(app.Handler):
            def send_response(self, status, message=None): self.status = status
            def send_header(self, *args): pass
            def end_headers(self): pass
            def send_error(self, status, *args): self.status = status
        handler = HandlerTeste.__new__(HandlerTeste)
        handler.server = self.server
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

    def test_requisicoes_fecham_conexoes_ao_concluir(self):
        conexoes = []
        conectar_original = app.conectar

        def observar(*args, **kwargs):
            db = conectar_original(*args, **kwargs)
            conexoes.append(db)
            return db

        with patch.object(app, 'conectar', side_effect=observar):
            self.assertEqual(self.request('/revisao')[0], 200)
            self.assertEqual(self.request('/api/progresso', 'ana')[0], 200)
            self.assertEqual(self.request('/api/progresso', 'ana', {'acao': 'abrir', 'aula': 1})[0], 200)
            self.assertEqual(self.request('/api/progresso', 'ana', {'acao': 'invalida', 'aula': 1})[0], 400)
        self.assertTrue(conexoes)
        for db in conexoes:
            with self.assertRaises(sqlite3.ProgrammingError):
                db.execute('SELECT 1')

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

    def test_conferencia_na_interface_liberacao_e_bloqueio_de_repeticao(self):
        self.assertIn('Dani', self.request('/revisao')[1].decode())
        dados = {'aluno': 'dani', 'identidade': 'sim', 'vinculo': 'sim', 'acao': 'liberar', 'relacao': 'mesma_pessoa', 'email': 'confirmado_ficticio', 'revisao_humana': 'sim'}
        self.assertEqual(self.request('/revisao', dados=dados)[0], 400)
        self.assertEqual(self.request('/api/progresso', 'dani')[0], 403)
        dados['direito'] = 'sim'
        self.assertEqual(self.request('/revisao', dados=dados)[0], 303)
        self.assertEqual(self.request('/api/progresso', 'dani')[0], 200)
        self.assertEqual(self.request('/revisao', dados=dados)[0], 400)
        self.assertIn('Liberações simuladas', self.request('/revisao')[1].decode())

    def test_conferencia_parcial_persiste_sem_liberar(self):
        dados = {'aluno': 'eli', 'identidade': 'sim', 'acao': 'salvar', 'relacao': 'pessoas_diferentes'}
        self.assertEqual(self.request('/revisao', dados=dados)[0], 303)
        self.assertEqual(self.request('/api/progresso', 'eli')[0], 403)
        with closing(app.conectar(self.path)) as db, db:
            revisao = db.execute("SELECT identidade, vinculo, direito, fonte FROM conferencias_ficticias WHERE aluno='eli'").fetchone()
        self.assertEqual(revisao, (1, 0, 0, 'Eduzz'))
        pagina = self.request('/revisao')[1].decode()
        self.assertIn('name="identidade" value="sim" checked', pagina)
        self.assertIn('value="pessoas_diferentes" selected', pagina)
        self.assertIn('Esta prova não consulta a Eduzz', pagina)
        self.assertIn('50299', pagina)
        dados.update({'identidade': 'sim', 'vinculo': 'sim', 'direito': 'sim', 'acao': 'liberar', 'email': 'confirmado_ficticio', 'revisao_humana': 'sim'})
        self.assertEqual(self.request('/revisao', dados=dados)[0], 303)
        self.assertEqual(self.request('/api/progresso', 'eli')[0], 200)

    def test_fluxo_visual_exige_codigo_ficticio_antes_de_marcar_confirmado(self):
        with closing(app.conectar(self.path)) as db, db:
            db.execute("INSERT INTO alunos VALUES ('fabi', 'Fabi — aguardando conferência', 'pendente', NULL, NULL)")
        dados = {'aluno': 'fabi', 'identidade': 'sim', 'vinculo': 'sim', 'direito': 'sim',
                 'acao': 'liberar', 'relacao': 'mesma_pessoa', 'email': 'confirmado_ficticio', 'revisao_humana': 'sim'}
        self.assertEqual(self.request('/revisao', dados=dados)[0], 400)
        status, body = self.request('/confirmacao', dados={'aluno': 'fabi', 'acao': 'emitir'})
        self.assertEqual(status, 200)
        self.assertNotIn('<strong>', body.decode())
        import re
        status, caixa = self.request('/caixa-ficticia?aluno=fabi')
        self.assertEqual(status, 200)
        codigo = re.search(r'<strong>([^<]+)</strong>', caixa.decode()).group(1)
        self.assertEqual(self.request('/confirmacao', dados={'aluno': 'fabi', 'acao': 'confirmar', 'codigo': codigo})[0], 303)
        self.assertIsNone(self.server.caixa_ficticia.consultar('fabi'))
        self.assertEqual(self.request('/revisao', dados=dados)[0], 303)
        self.assertEqual(self.request('/api/progresso', 'fabi')[0], 200)


if __name__ == '__main__':
    unittest.main()
