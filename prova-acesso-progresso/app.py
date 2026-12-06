#!/usr/bin/env python3
"""Demonstração local com contas fictícias; não é um serviço de produção."""
import html
import json
import mimetypes
import sqlite3
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

ROOT = Path(__file__).resolve().parent
CATALOG_FILE = ROOT.parent / 'site/00-PLANEJAMENTO/catalogo-aulas-previa.js'
DB_FILE = ROOT / 'dados-ficticios.sqlite3'
SITE_ROOT = (ROOT.parent / 'site').resolve()


def catalogo():
    source = CATALOG_FILE.read_text(encoding='utf-8')
    return json.loads(source[source.index('['):source.rindex(']') + 1])


def conectar(path=DB_FILE):
    db = sqlite3.connect(str(path), timeout=10)
    db.execute('PRAGMA foreign_keys = ON')
    db.executescript('''
    CREATE TABLE IF NOT EXISTS alunos (
      id TEXT PRIMARY KEY, nome TEXT NOT NULL, situacao TEXT NOT NULL,
      inicio TEXT, fim TEXT
    );
    CREATE TABLE IF NOT EXISTS progresso (
      aluno TEXT NOT NULL REFERENCES alunos(id), aula INTEGER NOT NULL,
      ultima_abertura TEXT NOT NULL, PRIMARY KEY (aluno, aula)
    );
    CREATE TABLE IF NOT EXISTS praticas (
      aluno TEXT NOT NULL REFERENCES alunos(id), aula INTEGER NOT NULL,
      registrada_em TEXT NOT NULL, PRIMARY KEY (aluno, aula)
    );
    ''')
    return db


def preparar(db, hoje=None):
    hoje = hoje or date.today()
    exemplos = [
        ('ana', 'Ana — acesso ativo', 'liberado', (hoje - timedelta(days=30)).isoformat(), (hoje + timedelta(days=30)).isoformat()),
        ('bia', 'Bia — acesso ativo', 'liberado', (hoje - timedelta(days=10)).isoformat(), (hoje + timedelta(days=60)).isoformat()),
        ('caio', 'Caio — acesso vencido', 'liberado', (hoje - timedelta(days=400)).isoformat(), (hoje - timedelta(days=1)).isoformat()),
        ('dani', 'Dani — aguardando conferência', 'pendente', None, None),
    ]
    with db:
        db.executemany('INSERT OR IGNORE INTO alunos VALUES (?, ?, ?, ?, ?)', exemplos)


def tem_acesso(db, aluno, hoje=None):
    hoje = (hoje or date.today()).isoformat()
    linha = db.execute('SELECT situacao, inicio, fim FROM alunos WHERE id = ?', (aluno,)).fetchone()
    return bool(linha and linha[0] == 'liberado' and linha[1] and linha[2] and linha[1] <= hoje < linha[2])


def registrar(db, aluno, numero, acao, hoje=None):
    if not tem_acesso(db, aluno, hoje):
        raise ValueError('Acesso indisponível para esta conta fictícia.')
    aula = next((item for item in catalogo() if item['ordem'] == numero), None)
    if not aula or not aula.get('player'):
        raise ValueError('Aula ou material indisponível.')
    if acao not in ('abrir', 'praticar'):
        raise ValueError('Ação inválida.')
    if acao == 'praticar' and not aula.get('praticavel'):
        raise ValueError('Esta aula não permite registrar prática.')
    with db:
        if acao == 'abrir':
            db.execute('''INSERT INTO progresso VALUES (?, ?, strftime('%Y-%m-%dT%H:%M:%fZ','now'))
                ON CONFLICT(aluno, aula) DO UPDATE SET ultima_abertura = excluded.ultima_abertura''', (aluno, numero))
        else:
            db.execute("INSERT OR IGNORE INTO praticas VALUES (?, ?, strftime('%Y-%m-%dT%H:%M:%fZ','now'))", (aluno, numero))
    return aula


def resumo(db, aluno):
    abertas = {row[0] for row in db.execute('SELECT aula FROM progresso WHERE aluno = ?', (aluno,))}
    praticadas = {row[0] for row in db.execute('SELECT aula FROM praticas WHERE aluno = ?', (aluno,))}
    ultima = db.execute('SELECT aula FROM progresso WHERE aluno = ? ORDER BY ultima_abertura DESC, rowid DESC LIMIT 1', (aluno,)).fetchone()
    return abertas, praticadas, ultima[0] if ultima else None


