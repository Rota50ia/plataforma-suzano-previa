"""Prova local de vínculo a pedido fictício; sem interface ou dados reais."""
import hashlib
import hmac

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction

from . import confirmacao_real_teste as servico, email_ficticio
from .models import ConfirmacaoRealTeste, PedidoFicticio, VinculoConfirmacaoPedidoTeste

FINALIDADE = 'confirmar_email'


def _autorizar(pedido, responsavel_id):
    usuario = get_user_model().objects.filter(pk=responsavel_id, is_active=True).first()
    if usuario is None or (not usuario.is_staff and usuario.pk != pedido.aluno_id):
        raise PermissionError('Pedido de teste indisponível.')


def _resumo_destino(chave, pedido_id, destino):
    dados = f'{FINALIDADE}:{pedido_id}:{destino}'.encode('utf-8')
    return hmac.new(chave, dados, hashlib.sha256).hexdigest()


def emitir(pedido_id, responsavel_id, config, chave, transporte):
    """Associa o desafio antes de tentar o transporte, somente em teste."""
    def vincular(registro):
        try:
            pedido = PedidoFicticio.objects.select_for_update().select_related('aluno').get(pk=pedido_id)
        except (PedidoFicticio.DoesNotExist, ValueError, ValidationError):
            raise PermissionError('Pedido de teste indisponível.') from None
        _autorizar(pedido, responsavel_id)
        destino = email_ficticio.endereco(pedido)
        if pedido.liberado_em or config.destinatario != destino:
            raise ValueError('Pedido ou destinatário fictício indisponível.')
        if VinculoConfirmacaoPedidoTeste.objects.filter(pedido=pedido, confirmacao__estado='confirmado').exists():
            raise ValueError('Pedido de teste já possui confirmação concluída.')
        VinculoConfirmacaoPedidoTeste.objects.create(
            confirmacao=registro, pedido=pedido, finalidade=FINALIDADE,
            resumo_destino=_resumo_destino(chave, pedido.pk, destino),
        )
    def desafios_do_pedido(anteriores):
        return anteriores.filter(vinculoconfirmacaopedidoteste__pedido_id=pedido_id)
    return servico.emitir(config, chave, transporte, ao_criar=vincular,
                          escopo_cancelamento=desafios_do_pedido)


def confirmar(pedido_id, responsavel_id, identificador, codigo, chave):
    """Confirma apenas o desafio do pedido autorizado e do endereço original."""
    servico._validar_chave(chave)
    with transaction.atomic():
        servico._bloquear_controle()
        try:
            pedido = PedidoFicticio.objects.select_for_update().select_related('aluno').get(pk=pedido_id)
        except (PedidoFicticio.DoesNotExist, ValueError, ValidationError):
            raise PermissionError('Pedido de teste indisponível.') from None
        _autorizar(pedido, responsavel_id)
        try:
            vinculo = VinculoConfirmacaoPedidoTeste.objects.select_related('confirmacao').get(
                pedido=pedido, confirmacao__identificador=identificador, finalidade=FINALIDADE)
        except (VinculoConfirmacaoPedidoTeste.DoesNotExist, ValueError, ValidationError):
            return False
        try:
            destino = email_ficticio.endereco(pedido)
        except ValueError:
            destino = None
        if destino is None or not hmac.compare_digest(vinculo.resumo_destino,
                                                     _resumo_destino(chave, pedido.pk, destino)):
            ConfirmacaoRealTeste.objects.filter(pk=vinculo.confirmacao_id, estado='aceito').update(estado='cancelado')
            return False
        if pedido.liberado_em:
            return False
        return servico.confirmar(identificador, codigo, chave)
