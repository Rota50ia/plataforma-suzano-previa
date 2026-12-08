"""Transporte proposto para ensaios controlados; não está ligado à aplicação.

Este cliente só deve ser ativado após preparar e validar o receptor autenticado,
o controle de repetição, os logs e o armazenamento de credenciais no n8n.
"""
from dataclasses import dataclass, field
import json
import re
import socket
import ssl
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener
from uuid import UUID


class ConfiguracaoInvalida(ValueError):
    pass


class EnvioNaoConfirmado(RuntimeError):
    """Pode ter ocorrido entrega: não repetir automaticamente."""


class SemRedirecionamento(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


@dataclass(frozen=True)
class ConfiguracaoTeste:
    url: str = field(repr=False)
    host_autorizado: str
    destinatario: str = field(repr=False)
    chave: str = field(repr=False)
    habilitado: bool = False


def enviar(config, identificador, codigo, abrir=None):
    """Solicita um envio ao receptor, sem fazer novas tentativas automáticas.

    Confirma somente que o receptor respondeu conforme o protocolo; não prova
    entrega na caixa. Qualquer falha é tratada como resultado incerto.
    """
    if not config.habilitado:
        raise ConfiguracaoInvalida('Transporte de teste não habilitado.')
    try:
        partes = urlsplit(config.url)
        valido = (partes.scheme == 'https' and bool(partes.hostname)
                  and partes.hostname.lower() == config.host_autorizado.lower()
                  and not partes.username and not partes.password and not partes.query and not partes.fragment
                  and partes.port in (None, 443))
    except ValueError:
        valido = False
    if not valido:
        raise ConfiguracaoInvalida('Endereço do receptor inválido.')
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', config.destinatario) or len(config.destinatario) > 254:
        raise ConfiguracaoInvalida('Destinatário de teste inválido.')
    if len(config.chave) < 32 or not config.chave.isascii() or any(c.isspace() for c in config.chave):
        raise ConfiguracaoInvalida('Credencial do receptor inválida.')
    try:
        identificador = str(UUID(str(identificador)))
    except (TypeError, ValueError, AttributeError):
        raise ConfiguracaoInvalida('Identificador de envio inválido.') from None
    if not isinstance(codigo, str) or not re.fullmatch(r'[0-9]{6}', codigo):
        raise ConfiguracaoInvalida('Código inválido.')
    corpo = json.dumps({'id': identificador, 'destinatario': config.destinatario, 'codigo': codigo}).encode('utf-8')
    req = Request(config.url, data=corpo, method='POST', headers={
        'Content-Type': 'application/json', 'Accept': 'application/json',
        'Authorization': 'Bearer ' + config.chave,
    })
    if abrir is None:
        abrir = build_opener(ProxyHandler({}), SemRedirecionamento()).open
    try:
        with abrir(req, timeout=15) as resposta:
            if resposta.status != 200:
                raise EnvioNaoConfirmado('Envio não confirmado.')
            bruto = resposta.read(4097)
        if len(bruto) > 4096:
            raise EnvioNaoConfirmado('Envio não confirmado.')
        dados = json.loads(bruto)
        if not isinstance(dados, dict) or dados.get('aceito') is not True or dados.get('id') != identificador:
            raise EnvioNaoConfirmado('O receptor respondeu, mas não confirmou o identificador esperado.')
    except HTTPError as erro:
        raise EnvioNaoConfirmado(f'O receptor respondeu com HTTP {erro.code}.') from None
    except URLError as erro:
        if isinstance(erro.reason, ssl.SSLCertVerificationError):
            mensagem = 'Não foi possível validar o certificado HTTPS.'
        elif isinstance(erro.reason, socket.gaierror):
            mensagem = 'Não foi possível localizar o endereço do n8n na rede.'
        elif isinstance(erro.reason, (TimeoutError, socket.timeout)):
            mensagem = 'O tempo de espera pela conexão com o n8n terminou.'
        else:
            mensagem = 'Não foi possível conectar ao n8n.'
        raise EnvioNaoConfirmado(mensagem) from None
    except (TimeoutError, OSError):
        raise EnvioNaoConfirmado('A conexão com o n8n falhou ou expirou.') from None
    except (ValueError, UnicodeError):
        raise EnvioNaoConfirmado('A resposta do receptor não pôde ser interpretada.') from None