def e(valor):
    return html.escape(str(valor), quote=True)


def formulario(aluno, numero, acao, texto):
    return (f'<form method="post"><input type="hidden" name="aluno" value="{e(aluno)}">'
            f'<input type="hidden" name="aula" value="{numero}"><input type="hidden" name="acao" value="{acao}">'
            f'<button type="submit">{e(texto)}</button></form>')


def pagina(db, aluno='', selecionada=None, mensagem=''):
    alunos = db.execute('SELECT id, nome FROM alunos ORDER BY id').fetchall()
    opcoes = ''.join(f'<option value="{e(ident)}"{" selected" if ident == aluno else ""}>{e(nome)}</option>' for ident, nome in alunos)
    corpo = f'''<h1>Acesso e progresso</h1><p class="aviso">Demonstração local com pessoas fictícias. Não use com alunos reais.</p>
    <form method="get"><label for="aluno">Escolha uma conta fictícia</label>
    <select id="aluno" name="aluno"><option value="">Selecione</option>{opcoes}</select><button>Entrar na demonstração</button></form>'''
    if mensagem:
        corpo += f'<p role="alert" class="aviso">{e(mensagem)}</p>'
    if aluno and not tem_acesso(db, aluno):
        corpo += '<h2>Acesso indisponível</h2><p>Esta conta está aguardando conferência ou teve seu acesso encerrado. A liberação e o suporte são apenas simulados.</p>'
    elif aluno:
        abertas, praticadas, ultima = resumo(db, aluno)
        corpo += f'<p>Aulas abertas: {len(abertas)} · Práticas registradas: {len(praticadas)} · {len(praticadas) * 20} XP</p>'
        corpo += '<p><a href="/site/00-PLANEJAMENTO/prototipo-inicio/index.html">Abrir a prévia visual com esta conta fictícia →</a></p>'
        if ultima:
            corpo += formulario(aluno, ultima, 'abrir', f'Continuar: aula {ultima}')
        if selecionada:
            aula = next((item for item in catalogo() if item['ordem'] == selecionada and item.get('player')), None)
            if aula:
                corpo += f'<section><h2>{e(aula["titulo"])}</h2><p>{e(aula["descricao_provisoria"])}</p><p><a href="{e(aula["player"])}" target="_blank" rel="noopener noreferrer">Abrir vídeo da prévia</a></p>'
                if aula.get('praticavel'):
                    corpo += formulario(aluno, selecionada, 'praticar', 'Pratiquei' if selecionada not in praticadas else 'Prática já registrada')
                corpo += '</section>'
        corpo += '<h2>Aulas do Iniciante</h2><p>A prática é voluntária. A primeira prática por aula elegível vale 20 XP.</p><ol>'
        for aula in catalogo():
            numero = aula['ordem']
            estado = ' · prática registrada' if numero in praticadas else (' · aberta' if numero in abertas else '')
            corpo += f'<li><span>{e(aula["titulo"])}{estado}</span>'
            corpo += formulario(aluno, numero, 'abrir', 'Abrir aula') if aula.get('player') else ' <em>Em preparação</em>'
            corpo += '</li>'
        corpo += '</ol>'
    return f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Acesso e progresso — demonstração</title><style>
    body{{font:16px/1.5 system-ui,sans-serif;background:#f5f4ef;color:#242424;margin:0}}main{{max-width:850px;margin:auto;padding:24px}}h1,h2{{line-height:1.2}}.aviso{{background:#fff0d7;padding:12px;border-radius:8px}}button,select{{font:inherit;padding:8px;border-radius:6px;border:1px solid #777}}button{{cursor:pointer;background:#ff9628;color:#171717}}form{{display:inline-block;margin:4px}}section{{background:white;padding:16px;border-radius:10px;margin:16px 0}}li{{padding:6px 0}}a{{color:#764000}}</style><main>{corpo}</main></html>'''


class Handler(BaseHTTPRequestHandler):
    def mostrar(self, aluno='', selecionada=None, mensagem='', status=200):
        with conectar(self.server.db_path) as db:
            body = pagina(db, aluno, selecionada, mensagem).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        if aluno:
            cookie = SimpleCookie()
            cookie['suzano_demo'] = aluno
            cookie['suzano_demo']['path'] = '/'
            cookie['suzano_demo']['httponly'] = True
            cookie['suzano_demo']['samesite'] = 'Strict'
            self.send_header('Set-Cookie', cookie.output(header='').strip())
        self.end_headers()
        self.wfile.write(body)

    def aluno_atual(self):
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get('Cookie', ''))
            return cookie['suzano_demo'].value if 'suzano_demo' in cookie else ''
        except Exception:
            return ''

    def json_resposta(self, status, dados):
        body = json.dumps(dados, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def progresso_json(self, db, aluno):
        abertas, praticadas, ultima = resumo(db, aluno)
        nome = db.execute('SELECT nome FROM alunos WHERE id = ?', (aluno,)).fetchone()[0].split(' — ')[0]
        ultima_aula = next((item for item in catalogo() if item['ordem'] == ultima), None)
        return {'abertas': sorted(abertas), 'praticadas': sorted(praticadas),
                'ultima': ultima, 'ultima_aula': ultima_aula, 'nome': nome, 'xp': len(praticadas) * 20}

    def arquivo_visual(self, path):
        aluno = self.aluno_atual()
        with conectar(self.server.db_path) as db:
            if not tem_acesso(db, aluno):
                self.mostrar(aluno, mensagem='Escolha uma conta fictícia com acesso ativo.', status=403)
                return
        rel = unquote(path[len('/site/'):])
        arquivo = (SITE_ROOT / rel).resolve()
        if not arquivo.is_relative_to(SITE_ROOT) or not arquivo.is_file():
            self.send_error(404)
            return
        body = arquivo.read_bytes()
        if arquivo.suffix == '.html':
            injecao = b'<script src="/integracao-local.js"></script>'
            body = body.replace(b'</body>', injecao + b'</body>')
        self.send_response(200)
        self.send_header('Content-Type', mimetypes.guess_type(str(arquivo))[0] or 'application/octet-stream')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path.startswith('/site/'):
            self.arquivo_visual(url.path)
            return
        if url.path == '/integracao-local.js':
            body = (ROOT / 'integracao-local.js').read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', 'application/javascript; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(body)
            return
        if url.path == '/api/progresso':
            aluno = self.aluno_atual()
            with conectar(self.server.db_path) as db:
                if not tem_acesso(db, aluno):
                    self.json_resposta(403, {'erro': 'Acesso indisponível.'})
                else:
                    self.json_resposta(200, self.progresso_json(db, aluno))
            return
        if url.path != '/':
            self.send_error(404)
            return
        params = parse_qs(url.query)
        aluno = params.get('aluno', [''])[0]
        self.mostrar(aluno)

    def do_POST(self):
        try:
            tamanho = int(self.headers.get('Content-Length', '0'))
            if tamanho < 1 or tamanho > 4096:
                raise ValueError('Solicitação inválida.')
            params = parse_qs(self.rfile.read(tamanho).decode('utf-8'))
            if urlsplit(self.path).path == '/api/progresso':
                aluno = self.aluno_atual()
                acao = params['acao'][0]
                numero = int(params['aula'][0])
                with conectar(self.server.db_path) as db:
                    registrar(db, aluno, numero, acao)
                    self.json_resposta(200, self.progresso_json(db, aluno))
                return
            aluno, acao = params['aluno'][0], params['acao'][0]
            numero = int(params['aula'][0])
            with conectar(self.server.db_path) as db:
                registrar(db, aluno, numero, acao)
            self.mostrar(aluno, numero, 'Prática registrada.' if acao == 'praticar' else '')
        except (ValueError, KeyError, UnicodeError):
            if urlsplit(self.path).path == '/api/progresso':
                self.json_resposta(400, {'erro': 'Não foi possível salvar esta ação.'})
            else:
                self.mostrar(mensagem='Não foi possível realizar esta ação.', status=400)


def main():
    with conectar() as db:
        preparar(db)
    servidor = ThreadingHTTPServer(('127.0.0.1', 8765), Handler)
    servidor.db_path = DB_FILE
    print('Abra http://127.0.0.1:8765 — encerre com Ctrl+C', flush=True)
    servidor.serve_forever()


if __name__ == '__main__':
    main()
