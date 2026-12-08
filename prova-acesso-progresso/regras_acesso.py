"""Regras de domínio da prova local, independentes da interface e do banco.

Datas e prazos ainda seguem decisões provisórias da simulação; este módulo
não autentica usuários nem deve ser usado isoladamente para conceder acesso real.
"""
from datetime import date


def acesso_vigente(situacao, inicio, fim, hoje=None):
    """A data inicial é inclusiva; a data final, exclusiva."""
    hoje = (hoje or date.today()).isoformat()
    return bool(situacao == 'liberado' and inicio and fim and inicio <= hoje < fim)


def data_fim_dois_anos(inicio):
    """Cálculo provisório da simulação, incluindo a exceção para 29 de fevereiro."""
    try:
        return inicio.replace(year=inicio.year + 2)
    except ValueError:
        return inicio.replace(year=inicio.year + 2, day=28)
