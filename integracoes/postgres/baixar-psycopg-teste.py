#!/usr/bin/env python3
"""Baixa wheels de teste para Mac/Python 3.13 com TLS e SHA-256 verificados."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

VERSAO = '3.3.10'
ARQUIVOS = {
    'psycopg': 'psycopg-3.3.10-py3-none-any.whl',
    'psycopg-binary': 'psycopg_binary-3.3.10-cp313-cp313-macosx_10_13_x86_64.whl',
}
SHA256_ESPERADO = {
    'psycopg-3.3.10-py3-none-any.whl': 'a0c6910e905c0bf28ece8a5c6374ecacdb21c32938dc376090add4b59b433440',
    'psycopg_binary-3.3.10-cp313-cp313-macosx_10_13_x86_64.whl': '6f72ca5add00ae89fb78436449b4fc6081b7f7d40bfa4299f44da5ecf98f0a2f',
}
LIMITE = 30 * 1024 * 1024


class SemRedirecionamento(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


abrir_https = build_opener(SemRedirecionamento()).open


def pasta_privada(arg):
    pasta = Path(arg)
    if pasta.is_symlink() or not pasta.is_dir() or not re.fullmatch(r'suzano-ponte-[A-Za-z0-9]+', pasta.name):
        raise ValueError('Pasta temporária inválida.')
    real = pasta.resolve(strict=True)
    info = real.stat()
    if real.parent != Path('/tmp').resolve() or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
        raise ValueError('Pasta temporária não é privada.')
    return real


def baixar(pasta, projeto, nome):
    with abrir_https(f'https://pypi.org/pypi/{projeto}/{VERSAO}/json', timeout=30) as resposta:
        dados = json.loads(resposta.read(2 * 1024 * 1024))
    opcoes = [item for item in dados['urls'] if item.get('filename') == nome and not item.get('yanked')]
    if len(opcoes) != 1:
        raise ValueError('Arquivo compatível não encontrado no PyPI.')
    item = opcoes[0]
    url = urlsplit(item['url'])
    resumo = item['digests']['sha256']
    if (url.scheme != 'https' or url.hostname != 'files.pythonhosted.org' or url.username or url.password
            or url.query or url.fragment or not re.fullmatch(r'[0-9a-f]{64}', resumo)
            or resumo != SHA256_ESPERADO.get(nome)
            or item.get('size', LIMITE + 1) > LIMITE):
        raise ValueError('Informações do arquivo inválidas.')
    destino = pasta / nome
    if destino.is_symlink():
        raise ValueError('Arquivo de destino inválido.')
    if destino.exists():
        if hashlib.sha256(destino.read_bytes()).hexdigest() != resumo:
            raise ValueError('Arquivo existente não corresponde ao PyPI.')
    else:
        criado = False
        try:
            with abrir_https(item['url'], timeout=60) as resposta, destino.open('xb') as arquivo:
                criado = True
                digest = hashlib.sha256()
                total = 0
                while True:
                    bloco = resposta.read(1024 * 1024)
                    if not bloco:
                        break
                    total += len(bloco)
                    if total > LIMITE:
                        raise ValueError('Arquivo excedeu o limite.')
                    digest.update(bloco)
                    arquivo.write(bloco)
                if digest.hexdigest() != resumo:
                    raise ValueError('SHA-256 do arquivo não corresponde ao PyPI.')
        except Exception:
            if criado:
                destino.unlink(missing_ok=True)
            raise
    print(f'Verificado: {nome} | SHA-256: {resumo}', flush=True)


def main():
    if len(sys.argv) != 2:
        raise ValueError('Informe somente a pasta temporária privada.')
    pasta = pasta_privada(sys.argv[1])
    for projeto, nome in ARQUIVOS.items():
        baixar(pasta, projeto, nome)


if __name__ == '__main__':
    try:
        main()
    except Exception as erro:
        print('Download interrompido:', type(erro).__name__, file=sys.stderr)
        raise SystemExit(1)
