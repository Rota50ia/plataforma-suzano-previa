#!/usr/bin/env python3
"""Teste de leitura da Eduzz: informa somente o total, sem salvar vendas."""
import getpass
import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

from app import produtos_eduzz
from verificar_eduzz import SemRedirecionamento

URL_VENDAS = 'https://api.eduzz.com/myeduzz/v1/sales'


def categorias_erro_http(erro):
    """Identifica apenas nomes fixos de parâmetros, sem reproduzir a resposta."""
    try:
        bruto = erro.read(32769)
        if len(bruto) > 32768:
            return []
        texto = bruto.decode('utf-8', errors='replace').lower()
    except Exception:
        return []
    marcadores = (
        ('startdate', 'data inicial'), ('enddate', 'data final'),
        ('referencedate', 'tipo de data'), ('productid', 'produto'),
        ('itemsperpage', 'tamanho da página'), ('page', 'paginação'),
        ('interval', 'intervalo de datas'), ('período', 'intervalo de datas'),
        ('period', 'intervalo de datas'),
    )
    categorias = []
    for marcador, rotulo in marcadores:
        if marcador in texto and rotulo not in categorias:
            categorias.append(rotulo)
    return categorias


def diagnosticar_vendas(token, agora=None, abrir=None):
    if not token or '\n' in token or '\r' in token:
        raise ValueError('Credencial inválida.')
    produtos = produtos_eduzz()
    if len(produtos) != 1 or not str(produtos[0].get('id', '')).isdigit():
        raise ValueError('Configuração de produto inválida.')
    produto_id = str(produtos[0]['id'])
    agora = agora or datetime.now(timezone.utc)
    if agora.tzinfo is None or agora.utcoffset() is None:
        raise ValueError('Data sem fuso horário.')
    agora = agora.astimezone(timezone.utc)
    inicio = agora - timedelta(days=30)
    data_iso = lambda valor: valor.isoformat(timespec='seconds').replace('+00:00', 'Z')
    base = {'productId': produto_id, 'startDate': data_iso(inicio), 'endDate': data_iso(agora)}
    alternativas = [dict(base, page=1, itemsPerPage=10), base,
                    dict(base, startDate=inicio.date().isoformat(), endDate=agora.date().isoformat(), page=1, itemsPerPage=10)]
    if abrir is None:
        abrir = urllib.request.build_opener(SemRedirecionamento()).open
    try:
        for indice, filtros in enumerate(alternativas):
            req = urllib.request.Request(URL_VENDAS + '?' + urllib.parse.urlencode(filtros),
                                         headers={'Authorization': 'Bearer ' + token, 'Accept': 'application/json'})
            try:
                with abrir(req, timeout=20) as resposta:
                    conteudo = resposta.read(1048577)
                break
            except urllib.error.HTTPError as erro:
                if erro.code != 400 or indice == len(alternativas) - 1:
                    raise
                erro.close()
        if len(conteudo) > 1048576:
            return None, 'A resposta excedeu o tamanho esperado.'
        dados = json.loads(conteudo)
        if not isinstance(dados, dict):
            return None, 'A resposta não contém o formato esperado de vendas.'
        if type(dados.get('totalItems')) is not int or dados['totalItems'] < 0:
            return None, 'A resposta não contém um total de vendas válido.'
        itens = dados.get('items')
        if not isinstance(itens, list) or (dados['totalItems'] > 0 and not itens) or (dados['totalItems'] == 0 and itens):
            return None, 'O total e a lista de vendas da resposta são inconsistentes.'
        for item in itens:
            if not isinstance(item, dict) or not isinstance(item.get('product'), dict):
                return None, 'A venda retornada não informa o produto no formato esperado.'
            if str(item['product'].get('id', '')) != produto_id:
                return None, 'O produto retornado não corresponde ao produto consultado.'
        return dados['totalItems'], ''
    except urllib.error.HTTPError as erro:
        categorias = categorias_erro_http(erro)
        detalhe = (' Parâmetros mencionados: ' + ', '.join(categorias) + '.') if categorias else ''
        return None, f'A Eduzz respondeu com o código HTTP {erro.code}.' + detalhe
    except urllib.error.URLError:
        return None, 'Não foi possível conectar à Eduzz; confira a conexão do Mac.'
    except (ValueError, UnicodeError):
        return None, 'A Eduzz retornou uma resposta que não pôde ser interpretada.'
    except Exception:
        return None, 'Ocorreu uma falha ao processar a consulta.'


def verificar_vendas(token, agora=None, abrir=None):
    return diagnosticar_vendas(token, agora, abrir)[0]


def main():
    token = getpass.getpass('Cole o access token de teste Eduzz (não aparecerá na tela): ').strip()
    try:
        total, diagnostico = diagnosticar_vendas(token)
    except ValueError:
        total = None
        diagnostico = 'A credencial ou a configuração do produto é inválida.'
    finally:
        token = None
    if total is None:
        print('Não foi possível confirmar a consulta. ' + diagnostico)
    else:
        print(f'Consulta aceita para o produto 50299 em um intervalo aproximado de 30 dias. Total informado pela Eduzz: {total}.')
        print('Nenhum dado de comprador foi exibido ou salvo. Nenhum acesso foi liberado.')


if __name__ == '__main__':
    main()
