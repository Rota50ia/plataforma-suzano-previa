"""Somente simulação local: a caixa existe na memória e não envia e-mails."""
from datetime import timedelta
from threading import RLock
import secrets
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac
from .models import CodigoFicticio, PedidoFicticio

VALIDADE = timedelta(minutes=15)
MAX_TENTATIVAS = 5
MAX_EMISSOES_HORA = 3
_caixa = {}
_trava = RLock()


def endereco(pedido):
    # Somente nomes criados pelo comando de demonstração são aceitos.
    nome = pedido.aluno.username
    if nome not in ('dani_teste', 'eli_teste'):
        raise ValueError('Conta indisponível para esta simulação.')
    return f'{nome}@example.test'


def _resumo(pedido_id, codigo):
    return salted_hmac('suzano-simulacao', f'{pedido_id}:{codigo}', algorithm='sha256').hexdigest()


def confirmado(pedido):
    ultimo = pedido.codigos.order_by('-pk').first()
    return bool(ultimo and ultimo.usado and not ultimo.cancelado)


def emitir(pedido):
    endereco(pedido)
    agora = timezone.now()
    with _trava, transaction.atomic():
        atual = PedidoFicticio.objects.select_for_update().get(pk=pedido.pk)
        if atual.liberado_em or confirmado(atual):
            raise ValueError('Esta confirmação fictícia já foi concluída.')
        if atual.codigos.filter(criado_em__gt=agora-timedelta(hours=1)).count() >= MAX_EMISSOES_HORA:
            raise ValueError('Limite de códigos fictícios atingido. Aguarde antes de tentar novamente.')
        atual.codigos.filter(usado=False).update(cancelado=True)
        codigo = f'{secrets.randbelow(1000000):06d}'
        CodigoFicticio.objects.create(pedido=atual, resumo=_resumo(atual.pk, codigo),
                                      criado_em=agora, expira_em=agora+VALIDADE)
        _caixa[atual.pk] = codigo


def ler_caixa(pedido):
    endereco(pedido)
    with _trava:
        return _caixa.get(pedido.pk)


def confirmar(pedido, codigo):
    endereco(pedido)
    with _trava, transaction.atomic():
        atual = PedidoFicticio.objects.select_for_update().get(pk=pedido.pk)
        registro = atual.codigos.select_for_update().order_by('-pk').first()
        if (atual.liberado_em or not registro or registro.usado or registro.cancelado
                or registro.expira_em <= timezone.now() or registro.tentativas >= MAX_TENTATIVAS):
            return False
        valido = isinstance(codigo, str) and constant_time_compare(registro.resumo, _resumo(atual.pk, codigo[:100]))
        if valido:
            registro.usado = True
            registro.save(update_fields=['usado'])
            _caixa.pop(atual.pk, None)
        else:
            registro.tentativas += 1
            registro.save(update_fields=['tentativas'])
        return valido
