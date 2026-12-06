"""Ensaio local de confirmação de e-mail. Não envia mensagens nem autentica alunos."""
import hashlib
import hmac
import re
import secrets
import time

VALIDADE_SEGUNDOS = 15 * 60
MAX_TENTATIVAS = 5
MAX_EMISSOES_HORA = 3


def preparar_confirmacoes(db):
    db.execute('''CREATE TABLE IF NOT EXISTS confirmacoes_email_teste (
        id INTEGER PRIMARY KEY, aluno TEXT NOT NULL REFERENCES alunos(id), email_hash TEXT NOT NULL,
        token_hash TEXT NOT NULL, criado_em INTEGER NOT NULL, expira_em INTEGER NOT NULL,
        tentativas INTEGER NOT NULL DEFAULT 0, usado INTEGER NOT NULL DEFAULT 0,
        cancelado INTEGER NOT NULL DEFAULT 0
    )''')
    db.commit()


def _hash(texto):
    return hashlib.sha256(texto.encode('utf-8')).hexdigest()


def _email_ficticio(email):
    if not isinstance(email, str) or not re.fullmatch(r'[A-Za-z0-9._+-]+@example\.test', email, re.IGNORECASE):
        raise ValueError('Use apenas um endereço fictício @example.test.')
    return email.lower()


def email_da_conta(aluno):
    if not isinstance(aluno, str) or not re.fullmatch(r'[a-z0-9_-]{1,32}', aluno):
        raise ValueError('Conta fictícia inválida.')
    return aluno + '@example.test'


def foi_confirmado(db, aluno):
    email = email_da_conta(aluno)
    linha = db.execute('''SELECT email_hash, usado, cancelado FROM confirmacoes_email_teste
        WHERE aluno = ? ORDER BY id DESC LIMIT 1''', (aluno,)).fetchone()
    return bool(linha and linha[1] and not linha[2] and hmac.compare_digest(linha[0], _hash(email)))


def emitir(db, aluno, email, agora=None):
    email = _email_ficticio(email)
    agora = int(time.time() if agora is None else agora)
    token = secrets.token_urlsafe(24)
    try:
        db.execute('BEGIN IMMEDIATE')
        linha = db.execute("SELECT situacao FROM alunos WHERE id = ?", (aluno,)).fetchone()
        if not linha or linha[0] != 'pendente':
            raise ValueError('Conta fictícia indisponível para confirmação.')
        quantidade = db.execute('SELECT COUNT(*) FROM confirmacoes_email_teste WHERE aluno = ? AND criado_em > ?',
                                (aluno, agora - 3600)).fetchone()[0]
        if quantidade >= MAX_EMISSOES_HORA:
            raise ValueError('Limite de emissões simuladas atingido.')
        db.execute('UPDATE confirmacoes_email_teste SET cancelado = 1 WHERE aluno = ? AND usado = 0', (aluno,))
        db.execute('''INSERT INTO confirmacoes_email_teste (aluno, email_hash, token_hash, criado_em, expira_em)
            VALUES (?, ?, ?, ?, ?)''', (aluno, _hash(email), _hash(token), agora, agora + VALIDADE_SEGUNDOS))
        db.commit()
    except Exception:
        db.rollback()
        raise
    return token


def cancelar_codigo(db, aluno, token):
    with db:
        db.execute('''UPDATE confirmacoes_email_teste SET cancelado = 1
            WHERE aluno = ? AND token_hash = ? AND usado = 0''', (aluno, _hash(token)))


def emitir_e_entregar(db, caixa, aluno, agora=None):
    endereco = email_da_conta(aluno)
    token = emitir(db, aluno, endereco, agora)
    try:
        caixa.entregar(aluno, endereco, token)
    except Exception:
        cancelar_codigo(db, aluno, token)
        try:
            caixa.remover(aluno)
        except Exception:
            pass
        raise ValueError('Não foi possível entregar o código na caixa fictícia.') from None


def confirmar(db, aluno, email, token, agora=None):
    email = _email_ficticio(email)
    if not isinstance(token, str) or len(token) > 200:
        return False
    agora = int(time.time() if agora is None else agora)
    try:
        db.execute('BEGIN IMMEDIATE')
        linha = db.execute('''SELECT id, email_hash, token_hash, expira_em, tentativas, usado, cancelado
            FROM confirmacoes_email_teste WHERE aluno = ? ORDER BY id DESC LIMIT 1''', (aluno,)).fetchone()
        estado = db.execute('SELECT situacao FROM alunos WHERE id = ?', (aluno,)).fetchone()
        if not linha or not estado or estado[0] != 'pendente' or linha[5] or linha[6] or agora >= linha[3] or linha[4] >= MAX_TENTATIVAS:
            db.commit()
            return False
        valido = hmac.compare_digest(linha[1], _hash(email)) and hmac.compare_digest(linha[2], _hash(token))
        if valido:
            db.execute('UPDATE confirmacoes_email_teste SET usado = 1 WHERE id = ?', (linha[0],))
        else:
            db.execute('UPDATE confirmacoes_email_teste SET tentativas = tentativas + 1 WHERE id = ?', (linha[0],))
        db.commit()
        return valido
    except Exception:
        db.rollback()
        raise
