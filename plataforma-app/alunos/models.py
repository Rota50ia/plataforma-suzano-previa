from django.conf import settings
from django.db import models
from django.utils import timezone


class Acesso(models.Model):
    aluno = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    inicio = models.DateField()
    fim_exclusivo = models.DateField()

    def vigente(self, hoje=None):
        hoje = hoje or timezone.localdate()
        return self.inicio <= hoje < self.fim_exclusivo


class Progresso(models.Model):
    aluno = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    aula = models.PositiveIntegerField()
    aberta_em = models.DateTimeField()
    praticada_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['aluno', 'aula'], name='uma_aula_por_aluno')]


class PedidoFicticio(models.Model):
    aluno = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    relacao = models.CharField(max_length=24, choices=[
        ('nao_informado', 'Ainda não informado'),
        ('mesma_pessoa', 'O próprio aluno comprou'),
        ('pessoas_diferentes', 'Outra pessoa comprou'),
    ], default='nao_informado')
    identidade = models.BooleanField(default=False)
    vinculo = models.BooleanField(default=False)
    direito = models.BooleanField(default=False)
    email = models.CharField(max_length=24, choices=[
        ('pendente', 'Pendente'),
        ('confirmado_simulado', 'Confirmação simulada'),
        ('revisao_whatsapp', 'Exceção com revisão pelo WhatsApp simulada'),
    ], default='pendente')
    revisao_humana = models.BooleanField(default=False)
    liberado_em = models.DateTimeField(null=True, blank=True)


class CodigoFicticio(models.Model):
    pedido = models.ForeignKey(PedidoFicticio, on_delete=models.CASCADE, related_name='codigos')
    resumo = models.CharField(max_length=64)
    criado_em = models.DateTimeField()
    expira_em = models.DateTimeField()
    tentativas = models.PositiveSmallIntegerField(default=0)
    usado = models.BooleanField(default=False)
    cancelado = models.BooleanField(default=False)


class ConfirmacaoRealTeste(models.Model):
    """Ensaio isolado: não representa uma matrícula ou autorização de aluno."""
    identificador = models.UUIDField(unique=True)
    resumo = models.CharField(max_length=64)
    criado_em = models.DateTimeField()
    expira_em = models.DateTimeField()
    estado = models.CharField(max_length=16, default='enviando')
    tentativas = models.PositiveSmallIntegerField(default=0)


class ControleConfirmacaoTeste(models.Model):
    """Linha única usada para serializar emissões do ensaio controlado."""
    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    versao = models.PositiveBigIntegerField(default=0)


class ResolucaoConfirmacaoTeste(models.Model):
    """Auditoria mínima da resolução do ensaio; não representa operação real."""
    confirmacao = models.OneToOneField(ConfirmacaoRealTeste, on_delete=models.PROTECT)
    responsavel = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    estado_anterior = models.CharField(max_length=16)
    criado_em = models.DateTimeField(default=timezone.now)


class VinculoConfirmacaoPedidoTeste(models.Model):
    """Vínculo de ensaio apenas para pedidos e endereços fictícios."""
    confirmacao = models.OneToOneField(ConfirmacaoRealTeste, on_delete=models.PROTECT)
    pedido = models.ForeignKey(PedidoFicticio, on_delete=models.PROTECT, related_name='confirmacoes_teste')
    finalidade = models.CharField(max_length=32, default='confirmar_email')
    resumo_destino = models.CharField(max_length=64)
