"""Lógica de ensaio local, sem rotas públicas nem liberação de acesso.

Depende de um receptor autenticado e idempotente ainda não implementado. Não
está ligada à interface e não deve ser usada em produção.
"""
from datetime import timedelta
import hashlib
import hmac
import secrets
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from .models import ConfirmacaoRealTeste, ControleConfirmacaoTeste, ResolucaoConfirmacaoTeste
from .transporte_email_teste import ConfiguracaoInvalida, EnvioNaoConfirmado, enviar

VALIDADE = timedelta(minutes=15)
MAX_TENTATIVAS = 5
MAX_EMISSOES_HORA = 3


def _validar_chave(chave):
    if not isinstance(chave, bytes) or len(chave) < 32:
        raise ConfiguracaoInvalida('Chave do teste indisponível ou insuficiente.')


def _resumo(chave, identificador, codigo):
    return hmac.new(chave, f'{identificador}:{codigo}'.encode('ascii'), hashlib.sha256).hexdigest()


def _bloquear_controle():
    # A atualização bloqueia uma linha existente em vez de contar linhas sem bloqueio.
    # No SQLite uma disputa pode falhar com banco bloqueado; isso não confirma nem envia.
    if ControleConfirmacaoTeste.objects.filter(pk=1).update(versao=F('versao') + 1) != 1:
        raise ConfiguracaoInvalida('Controle de confirmação de teste indisponível.')


def emitir(config, chave, transporte=enviar, *, ao_criar=None, escopo_cancelamento=None):
    """Gera desafio e tenta um único envio. Em falha, desafio é invalidado."""
    _validar_chave(chave)
    if not config.habilitado:
        raise ConfiguracaoInvalida('Transporte de teste não habilitado.')
    with transaction.atomic():
        _bloquear_controle()
        agora = timezone.now()
        anteriores = ConfirmacaoRealTeste.objects.all()
        if anteriores.filter(criado_em__gt=agora-timedelta(hours=1)).count() >= MAX_EMISSOES_HORA:
            raise ValueError('Limite de emissões de teste atingido.')
        if anteriores.filter(estado='enviando').exists():
            raise ValueError('Já existe um envio de teste em andamento; verifique antes de continuar.')
        if anteriores.filter(estado='incerto').exists():
            raise ValueError('Existe um envio de teste incerto; verifique antes de continuar.')
        aceitos = anteriores.filter(estado='aceito')
        if escopo_cancelamento is not None:
            aceitos = escopo_cancelamento(aceitos)
        else:
            # O ensaio isolado não deve cancelar códigos vinculados a pedidos.
            aceitos = aceitos.filter(vinculoconfirmacaopedidoteste__isnull=True)
        aceitos.update(estado='cancelado')
        identificador, codigo = uuid4(), f'{secrets.randbelow(1000000):06d}'
        registro = ConfirmacaoRealTeste.objects.create(identificador=identificador,
            resumo=_resumo(chave, identificador, codigo), criado_em=agora, expira_em=agora+VALIDADE)
        if ao_criar is not None:
            ao_criar(registro)
    try:
        transporte(config, identificador, codigo)
    except (EnvioNaoConfirmado, ConfiguracaoInvalida):
        ConfirmacaoRealTeste.objects.filter(pk=registro.pk, estado='enviando').update(estado='incerto')
        raise
    except Exception:
        ConfirmacaoRealTeste.objects.filter(pk=registro.pk, estado='enviando').update(estado='incerto')
        raise EnvioNaoConfirmado('Envio não confirmado. Verifique antes de tentar novamente.') from None
    if not ConfirmacaoRealTeste.objects.filter(pk=registro.pk, estado='enviando').update(estado='aceito'):
        raise EnvioNaoConfirmado('O desafio foi cancelado durante o envio. Verifique antes de tentar novamente.')
    return identificador


def confirmar(identificador, codigo, chave):
    """Confirma apenas uma vez; uma confirmação não concede acesso."""
    _validar_chave(chave)
    if not isinstance(codigo, str) or len(codigo) != 6 or not codigo.isascii() or not codigo.isdigit():
        codigo = 'invalido'
    with transaction.atomic():
        _bloquear_controle()
        try:
            registro = ConfirmacaoRealTeste.objects.get(identificador=identificador)
        except (ConfirmacaoRealTeste.DoesNotExist, ValueError, ValidationError):
            return False
        if registro.estado != 'aceito' or registro.expira_em <= timezone.now() or registro.tentativas >= MAX_TENTATIVAS:
            return False
        valido = hmac.compare_digest(registro.resumo, _resumo(chave, registro.identificador, codigo))
        if valido:
            registro.estado = 'confirmado'
            registro.save(update_fields=['estado'])
        else:
            registro.tentativas += 1
            registro.save(update_fields=['tentativas'])
        return valido


def resolver_ensaio_expirado(identificador, responsavel_id, processamento_encerrado=False):
    """Invalida ensaio expirado após conferência humana; nunca envia mensagem.

    A afirmação sobre processamento remoto é fornecida pelo operador e não é
    uma verificação automática. Sem interface, autorização ou uso em produção.
    """
    if processamento_encerrado is not True:
        raise ValueError('O processamento remoto precisa ser conferido antes da resolução.')
    with transaction.atomic():
        _bloquear_controle()
        responsavel = get_user_model().objects.filter(pk=responsavel_id, is_active=True, is_staff=True).first()
        if responsavel is None:
            raise PermissionError('Responsável de teste não autorizado.')
        try:
            registro = ConfirmacaoRealTeste.objects.get(identificador=identificador)
        except (ConfirmacaoRealTeste.DoesNotExist, ValueError, ValidationError):
            raise ValueError('Confirmação de teste indisponível.') from None
        if registro.estado not in ('enviando', 'incerto') or registro.expira_em > timezone.now():
            raise ValueError('Confirmação de teste não elegível para resolução.')
        anterior = registro.estado
        if ConfirmacaoRealTeste.objects.filter(pk=registro.pk, estado=anterior).update(estado='cancelado') != 1:
            raise ValueError('A confirmação mudou durante a resolução.')
        ResolucaoConfirmacaoTeste.objects.create(confirmacao=registro, responsavel=responsavel,
                                                estado_anterior=anterior)
