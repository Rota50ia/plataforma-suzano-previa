#!/usr/bin/env python3
"""Verifica uma credencial de teste Eduzz sem salvar ou imprimir a credencial."""
import getpass
import json
import urllib.error
import urllib.request

URL_CONTA = 'https://api.eduzz.com/accounts/v1/me'


class SemRedirecionamento(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def verificar(token, abrir=None):
    if not token or '\n' in token or '\r' in token:
        raise ValueError('Credencial inválida.')
    req = urllib.request.Request(URL_CONTA, headers={'Authorization': 'Bearer ' + token, 'Accept': 'application/json'})
    if abrir is None:
        abrir = urllib.request.build_opener(SemRedirecionamento()).open
    try:
        with abrir(req, timeout=15) as resposta:
            dados = json.loads(resposta.read(65537))
            if not isinstance(dados, dict) or not dados.get('id'):
                return False
            return True
    except Exception:
        return False


def main():
    token = getpass.getpass('Cole o access token de teste Eduzz (não aparecerá na tela): ').strip()
    try:
        ok = verificar(token)
    except ValueError:
        ok = False
    finally:
        token = None
    if ok:
        print('Conexão de teste aceita pela Eduzz. Nenhuma venda foi consultada.')
    else:
        print('Não foi possível validar a conexão. Confira o token, a rede e as permissões na Eduzz.')


if __name__ == '__main__':
    main()
