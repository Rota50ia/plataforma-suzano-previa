"""Ensaio offline do formato da consulta de vendas Eduzz; não autentica nem usa rede."""
from datetime import datetime

from app import produtos_eduzz


class ConsultaInconclusiva(Exception):
    """O ensaio não conseguiu obter uma resposta completa e coerente."""


def consultar_vendas_ficticias(transportar, email, inicio, fim, limite_paginas=10):
    """Consulta somente dados de teste por transporte fornecido pelo chamador.

    O transporte recebe um dicionário de filtros e retorna uma resposta simulada.
    Nenhum resultado é usado para liberar acesso ou confirmar identidade.
    """
    if not isinstance(email, str) or not email.lower().endswith('@example.test') or email.count('@') != 1:
        raise ValueError('Use somente um e-mail fictício terminado em @example.test.')
    if not isinstance(inicio, datetime) or not isinstance(fim, datetime) or inicio.tzinfo is None or fim.tzinfo is None or inicio >= fim:
        raise ValueError('Informe um intervalo de datas válido com fuso horário.')
    if not isinstance(limite_paginas, int) or not 1 <= limite_paginas <= 100:
        raise ValueError('Limite de páginas inválido.')
    produtos = produtos_eduzz()
    if len(produtos) != 1:
        raise ConsultaInconclusiva('A configuração do produto exige conferência.')
    produto_id = str(produtos[0]['id'])
    filtros = {'productId': produto_id, 'buyerEmail': email, 'startDate': inicio.isoformat(),
               'endDate': fim.isoformat(), 'itemsPerPage': 100}
    vendas = []
    pagina = 1
    total_paginas = None
    while True:
        try:
            resposta = transportar(dict(filtros, page=pagina))
        except Exception:
            raise ConsultaInconclusiva('A consulta simulada falhou; tente novamente.') from None
        if not isinstance(resposta, dict) or not isinstance(resposta.get('items'), list):
            raise ConsultaInconclusiva('Resposta de vendas incompleta.')
        paginas = resposta.get('pages')
        if type(paginas) is not int or paginas < 0 or (total_paginas is not None and paginas != total_paginas):
            raise ConsultaInconclusiva('Paginação inconsistente; confirme os resultados.')
        total_paginas = paginas
        if paginas == 0 and resposta['items']:
            raise ConsultaInconclusiva('Resposta de vendas inconsistente.')
        for venda in resposta['items']:
            if not isinstance(venda, dict) or not isinstance(venda.get('product'), dict):
                raise ConsultaInconclusiva('Uma venda não contém os dados esperados.')
            if str(venda['product'].get('id', '')) != produto_id:
                raise ConsultaInconclusiva('A resposta contém produto diferente do solicitado.')
            if not venda.get('id') or not isinstance(venda.get('status'), str) or not venda['status']:
                raise ConsultaInconclusiva('Uma venda não contém identificação ou situação.')
            vendas.append({'id': str(venda['id']), 'status': venda['status'], 'produto_id': produto_id,
                           'paga_em': venda.get('paidAt')})
        if pagina >= paginas:
            break
        if pagina >= limite_paginas:
            raise ConsultaInconclusiva('O limite de páginas foi atingido; a consulta está incompleta.')
        pagina += 1
    return {'vendas': vendas, 'conclusao': 'revisao_humana', 'fonte': 'simulacao_eduzz'}
