"""Verificações locais do cliente de duplicatas; não acessam a rede."""
import io
import json
from threading import Lock
from unittest import TestCase
from urllib.error import HTTPError, URLError

import testar_duplicatas_ensaio_v3 as cliente


class DuplicatasEnsaioV3Test(TestCase):
    def test_classifica_respostas_validas_sem_confundir_falhas(self):
        ident = 'id-ficticio'
        bruto = lambda dados: json.dumps(dados).encode()
        self.assertEqual(cliente.classificar(200, bruto({'aceito': True, 'id': ident}), ident), 'aceito')
        self.assertEqual(cliente.classificar(200, bruto({'aceito': True, 'id': 'outro'}), ident), 'inconclusivo')
        self.assertEqual(cliente.classificar(409, bruto({'aceito': False, 'mensagem': 'Reserva nao confirmada'}), ident), 'duplicado')
        self.assertEqual(cliente.classificar(429, bruto({'aceito': False, 'mensagem': 'Limite de teste atingido'}), ident), 'limitado')
        self.assertEqual(cliente.classificar(503, bruto({'aceito': False}), ident), 'inconclusivo')
        self.assertEqual(cliente.classificar(409, b'erro', ident), 'inconclusivo')
        self.assertEqual(cliente.classificar(409, b' ' * 4097, ident), 'inconclusivo')

    def test_seis_pedidos_simultaneos_usam_mesmo_identificador(self):
        ids, trava = [], Lock()

        def receptor_ficticio(ident):
            with trava:
                ids.append(ident)
                return 'aceito' if len(ids) == 1 else 'duplicado'

        respostas = cliente.ensaiar(enviar=receptor_ficticio)
        self.assertEqual(len(ids), 6)
        self.assertEqual(len(set(ids)), 1)
        self.assertEqual(respostas.count('aceito'), 1)
        self.assertEqual(respostas.count('duplicado'), 5)

    def test_erro_http_e_falha_de_rede_nao_sao_aceitacao(self):
        def duplicado(req, timeout):
            corpo = b'{"aceito": false, "mensagem": "Reserva nao confirmada"}'
            raise HTTPError(req.full_url, 409, 'duplicado', None, io.BytesIO(corpo))

        def desconectado(req, timeout):
            raise URLError('rede fictícia indisponível')

        self.assertEqual(cliente.solicitar('id-ficticio', abrir=duplicado), 'duplicado')
        self.assertEqual(cliente.solicitar('id-ficticio', abrir=desconectado), 'inconclusivo')
