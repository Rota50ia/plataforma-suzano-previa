"""Catálogo da prévia, usado temporariamente na aplicação local."""
import json
from pathlib import Path

CATALOGO = Path(__file__).resolve().parents[2] / 'site/00-PLANEJAMENTO/catalogo-aulas-previa.js'


def aulas():
    conteudo = CATALOGO.read_text(encoding='utf-8')
    return json.loads(conteudo[conteudo.index('['):conteudo.rindex(']') + 1])


def obter(numero):
    return next((item for item in aulas() if item['ordem'] == numero), None)
