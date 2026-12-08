"""Configuração exclusiva para testes destrutivos em banco PostgreSQL dedicado.

Nunca usar com o banco do n8n, dados reais ou em implantação.
"""
import os
from django.core.exceptions import ImproperlyConfigured
from .settings import *  # noqa: F403

if os.environ.get('SUZANO_POSTGRES_TESTE_ATIVO') != 'BANCO_ISOLADO':
    raise ImproperlyConfigured('Configuração PostgreSQL exclusiva para ensaio isolado.')

senha = os.environ.get('SUZANO_POSTGRES_TESTE_SENHA')
if not senha:
    raise ImproperlyConfigured('Senha do banco de teste não fornecida.')

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'suzano_plataforma_teste',
        'USER': 'suzano_plataforma_teste',
        'PASSWORD': senha,
        'HOST': '127.0.0.1',
        'PORT': '15432',
        'OPTIONS': {'connect_timeout': 5, 'hostaddr': '127.0.0.1'},
        'TEST': {'NAME': 'suzano_plataforma_teste'},
    }
}
