from threading import Barrier, Lock
from unittest import TestCase

from testar_concorrencia_ficticia import ensaiar
from alunos.transporte_email_teste import EnvioNaoConfirmado


class ConcorrenciaFicticiaTest(TestCase):
    def test_duas_chamadas_compartilham_id_e_nao_sao_repetidas(self):
        chamadas = []
        trava = Lock()
        simultaneas = Barrier(2, timeout=2)

        def transporte(config, identificador, codigo):
            with trava:
                chamadas.append((config, identificador, codigo))
                numero = len(chamadas)
            simultaneas.wait()
            if numero == 2:
                raise EnvioNaoConfirmado('O receptor respondeu com HTTP 404.')

        resultados = ensaiar(transporte)
        self.assertEqual(len(chamadas), 2)
        self.assertEqual(chamadas[0][1], chamadas[1][1])
        self.assertTrue(all(c[0].url.endswith('/webhook-test/suzano-confirmacao-ensaio-v1') for c in chamadas))
        self.assertTrue(all(c[0].destinatario == 'aluno@example.test' and c[2] == '123456' for c in chamadas))
        self.assertEqual(sum(r == 'aceito' for r in resultados), 1)
        self.assertTrue(any('HTTP 404' in r for r in resultados))

    def test_v2_e_url_ficticia_de_teste_e_versoes_desconhecidas_sao_recusadas(self):
        chamadas = []
        ensaiar(lambda config, identificador, codigo: chamadas.append(config.url), versao='v2')
        self.assertEqual(len(chamadas), 2)
        self.assertTrue(all(url.endswith('/webhook-test/suzano-confirmacao-ensaio-v2') for url in chamadas))
        with self.assertRaises(ValueError):
            ensaiar(lambda *args: self.fail('Não deveria chamar a rede.'), versao='producao')
