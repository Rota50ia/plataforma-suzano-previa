#!/usr/bin/env python3
"""Demonstração local com contas fictícias; não é um serviço de produção."""
import argparse
import html
import json
import mimetypes
import sqlite3
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

import confirmacao_email_ficticia as confirmacao
from correio_ficticio import CaixaFicticia

ROOT = Path(__file__).resolve().parent
CATALOG_FILE = ROOT.parent / 'site/00-PLANEJAMENTO/catalogo-aulas-previa.js'
DB_FILE = ROOT / 'dados-ficticios.sqlite3'
SITE_ROOT = (ROOT.parent / 'site').resolve()
PRODUTOS_FILE = ROOT / 'produtos-eduzz.json'


def catalogo():
    source = CATALOG_FILE.read_text(encoding='utf-8')
    return json.loads(source[source.index('['):source.rindex(']') + 1])


def produtos_eduzz():
    return json.loads(PRODUTOS_FILE.read_text(encoding='utf-8'))['produtos_iniciante']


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
    CREATE TABLE IF NOT EXISTS liberacoes_ficticias (
      aluno TEXT PRIMARY KEY REFERENCES alunos(id), inicio TEXT NOT NULL,
      fim TEXT NOT NULL, registrado_em TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS conferencias_ficticias (
      aluno TEXT PRIMARY KEY REFERENCES alunos(id), identidade INTEGER NOT NULL,
      vinculo INTEGER NOT NULL, direito INTEGER NOT NULL, fonte TEXT NOT NULL,
      atualizado_em TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS vinculos_ficticios (
      aluno TEXT PRIMARY KEY REFERENCES alunos(id), relacao TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS verificacoes_ficticias (
      aluno TEXT PRIMARY KEY REFERENCES alunos(id), email TEXT NOT NULL,
      revisao_humana INTEGER NOT NULL
    );
    ''')
    confirmacao.preparar_confirmacoes(db)
    return db


def preparar(db, hoje=None):
    hoje = hoje or date.today()
    exemplos = [
        ('ana', 'Ana — acesso ativo', 'liberado', (hoje - timedelta(days=30)).isoformat(), (hoje + timedelta(days=30)).isoformat()),
        ('bia', 'Bia — acesso ativo', 'liberado', (hoje - timedelta(days=10)).isoformat(), (hoje + timedelta(days=60)).isoformat()),
        ('caio', 'Caio — acesso vencido', 'liberado', (hoje - timedelta(days=400)).isoformat(), (hoje - timedelta(days=1)).isoformat()),
        ('dani', 'Dani — aguardando conferência', 'pendente', None, None),
        ('eli', 'Eli — aguardando conferência', 'pendente', None, None),
        ('gabi', 'Gabi — aguardando conferência', 'pendente', None, None),
        ('iara', 'Iara — aguardando conferência', 'pendente', None, None),
    ]
    with db:
        db.executemany('INSERT OR IGNORE INTO alunos VALUES (?, ?, ?, ?, ?)', exemplos)


def tem_acesso(db, aluno, hoje=None):
    hoje = (hoje or date.today()).isoformat()
    linha = db.execute('SELECT situacao, inicio, fim FROM alunos WHERE id = ?', (aluno,)).fetchone()
    return bool(linha and linha[0] == 'liberado' and linha[1] and linha[2] and linha[1] <= hoje < linha[2])


def data_fim_dois_anos(inicio):
    # Regra provisória para 29/2: o período termina em 28/2 dois anos depois.
    try:
        return inicio.replace(year=inicio.year + 2)
    except ValueError:
        return inicio.replace(year=inicio.year + 2, day=28)


def processar_conferencia(db, aluno, conferencias, acao, hoje=None, relacao='nao_informado', email='pendente', revisao_humana=False):
    requisitos = {'identidade', 'vinculo', 'direito'}
    conferencias = set(conferencias)
    if (not conferencias <= requisitos or acao not in ('salvar', 'liberar')
            or relacao not in ('nao_informado', 'mesma_pessoa', 'pessoas_diferentes')
            or email not in ('pendente', 'confirmado_ficticio', 'revisao_whatsapp')
            or not isinstance(revisao_humana, bool)):
        raise ValueError('Conferência inválida.')
    if acao == 'liberar' and conferencias != requisitos:
        raise ValueError('Confirme identidade, vínculo e direito antes de liberar.')
    if acao == 'liberar' and relacao == 'nao_informado':
        raise ValueError('Informe se comprador e aluno são a mesma pessoa.')
    if acao == 'liberar' and email == 'pendente':
        raise ValueError('Confirme o e-mail fictício ou encaminhe o caso para revisão pelo WhatsApp.')
    if acao == 'liberar' and not revisao_humana:
        raise ValueError('A liberação do piloto exige revisão humana simulada.')
    inicio = hoje or date.today()
    fim = data_fim_dois_anos(inicio)
    try:
        db.execute('BEGIN IMMEDIATE')
        linha = db.execute('SELECT situacao, inicio, fim FROM alunos WHERE id = ?', (aluno,)).fetchone()
        ja_liberado = db.execute('SELECT 1 FROM liberacoes_ficticias WHERE aluno = ?', (aluno,)).fetchone()
        if not linha or linha != ('pendente', None, None) or ja_liberado:
            raise ValueError('Esta conta não está disponível para uma primeira liberação.')
        if email == 'confirmado_ficticio' and not confirmacao.foi_confirmado(db, aluno):
            raise ValueError('Confirme primeiro o código fictício de e-mail desta conta.')
        db.execute('''INSERT INTO conferencias_ficticias VALUES (?, ?, ?, ?, 'Eduzz', strftime('%Y-%m-%dT%H:%M:%fZ','now'))
            ON CONFLICT(aluno) DO UPDATE SET identidade=excluded.identidade, vinculo=excluded.vinculo,
            direito=excluded.direito, fonte=excluded.fonte, atualizado_em=excluded.atualizado_em''',
            (aluno, int('identidade' in conferencias), int('vinculo' in conferencias), int('direito' in conferencias)))
        db.execute('''INSERT INTO vinculos_ficticios VALUES (?, ?)
            ON CONFLICT(aluno) DO UPDATE SET relacao=excluded.relacao''', (aluno, relacao))
        db.execute('''INSERT INTO verificacoes_ficticias VALUES (?, ?, ?)
            ON CONFLICT(aluno) DO UPDATE SET email=excluded.email, revisao_humana=excluded.revisao_humana''',
            (aluno, email, int(revisao_humana)))
        if acao == 'liberar':
            db.execute("UPDATE alunos SET situacao = 'liberado', inicio = ?, fim = ? WHERE id = ?", (inicio.isoformat(), fim.isoformat(), aluno))
            db.execute("INSERT INTO liberacoes_ficticias VALUES (?, ?, ?, strftime('%Y-%m-%dT%H:%M:%fZ','now'))", (aluno, inicio.isoformat(), fim.isoformat()))
        db.commit()
    except Exception:
        db.rollback()
        raise
    return inicio, fim


def liberar_ficticio(db, aluno, conferencias, hoje=None, relacao='nao_informado', email='pendente', revisao_humana=False):
    return processar_conferencia(db, aluno, conferencias, 'liberar', hoje, relacao, email, revisao_humana)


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
    alunos = db.execute('SELECT id, nome, situacao FROM alunos ORDER BY id').fetchall()
    opcoes = ''.join(f'<option value="{e(ident)}"{" selected" if ident == aluno else ""}>{e(nome.split(" — ")[0])} — {"acesso ativo" if tem_acesso(db, ident) else ("aguardando conferência" if situacao == "pendente" else "acesso indisponível")}</option>' for ident, nome, situacao in alunos)
    corpo = f'''<h1>Acesso e progresso</h1><p class="aviso">Demonstração local com pessoas fictícias. Não use com alunos reais.</p>
    <form method="get"><label for="aluno">Escolha uma conta fictícia</label>
    <select id="aluno" name="aluno"><option value="">Selecione</option>{opcoes}</select><button>Entrar na demonstração</button></form>'''
    corpo += '<p><a href="/revisao">Abrir conferência de acesso fictício →</a></p>'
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


def pagina_revisao(db, mensagem=''):
    pendentes = db.execute("SELECT id, nome FROM alunos WHERE situacao = 'pendente' AND inicio IS NULL AND fim IS NULL ORDER BY id").fetchall()
    historico = db.execute('SELECT a.nome, l.inicio, l.fim FROM liberacoes_ficticias l JOIN alunos a ON a.id = l.aluno ORDER BY l.registrado_em DESC').fetchall()
    corpo = '<h1>Conferência de acesso fictício</h1><p class="aviso">Simulação local: não envie documentos ou dados reais. As confirmações abaixo não verificam identidade nem compra de verdade.</p><p>A Eduzz é a fonte indicada para conferir o direito ao curso. Esta prova não consulta a Eduzz.</p><p><a href="/">← Voltar às contas fictícias</a></p>'
    corpo += '<h2>Produto de referência informado</h2><ul>' + ''.join(f'<li>{e(item["id"])} — {e(item["nome"])}</li>' for item in produtos_eduzz()) + '</ul><p>Produto único informado para o Iniciante. A correspondência ainda será verificada na Eduzz.</p>'
    if mensagem:
        corpo += f'<p role="status" class="aviso">{e(mensagem)}</p>'
    if not pendentes:
        corpo += '<p>Não há contas fictícias aguardando a primeira liberação.</p>'
    for ident, nome in pendentes:
        revisao = db.execute('SELECT identidade, vinculo, direito FROM conferencias_ficticias WHERE aluno = ?', (ident,)).fetchone() or (0, 0, 0)
        vinculo = db.execute('SELECT relacao FROM vinculos_ficticios WHERE aluno = ?', (ident,)).fetchone()
        relacao = vinculo[0] if vinculo else 'nao_informado'
        verificacao = db.execute('SELECT email, revisao_humana FROM verificacoes_ficticias WHERE aluno = ?', (ident,)).fetchone() or ('pendente', 0)
        email_confirmado = confirmacao.foi_confirmado(db, ident)
        if verificacao[0] == 'confirmado_ficticio' and not email_confirmado:
            verificacao = ('pendente', verificacao[1])
        if email_confirmado and verificacao[0] == 'pendente':
            verificacao = ('confirmado_ficticio', verificacao[1])
        opcoes_verificacao = [('pendente', 'Pendente'), ('revisao_whatsapp', 'Exceção: analisar pelo WhatsApp')]
        if email_confirmado:
            opcoes_verificacao.append(('confirmado_ficticio', 'E-mail confirmado na simulação'))
        opcoes_email = ''.join(f'<option value="{e(valor)}"{" selected" if valor == verificacao[0] else ""}>{e(rotulo)}</option>' for valor, rotulo in [
            *opcoes_verificacao])
        opcoes_relacao = ''.join(f'<option value="{e(valor)}"{" selected" if valor == relacao else ""}>{e(rotulo)}</option>' for valor, rotulo in [
            ('nao_informado', 'Ainda não informado'), ('mesma_pessoa', 'O próprio aluno comprou'), ('pessoas_diferentes', 'Outra pessoa comprou')])
        checked = [' checked' if item else '' for item in revisao]
        corpo += f'''<section><h2>{e(nome.split(" — ")[0])}</h2><p>Salve a conferência parcial ou conclua os itens para liberar o acesso por dois anos a partir de hoje.</p>
        <form method="post" action="/revisao"><input type="hidden" name="aluno" value="{e(ident)}">
        <p><label>Quem comprou? <select name="relacao">{opcoes_relacao}</select></label></p>
        <p><label><input type="checkbox" name="identidade" value="sim"{checked[0]}> Identidade da pessoa conferida</label></p>
        <p><label><input type="checkbox" name="vinculo" value="sim"{checked[1]}> Pessoa vinculada ao aluno correto, mesmo se o comprador for outra pessoa</label></p>
        <p><label><input type="checkbox" name="direito" value="sim"{checked[2]}> Direito ao Iniciante conferido na Eduzz</label></p>
        <p><label>Confirmação de e-mail (simulada): <select name="email">{opcoes_email}</select></label></p>
        <p><a href="/confirmacao?aluno={e(ident)}">Testar código de e-mail fictício →</a></p>
        <p><label><input type="checkbox" name="revisao_humana" value="sim"{" checked" if verificacao[1] else ""}> Revisão humana concluída na simulação</label></p>
        <p>Nenhum e-mail ou mensagem é enviado por esta tela. No caso de exceção, a revisão humana inclui a conferência pelo WhatsApp.</p>
        <button type="submit" name="acao" value="salvar">Salvar conferência pendente</button>
        <button type="submit" name="acao" value="liberar">Liberar acesso fictício</button></form></section>'''
    corpo += '<h2>Liberações simuladas</h2>'
    if historico:
        corpo += '<ul>' + ''.join(f'<li>{e(nome.split(" — ")[0])}: de {e(inicio)} até antes de {e(fim)}</li>' for nome, inicio, fim in historico) + '</ul>'
    else:
        corpo += '<p>Nenhuma liberação simulada nesta cópia.</p>'
    return f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Conferência fictícia</title><style>
    body{{font:16px/1.5 system-ui,sans-serif;background:#f5f4ef;color:#242424;margin:0}}main{{max-width:850px;margin:auto;padding:24px}}.aviso{{background:#fff0d7;padding:12px;border-radius:8px}}section{{background:white;padding:16px;border-radius:10px}}button{{font:inherit;padding:10px;border-radius:6px;border:1px solid #777;background:#ff9628;cursor:pointer}}a{{color:#764000}}</style><main>{corpo}</main></html>'''


def pagina_confirmacao(db, aluno, mensagem=''):
    linha = db.execute("SELECT nome FROM alunos WHERE id = ? AND situacao = 'pendente'", (aluno,)).fetchone()
    if not linha:
        raise ValueError('Conta fictícia indisponível para confirmação.')
    endereco = confirmacao.email_da_conta(aluno)
    corpo = f'''<h1>Teste de confirmação de e-mail</h1><p class="aviso">Simulação local. Não há envio de e-mail e nenhum endereço real é utilizado.</p>
    <p>Conta fictícia: {e(linha[0].split(' — ')[0])} · E-mail fictício: {e(endereco)}</p><p><a href="/revisao">← Voltar à conferência</a></p>'''
    if mensagem:
        corpo += f'<p role="status" class="aviso">{e(mensagem)}</p>'
    if confirmacao.foi_confirmado(db, aluno):
        corpo += '<p>O código fictício foi confirmado. Volte à conferência para continuar a revisão humana.</p>'
    else:
        corpo += f'''<form method="post" action="/confirmacao"><input type="hidden" name="aluno" value="{e(aluno)}"><button name="acao" value="emitir">Gerar código fictício</button></form>'''
        corpo += f'<p><a href="/caixa-ficticia?aluno={e(aluno)}">Abrir caixa de e-mail fictícia →</a></p>'
        corpo += f'''<form method="post" action="/confirmacao"><input type="hidden" name="aluno" value="{e(aluno)}"><p><label>Código fictício: <input name="codigo" autocomplete="off" required></label></p><button name="acao" value="confirmar">Confirmar código</button></form>'''
    return f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Confirmação fictícia</title><style>
    body{{font:16px/1.5 system-ui,sans-serif;background:#f5f4ef;color:#242424;margin:0}}main{{max-width:850px;margin:auto;padding:24px}}.aviso{{background:#fff0d7;padding:12px;border-radius:8px}}button,input{{font:inherit;padding:10px;border-radius:6px;border:1px solid #777}}button{{background:#ff9628;cursor:pointer}}a{{color:#764000}}</style><main>{corpo}</main></html>'''


class Handler(BaseHTTPRequestHandler):
    def mostrar_confirmacao(self, aluno, mensagem='', status=200):
        try:
            with conectar(self.server.db_path) as db:
                body = pagina_confirmacao(db, aluno, mensagem).encode('utf-8')
        except ValueError:
            self.mostrar_revisao('Conta fictícia indisponível para confirmação.', status=400)
            return
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def mostrar_caixa_ficticia(self, aluno):
        try:
            endereco = confirmacao.email_da_conta(aluno)
            with conectar(self.server.db_path) as db:
                linha = db.execute("SELECT 1 FROM alunos WHERE id = ? AND situacao = 'pendente'", (aluno,)).fetchone()
            if not linha:
                raise ValueError('Conta indisponível.')
            codigo = self.server.caixa_ficticia.consultar(aluno)
        except ValueError:
            self.mostrar_revisao('Conta fictícia indisponível.', status=400)
            return
        conteudo = f'<p>Seu código fictício é: <strong>{e(codigo)}</strong></p>' if codigo else '<p>Nenhuma mensagem fictícia recebida. Gere um código na tela de confirmação.</p>'
        body = f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Caixa fictícia</title><main style="font:16px/1.5 system-ui;max-width:850px;margin:auto;padding:24px"><h1>Caixa de e-mail fictícia</h1><p>Isto é uma simulação. Nenhuma mensagem real foi enviada.</p><p>Destinatário fictício: {e(endereco)}</p>{conteudo}<p><a href="/confirmacao?aluno={e(aluno)}">← Voltar para confirmar o código</a></p></main></html>'''.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def mostrar_revisao(self, mensagem='', status=200):
        with conectar(self.server.db_path) as db:
            body = pagina_revisao(db, mensagem).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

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
        if url.path == '/revisao':
            resultado = parse_qs(url.query).get('resultado', [''])[0]
            mensagens = {'ok': 'Liberação fictícia registrada por dois anos.', 'salvo': 'Conferência salva; acesso permanece pendente.', 'email_ok': 'Código de e-mail fictício confirmado; conclua a revisão humana.'}
            self.mostrar_revisao(mensagens.get(resultado, ''))
            return
        if url.path == '/confirmacao':
            self.mostrar_confirmacao(parse_qs(url.query).get('aluno', [''])[0])
            return
        if url.path == '/caixa-ficticia':
            self.mostrar_caixa_ficticia(parse_qs(url.query).get('aluno', [''])[0])
            return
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
            if urlsplit(self.path).path == '/confirmacao':
                aluno, acao = params['aluno'][0], params['acao'][0]
                endereco = confirmacao.email_da_conta(aluno)
                with conectar(self.server.db_path) as db:
                    if acao == 'emitir':
                        confirmacao.emitir_e_entregar(db, self.server.caixa_ficticia, aluno)
                        self.mostrar_confirmacao(aluno, mensagem='Código entregue à caixa de e-mail fictícia.')
                        return
                    if acao == 'confirmar':
                        correto = confirmacao.confirmar(db, aluno, endereco, params.get('codigo', [''])[0])
                        if not correto:
                            self.mostrar_confirmacao(aluno, mensagem='Código inválido, vencido ou já utilizado.', status=400)
                            return
                        self.server.caixa_ficticia.remover(aluno)
                    else:
                        raise ValueError('Ação inválida.')
                self.send_response(303)
                self.send_header('Location', '/revisao?resultado=email_ok')
                self.send_header('Content-Length', '0')
                self.end_headers()
                return
            if urlsplit(self.path).path == '/revisao':
                aluno = params['aluno'][0]
                conferencias = {chave for chave in ('identidade', 'vinculo', 'direito') if params.get(chave) == ['sim']}
                acao = params.get('acao', [''])[0]
                relacao = params.get('relacao', ['nao_informado'])[0]
                email = params.get('email', ['pendente'])[0]
                revisao_humana = params.get('revisao_humana') == ['sim']
                with conectar(self.server.db_path) as db:
                    processar_conferencia(db, aluno, conferencias, acao, relacao=relacao, email=email, revisao_humana=revisao_humana)
                self.send_response(303)
                self.send_header('Location', '/revisao?resultado=' + ('ok' if acao == 'liberar' else 'salvo'))
                self.send_header('Content-Length', '0')
                self.end_headers()
                return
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
        except (ValueError, KeyError, UnicodeError) as erro:
            if urlsplit(self.path).path == '/api/progresso':
                self.json_resposta(400, {'erro': 'Não foi possível salvar esta ação.'})
            elif urlsplit(self.path).path == '/revisao':
                self.mostrar_revisao(str(erro) if isinstance(erro, ValueError) else 'Solicitação inválida.', status=400)
            elif urlsplit(self.path).path == '/confirmacao':
                self.mostrar_revisao('Não foi possível concluir a confirmação fictícia.', status=400)
            else:
                self.mostrar(mensagem='Não foi possível realizar esta ação.', status=400)


def main():
    parser = argparse.ArgumentParser(description='Demonstração local com contas fictícias')
    parser.add_argument('--porta', type=int, default=8765, help='porta local para a demonstração (padrão: 8765)')
    args = parser.parse_args()
    if not 1 <= args.porta <= 65535:
        parser.error('a porta deve estar entre 1 e 65535')
    with conectar() as db:
        preparar(db)
    servidor = ThreadingHTTPServer(('127.0.0.1', args.porta), Handler)
    servidor.db_path = DB_FILE
    servidor.caixa_ficticia = CaixaFicticia()
    print(f'Abra http://127.0.0.1:{args.porta} — encerre com Ctrl+C', flush=True)
    servidor.serve_forever()


if __name__ == '__main__':
    main()
