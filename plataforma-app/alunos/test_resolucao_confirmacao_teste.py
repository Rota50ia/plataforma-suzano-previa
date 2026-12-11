"""Resolução humana simulada; não testa o ambiente de produção."""
from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from . import confirmacao_real_teste as servico
from .models import ConfirmacaoRealTeste, ControleConfirmacaoTeste, ResolucaoConfirmacaoTeste
from .transporte_email_teste import ConfiguracaoTeste, EnvioNaoConfirmado


class ResolucaoConfirmacaoTesteTest(TestCase):
    def setUp(self):
        ControleConfirmacaoTeste.objects.get_or_create(pk=1)
        self.operador = get_user_model().objects.create_user(username='equipe', is_staff=True)
        self.aluno = get_user_model().objects.create_user(username='aluno')
        self.config = ConfiguracaoTeste(url='https://example.test/receber', host_autorizado='example.test',
                                       destinatario='aluno@example.test', chave='f' * 32, habilitado=True)
        self.chave = b'k' * 32
        self.codigo = None

        def falhar(config, identificador, codigo):
            self.codigo = codigo
            raise EnvioNaoConfirmado('Falha fictícia')

        with self.assertRaises(EnvioNaoConfirmado):
            servico.emitir(self.config, self.chave, falhar)
        self.registro = ConfirmacaoRealTeste.objects.get()

    def expirar(self):
        self.registro.expira_em = timezone.now() - timedelta(seconds=1)
        self.registro.save(update_fields=['expira_em'])

    def resolver(self, **kwargs):
        servico.resolver_ensaio_expirado(self.registro.identificador, self.operador.pk,
                                         processamento_encerrado=kwargs.get('encerrado', True))

    def test_resolucao_registra_operador_invalida_codigo_e_nao_envia(self):
        self.expirar()
        self.resolver()
        self.registro.refresh_from_db()
        self.assertEqual(self.registro.estado, 'cancelado')
        auditoria = ResolucaoConfirmacaoTeste.objects.get()
        self.assertEqual((auditoria.responsavel, auditoria.estado_anterior), (self.operador, 'incerto'))
        self.assertFalse(servico.confirmar(self.registro.identificador, self.codigo, self.chave))
        chamadas = []
        servico.emitir(self.config, self.chave, lambda *args: chamadas.append(1))
        self.assertEqual(chamadas, [1])
        with self.assertRaises(ValueError):
            self.resolver()

    def test_exige_expiracao_e_verificacao_de_encerramento(self):
        with self.assertRaises(ValueError):
            self.resolver()
        self.expirar()
        with self.assertRaises(ValueError):
            self.resolver(encerrado=False)
        self.registro.refresh_from_db()
        self.assertEqual(self.registro.estado, 'incerto')
        self.assertFalse(ResolucaoConfirmacaoTeste.objects.exists())

    def test_exige_responsavel_ativo_da_equipe(self):
        self.expirar()
        with self.assertRaises(PermissionError):
            servico.resolver_ensaio_expirado(self.registro.identificador, self.aluno.pk, True)
        self.operador.is_active = False
        self.operador.save(update_fields=['is_active'])
        with self.assertRaises(PermissionError):
            self.resolver()
        self.assertFalse(ResolucaoConfirmacaoTeste.objects.exists())

    def test_interrupcao_em_andamento_pode_ser_resolvida_somente_apos_expiracao(self):
        self.registro.estado = 'enviando'
        self.registro.save(update_fields=['estado'])
        self.expirar()
        self.resolver()
        self.registro.refresh_from_db()
        self.assertEqual(self.registro.estado, 'cancelado')
        self.assertEqual(ResolucaoConfirmacaoTeste.objects.get().estado_anterior, 'enviando')

    def test_falha_na_auditoria_reverte_o_cancelamento(self):
        self.expirar()
        with patch.object(ResolucaoConfirmacaoTeste.objects, 'create', side_effect=RuntimeError('teste')):
            with self.assertRaises(RuntimeError):
                self.resolver()
        self.registro.refresh_from_db()
        self.assertEqual(self.registro.estado, 'incerto')
        self.assertFalse(ResolucaoConfirmacaoTeste.objects.exists())

    def test_resposta_tardia_nao_reabilita_codigo_cancelado(self):
        self.expirar()
        self.resolver()
        codigos = []

        def transporte_tardio(config, identificador, codigo):
            codigos.append(codigo)
            registro = ConfirmacaoRealTeste.objects.get(identificador=identificador)
            registro.expira_em = timezone.now() - timedelta(seconds=1)
            registro.save(update_fields=['expira_em'])
            # Simula uma conferência equivocada enquanto o transporte ainda termina.
            servico.resolver_ensaio_expirado(identificador, self.operador.pk, True)

        with self.assertRaises(EnvioNaoConfirmado):
            servico.emitir(self.config, self.chave, transporte_tardio)
        ultimo = ConfirmacaoRealTeste.objects.order_by('-criado_em').first()
        self.assertEqual(ultimo.estado, 'cancelado')
        self.assertFalse(servico.confirmar(ultimo.identificador, codigos[0], self.chave))
