#!/usr/bin/env python3
"""Teste pontual de leitura: resume situações sem exibir comprador ou venda."""
import calendar
import getpass
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone

from app import produtos_eduzz
from verificar_eduzz import SemRedirecionamento

URL_VENDAS = 'https://api.eduzz.com/myeduzz/v1/sales'
ESTADOS = {'open', 'processing', 'paid', 'canceled', 'waitingRefund', 'refunded', 'duplicated',
           'expired', 'recovering', 'waitingPayment', 'scheduled', 'negotiated'}
ROTULOS = {'open': 'aberta', 'processing': 'em processamento', 'paid': 'paga', 'canceled': 'cancelada',
           'waitingRefund': 'aguardando reembolso', 'refunded': 'reembolsada', 'duplicated': 'duplicada',
           'expired': 'expirada', 'recovering': 'em recuperação', 'waitingPayment': 'aguardando pagamento',
           'scheduled': 'agendada', 'negotiated': 'negociada', 'outro': 'outra situação'}


def intervalo_mes(mes):
    if not re.fullmatch(r'\d{4}-\d{2}', mes):
        raise ValueError('Informe o mês no formato AAAA-MM.')
    ano, numero = map(int, mes.split('-'))
    if ano < 2000 or ano > 9998 or not 1 <= numero <= 12:
        raise ValueError('Mês inválido.')
    ultimo = calendar.monthrange(ano, numero)[1]
    return (datetime(ano, numero, 1, tzinfo=timezone.utc), datetime(ano, numero, ultimo, 23, 59, 59, tzinfo=timezone.utc))


def consultar(token, email, mes, abrir=None, diagnostico=None):
    def inconclusiva(motivo):
        if diagnostico is not None:
            diagnostico.append(motivo)
        return None

    if not token or '\n' in token or '\r' in token:
        raise ValueError('Credencial inválida.')
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email) or len(email) > 254:
        raise ValueError('E-mail inválido.')
    inicio, fim = intervalo_mes(mes)
    produtos = produtos_eduzz()
    if len(produtos) != 1 or not str(produtos[0].get('id', '')).isdigit():
        raise ValueError('Configuração do produto inválida.')
    produto = str(produtos[0]['id'])
    fmt = lambda data: data.isoformat(timespec='seconds').replace('+00:00', 'Z')
    if abrir is None:
        abrir = urllib.request.build_opener(SemRedirecionamento()).open
    estatisticas = Counter()
    total_esperado = None
    paginas_esperadas = None
    vendas_vistas = set()
    for pagina in range(1, 11):
        formatos = [
            {'productId': produto, 'buyerEmail': email, 'startDate': fmt(inicio), 'endDate': fmt(fim), 'page': pagina, 'itemsPerPage': 10},
            {'productId': produto, 'buyerEmail': email, 'startDate': fmt(inicio), 'endDate': fmt(fim), 'page': pagina},
            {'productId': produto, 'buyerEmail': email, 'startDate': inicio.date().isoformat(), 'endDate': fim.date().isoformat(), 'page': pagina, 'itemsPerPage': 10},
        ]
        dados = None
        for indice, filtros in enumerate(formatos):
            req = urllib.request.Request(URL_VENDAS + '?' + urllib.parse.urlencode(filtros),
                                         headers={'Authorization': 'Bearer ' + token, 'Accept': 'application/json'})
            try:
                with abrir(req, timeout=20) as resposta:
                    corpo = resposta.read(1048577)
                if len(corpo) > 1048576:
                    return inconclusiva('A resposta excedeu o tamanho permitido.')
                dados = json.loads(corpo)
                break
            except urllib.error.HTTPError as erro:
                if erro.code != 400 or indice == len(formatos) - 1:
                    return inconclusiva(f'A Eduzz recusou a consulta com HTTP {erro.code}.')
                erro.close()
            except (urllib.error.URLError, TimeoutError, OSError):
                return inconclusiva('Falha de conexão ou tempo esgotado ao consultar a Eduzz.')
            except (ValueError, UnicodeError):
                return inconclusiva('A resposta da Eduzz não pôde ser interpretada como JSON.')
            except Exception:
                return inconclusiva('Falha inesperada ao consultar a Eduzz; nenhum detalhe sensível foi exibido.')
        if not isinstance(dados, dict) or type(dados.get('totalItems')) is not int or dados['totalItems'] < 0:
            return inconclusiva('A resposta não trouxe o total de vendas no formato esperado.')
        if type(dados.get('pages')) is not int or dados['pages'] < 0 or not isinstance(dados.get('items'), list):
            return inconclusiva('A resposta não trouxe a paginação no formato esperado.')
        if total_esperado is not None and (dados['totalItems'] != total_esperado or dados['pages'] != paginas_esperadas):
            return inconclusiva('O total ou a paginação mudou durante a consulta.')
        total_esperado, paginas_esperadas = dados['totalItems'], dados['pages']
        if paginas_esperadas > 10 or (total_esperado > 0 and not dados['items']):
            return inconclusiva('Há páginas demais ou uma página esperada veio vazia.')
        for venda in dados['items']:
            if not isinstance(venda, dict) or not isinstance(venda.get('product'), dict) or not isinstance(venda.get('buyer'), dict):
                return inconclusiva('Uma venda retornou sem os campos esperados para comprador ou produto.')
            comprador = venda['buyer'].get('email')
            if str(venda['product'].get('id', '')) != produto or not isinstance(comprador, str) or comprador.strip().casefold() != email.strip().casefold():
                return inconclusiva('Uma venda retornada não corresponde ao produto e e-mail consultados.')
            identificador = venda.get('id')
            estado = venda.get('status')
            if not identificador or str(identificador) in vendas_vistas or not isinstance(estado, str):
                return inconclusiva('Uma venda retornou com identificação repetida ou situação inválida.')
            vendas_vistas.add(str(identificador))
            estatisticas[estado if estado in ESTADOS else 'outro'] += 1
        if pagina >= paginas_esperadas:
            return estatisticas if sum(estatisticas.values()) == total_esperado else inconclusiva('O total de vendas não corresponde aos itens recebidos.')
    return inconclusiva('A consulta excedeu o limite de páginas de teste.')


def main():
    print('Consulta de teste para um comprador e um mês. Não libera acesso nem salva resultados.')
    mes = input('Mês aproximado da compra (AAAA-MM): ').strip()
    email = getpass.getpass('E-mail do comprador (entrada oculta): ').strip()
    token = getpass.getpass('Access token de teste Eduzz (entrada oculta): ').strip()
    diagnostico = []
    try:
        resultado = consultar(token, email, mes, diagnostico=diagnostico)
    except ValueError as erro:
        resultado = None
        print(str(erro))
    finally:
        token = None
        email = None
    if resultado is None:
        print('Consulta inconclusiva. Não foi possível confirmar os resultados; nenhuma decisão foi tomada.')
        for motivo in diagnostico:
            print('Diagnóstico:', motivo)
    elif not resultado:
        print('Nenhuma venda encontrada para o e-mail e o mês informados. Isso não exclui vendas em outros períodos.')
    else:
        print('Situações encontradas:')
        for estado, quantidade in sorted(resultado.items()):
            print(f'- {ROTULOS[estado]}: {quantidade}')
        print('Resultado apenas para revisão humana; comprador, aluno e direito precisam ser conferidos.')


if __name__ == '__main__':
    main()
