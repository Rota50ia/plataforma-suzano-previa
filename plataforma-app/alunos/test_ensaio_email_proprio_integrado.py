"""Integração local da barreira com confirmação; transporte sempre fictício."""
import tempfile

from django.test import TestCase

from ensaio_email_proprio import ensaiar
from . import confirmacao_real_teste as servico
from .models import ConfirmacaoRealTeste, ControleConfirmacaoTeste
from .transporte_email_teste import ConfiguracaoTeste, EnvioNaoConfirmado


class EnsaioEmailProprioIntegradoTest(TestCase):
    def setUp(self):
        ControleConfirmacaoTeste.objects.get_or_create(pk=1)
        self.config = ConfiguracaoTeste(url='https://example.test/teste', host_autorizado='example.test',
                                        destinatario='aluno@example.test', chave='x' * 32, habilitado=True)

    def test_sucesso_e_bloqueio_de_segundo_envio(self):
        with tempfile.TemporaryDirectory() as pasta:
            codigos, mensagens = [], []
            def emitir(config, chave):
                return servico.emitir(config, chave, lambda c, i, codigo: codigos.append(codigo))
            self.assertEqual(ensaiar(pasta, self.config, lambda: None, emitir, servico.confirmar,
                                     lambda _: codigos[-1], mensagens.append), 0)
            self.assertEqual(ConfirmacaoRealTeste.objects.get().estado, 'confirmado')
            self.assertNotIn(codigos[0], ' '.join(mensagens))
            self.assertEqual(ensaiar(pasta, self.config, lambda: None, emitir, servico.confirmar,
                                     lambda _: codigos[-1], mensagens.append), 1)
            self.assertEqual(len(codigos), 1)

    def test_falha_mantem_incerto_e_bloqueio_local(self):
        with tempfile.TemporaryDirectory() as pasta:
            chamadas, mensagens = [], []
            def falhar(*args):
                chamadas.append(1)
                raise EnvioNaoConfirmado('falha fictícia')
            def emitir(config, chave):
                return servico.emitir(config, chave, falhar)
            self.assertEqual(ensaiar(pasta, self.config, lambda: None, emitir, servico.confirmar,
                                     lambda _: '', mensagens.append), 1)
            self.assertEqual(ConfirmacaoRealTeste.objects.get().estado, 'incerto')
            self.assertEqual(ensaiar(pasta, self.config, lambda: None, emitir, servico.confirmar,
                                     lambda _: '', mensagens.append), 1)
            self.assertEqual(chamadas, [1])
