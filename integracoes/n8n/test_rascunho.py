"""Verificações locais do contrato do rascunho; não executam o n8n ou SQL."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JSC = Path('/System/Library/Frameworks/JavaScriptCore.framework/Versions/A/Helpers/jsc')


class RascunhoN8nTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fluxo = json.loads((ROOT / 'rascunho-confirmacao-controlada.json').read_text(encoding='utf-8'))
        cls.nos = {no['name']: no for no in cls.fluxo['nodes']}

    def test_padrao_inativo_autenticado_sem_credenciais_e_sem_persistencia(self):
        self.assertFalse(self.fluxo['active'])
        self.assertEqual(self.nos['Receber teste autenticado']['parameters']['authentication'], 'headerAuth')
        self.assertEqual(self.nos['Receber teste autenticado']['parameters']['responseMode'], 'responseNode')
        self.assertTrue(all('credentials' not in no for no in self.fluxo['nodes']))
        self.assertEqual(self.fluxo['settings']['saveDataSuccessExecution'], 'none')
        self.assertEqual(self.fluxo['settings']['saveDataErrorExecution'], 'none')
        self.assertFalse(self.fluxo['settings']['saveManualExecutions'])
        self.assertFalse(self.fluxo['settings']['saveExecutionProgress'])

    def test_deduplicacao_e_resposta_correspondem_ao_cliente(self):
        reserva = self.nos['Reservar identificador']
        self.assertIn('ON CONFLICT DO NOTHING RETURNING', reserva['parameters']['query'])
        self.assertIn('$1::uuid', reserva['parameters']['query'])
        self.assertFalse(reserva['alwaysOutputData'])
        resposta = self.nos['Responder sem codigo']
        self.assertEqual(resposta['type'], 'n8n-nodes-base.respondToWebhook')
        self.assertIn('aceito: true', resposta['parameters']['responseBody'])
        self.assertNotIn('codigo', resposta['parameters']['responseBody'])

    def test_ensaio_usa_destino_ficticio_e_nao_tem_no_de_envio(self):
        ensaio = json.loads((ROOT / 'ensaio-confirmacao-sem-email.json').read_text(encoding='utf-8'))
        self.assertFalse(ensaio['active'])
        nos = {no['name']: no for no in ensaio['nodes']}
        self.assertIn('Simular envio', nos)
        self.assertFalse(any(no['type'] in ('n8n-nodes-base.httpRequest', 'n8n-nodes-base.gmail') for no in nos.values()))
        self.assertIn("const DESTINO = 'aluno@example.test';", nos['Validar pedido']['parameters']['jsCode'])
        self.assertEqual(nos['Receber teste autenticado']['parameters']['authentication'], 'headerAuth')
        self.assertEqual(nos['Receber teste autenticado']['parameters']['path'], 'suzano-confirmacao-ensaio-v1')

    def test_ensaio_v2_responde_falhas_sem_continuar_para_envio(self):
        fluxo = json.loads((ROOT / 'ensaio-respostas-controladas-v2.json').read_text(encoding='utf-8'))
        nos = {no['name']: no for no in fluxo['nodes']}
        self.assertFalse(fluxo['active'])
        self.assertTrue(all('credentials' not in no for no in fluxo['nodes']))
        self.assertFalse(any(no['type'] in ('n8n-nodes-base.httpRequest', 'n8n-nodes-base.gmail') for no in fluxo['nodes']))
        self.assertEqual(nos['Receber teste autenticado']['parameters']['path'], 'suzano-confirmacao-ensaio-v2')
        for origem, destino, status in (
            ('Validar pedido', 'Responder pedido invalido', 400),
            ('Reservar identificador', 'Responder falha de reserva', 503),
            ('Preparar mensagem', 'Responder reserva nao confirmada', 409),
        ):
            with self.subTest(origem=origem):
                self.assertEqual(nos[origem]['onError'], 'continueErrorOutput')
                self.assertEqual(fluxo['connections'][origem]['main'][1][0]['node'], destino)
                self.assertNotIn(destino, fluxo['connections'])
                parametros = nos[destino]['parameters']
                self.assertEqual(parametros['options']['responseCode'], status)
                self.assertFalse(json.loads(parametros['responseBody'])['aceito'])

    def test_rascunho_real_v2_permanece_bloqueado_e_retorna_envio_incerto(self):
        fluxo = json.loads((ROOT / 'rascunho-confirmacao-controlada-v2.json').read_text(encoding='utf-8'))
        nos = {no['name']: no for no in fluxo['nodes']}
        self.assertFalse(fluxo['active'])
        self.assertTrue(all('credentials' not in no for no in fluxo['nodes']))
        self.assertIn("const DESTINO = 'DESTINATARIO_DE_TESTE_NAO_CONFIGURADO'", nos['Validar pedido']['parameters']['jsCode'])
        self.assertEqual(nos['Receber teste autenticado']['parameters']['authentication'], 'headerAuth')
        self.assertEqual(nos['Receber teste autenticado']['parameters']['path'], 'suzano-confirmacao-controlada-v2')
        self.assertEqual(nos['Enviar pelo Gmail']['onError'], 'continueErrorOutput')
        saida_erro = fluxo['connections']['Enviar pelo Gmail']['main'][1][0]['node']
        self.assertEqual(saida_erro, 'Responder envio incerto')
        self.assertNotIn(saida_erro, fluxo['connections'])
        parametros = nos[saida_erro]['parameters']
        self.assertEqual(parametros['options']['responseCode'], 503)
        self.assertEqual(json.loads(parametros['responseBody']), {'aceito': False, 'mensagem': 'Envio nao confirmado'})

    def test_rascunho_v3_bloqueia_destino_e_exige_reserva_aceita(self):
        fluxo = json.loads((ROOT / 'rascunho-confirmacao-controlada-v3.json').read_text(encoding='utf-8'))
        nos = {no['name']: no for no in fluxo['nodes']}
        self.assertFalse(fluxo['active'])
        self.assertTrue(all('credentials' not in no for no in fluxo['nodes']))
        self.assertIn("const DESTINO = 'DESTINATARIO_DE_TESTE_NAO_CONFIGURADO'", nos['Validar pedido']['parameters']['jsCode'])
        self.assertEqual(nos['Receber teste autenticado']['parameters']['authentication'], 'headerAuth')
        self.assertEqual(nos['Receber teste autenticado']['parameters']['path'], 'suzano-confirmacao-controlada-v3')
        self.assertIn('suzano_receptor_ensaio.reservar($1::uuid)', nos['Reservar identificador']['parameters']['query'])
        for nome, resultado, sim, nao in (
            ('Reserva aceita?', 'aceito', 'Preparar mensagem', 'Limite atingido?'),
            ('Limite atingido?', 'limite', 'Responder limite', 'Pedido repetido?'),
            ('Pedido repetido?', 'duplicado', 'Responder duplicado', 'Responder falha de reserva'),
        ):
            self.assertEqual(nos[nome]['parameters']['conditions']['conditions'][0]['rightValue'], resultado)
            self.assertEqual(fluxo['connections'][nome]['main'][0][0]['node'], sim)
            self.assertEqual(fluxo['connections'][nome]['main'][1][0]['node'], nao)
        for nome, status in (('Responder limite', 429), ('Responder duplicado', 409), ('Responder falha de reserva', 503), ('Responder envio incerto', 503)):
            self.assertEqual(nos[nome]['parameters']['options']['responseCode'], status)
            self.assertNotIn(nome, fluxo['connections'])
        self.assertEqual(fluxo['connections']['Enviar pelo Gmail']['main'][1][0]['node'], 'Responder envio incerto')

    def test_v3_respostas_de_erro_nao_devolvem_dados_do_pedido(self):
        # As respostas de erro devem ser mensagens fixas, sem refletir dados do pedido.
        for arquivo in ('rascunho-confirmacao-controlada-v3.json', 'ensaio-confirmacao-v3-sem-email.json'):
            fluxo = json.loads((ROOT / arquivo).read_text(encoding='utf-8'))
            for no in fluxo['nodes']:
                if no['type'] != 'n8n-nodes-base.respondToWebhook' or no['name'] == 'Responder sem codigo':
                    continue
                with self.subTest(arquivo=arquivo, no=no['name']):
                    parametros = no['parameters']
                    self.assertIn(parametros['options']['responseCode'], (400, 409, 429, 503))
                    corpo = json.loads(parametros['responseBody'])
                    self.assertEqual(set(corpo), {'aceito', 'mensagem'})
                    self.assertIs(corpo['aceito'], False)
                    self.assertIn(corpo['mensagem'], ('Pedido nao aceito', 'Reserva nao confirmada',
                                                       'Envio nao confirmado', 'Limite de teste atingido'))

    @unittest.skipUnless(JSC.exists(), 'JavaScriptCore indisponível neste computador')
    def test_v3_sucesso_devolve_apenas_identificador_e_confirmacao(self):
        for arquivo in ('rascunho-confirmacao-controlada-v3.json', 'ensaio-confirmacao-v3-sem-email.json'):
            fluxo = json.loads((ROOT / arquivo).read_text(encoding='utf-8'))
            corpo = next(no for no in fluxo['nodes'] if no['name'] == 'Responder sem codigo')['parameters']['responseBody']
            self.assertTrue(corpo.startswith('={{') and corpo.endswith('}}'))
            expressao = corpo[3:-2].strip()
            teste = '''
            const pedido = {id:'01234567-89ab-4def-8123-456789abcdef',codigo:'123456',destinatario:'aluno@example.test'};
            function buscar() { return {first: () => ({json: pedido})}; }
            const resultado = new Function('$', 'return (' + SOURCE + ');')(buscar);
            if (JSON.stringify(Object.keys(resultado).sort()) !== JSON.stringify(['aceito','id'])) throw new Error('A resposta expôs campos inesperados');
            if (resultado.aceito !== true || resultado.id !== pedido.id) throw new Error('Confirmação incorreta');
            ''' .replace('SOURCE', json.dumps(expressao))
            resultado = subprocess.run([str(JSC), '-e', teste], capture_output=True, text=True, timeout=10)
            self.assertEqual(resultado.returncode, 0, resultado.stdout + resultado.stderr)

    @unittest.skipUnless(JSC.exists(), 'JavaScriptCore indisponível neste computador')
    def test_rascunho_v3_nao_prepara_mensagem_sem_reserva_aceita(self):
        fluxo = json.loads((ROOT / 'rascunho-confirmacao-controlada-v3.json').read_text(encoding='utf-8'))
        codigo = next(no for no in fluxo['nodes'] if no['name'] == 'Preparar mensagem')['parameters']['jsCode']
        teste = '''
        const src = SOURCE;
        const pedido = { id: '01234567-89ab-4def-8123-456789abcdef', codigo: '123456', destinatario: 'aluno@example.test' };
        function buscar() { return {first: () => ({json: pedido})}; }
        const buffer = {from: () => ({toString: () => 'YWJj'})};
        function executar(item) { return new Function('$', '$input', 'Buffer', src)(buscar, {first: () => ({json: item})}, buffer); }
        for (const item of [{identificador: pedido.id, resultado: 'limite'}, {identificador: pedido.id, resultado: 'duplicado'}, {identificador: 'outro', resultado: 'aceito'}, {}]) {
          let bloqueado = false; try { executar(item); } catch(e) { bloqueado = true; }
          if (!bloqueado) throw new Error('Reserva inválida deveria bloquear');
        }
        if (!executar({identificador: pedido.id, resultado: 'aceito'})[0].json.raw) throw new Error('Reserva válida recusada');
        '''.replace('SOURCE', json.dumps(codigo))
        resultado = subprocess.run([str(JSC), '-e', teste], capture_output=True, text=True, timeout=10)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)

    def test_ensaio_v3_usa_a_mesma_logica_sem_chamada_de_envio(self):
        ensaio = json.loads((ROOT / 'ensaio-confirmacao-v3-sem-email.json').read_text(encoding='utf-8'))
        real = json.loads((ROOT / 'rascunho-confirmacao-controlada-v3.json').read_text(encoding='utf-8'))
        nos = {no['name']: no for no in ensaio['nodes']}
        reais = {no['name']: no for no in real['nodes']}
        self.assertFalse(ensaio['active'])
        self.assertTrue(all('credentials' not in no for no in ensaio['nodes']))
        self.assertFalse(any(no['type'] in ('n8n-nodes-base.httpRequest', 'n8n-nodes-base.gmail') for no in ensaio['nodes']))
        self.assertNotIn('Responder envio incerto', nos)
        self.assertEqual(nos['Receber teste autenticado']['parameters']['path'], 'suzano-confirmacao-ensaio-v3')
        self.assertIn("const DESTINO = 'aluno@example.test'", nos['Validar pedido']['parameters']['jsCode'])
        for nome in ('Reservar identificador', 'Reserva aceita?', 'Limite atingido?', 'Pedido repetido?', 'Preparar mensagem'):
            self.assertEqual(nos[nome]['parameters'], reais[nome]['parameters'])
        self.assertEqual(ensaio['connections']['Preparar mensagem']['main'][0][0]['node'], 'Simular envio')
        self.assertEqual(ensaio['connections']['Simular envio']['main'][0][0]['node'], 'Responder sem codigo')

    def test_falha_de_envio_e_simulada_sem_contato_externo(self):
        fluxo = json.loads((ROOT / 'ensaio-falha-envio-sem-email.json').read_text(encoding='utf-8'))
        nos = {no['name']: no for no in fluxo['nodes']}
        self.assertFalse(fluxo['active'])
        self.assertTrue(all('credentials' not in no for no in fluxo['nodes']))
        self.assertFalse(any(no['type'] in ('n8n-nodes-base.httpRequest', 'n8n-nodes-base.gmail') for no in fluxo['nodes']))
        self.assertIn('throw new Error', nos['Simular envio']['parameters']['jsCode'])
        self.assertEqual(nos['Simular envio']['onError'], 'continueErrorOutput')
        self.assertEqual(fluxo['connections']['Simular envio']['main'][1][0]['node'], 'Responder envio incerto')
        self.assertEqual(nos['Responder envio incerto']['parameters']['options']['responseCode'], 503)
        self.assertFalse(json.loads(nos['Responder envio incerto']['parameters']['responseBody'])['aceito'])

    def test_limite_no_n8n_tem_caminhos_separados_e_nao_envia_email(self):
        fluxo = json.loads((ROOT / 'ensaio-limite-sem-email.json').read_text(encoding='utf-8'))
        nos = {no['name']: no for no in fluxo['nodes']}
        self.assertFalse(fluxo['active'])
        self.assertTrue(all('credentials' not in no for no in fluxo['nodes']))
        self.assertFalse(any(no['type'] in ('n8n-nodes-base.httpRequest', 'n8n-nodes-base.gmail') for no in fluxo['nodes']))
        self.assertEqual(nos['Receber teste autenticado']['parameters']['authentication'], 'headerAuth')
        self.assertIn('suzano_receptor_ensaio.reservar($1::uuid)', nos['Reservar identificador']['parameters']['query'])
        for nome, resultado, caminho_verdadeiro, caminho_falso in (
            ('Reserva aceita?', 'aceito', 'Preparar mensagem', 'Limite atingido?'),
            ('Limite atingido?', 'limite', 'Responder limite', 'Pedido repetido?'),
            ('Pedido repetido?', 'duplicado', 'Responder duplicado', 'Responder falha de reserva'),
        ):
            with self.subTest(no=nome):
                self.assertEqual(nos[nome]['parameters']['conditions']['conditions'][0]['rightValue'], resultado)
                self.assertEqual(fluxo['connections'][nome]['main'][0][0]['node'], caminho_verdadeiro)
                self.assertEqual(fluxo['connections'][nome]['main'][1][0]['node'], caminho_falso)
        self.assertEqual(nos['Responder limite']['parameters']['options']['responseCode'], 429)
        self.assertEqual(nos['Responder duplicado']['parameters']['options']['responseCode'], 409)
        self.assertEqual(nos['Responder falha de reserva']['parameters']['options']['responseCode'], 503)

    def test_instalacao_de_limite_exige_banco_e_role_especificos(self):
        sql = (ROOT / 'limite-receptor-instalacao-ensaio.sql').read_text(encoding='utf-8')
        self.assertIn("current_database() <> 'suzano_plataforma_teste'", sql)
        self.assertIn("current_user <> 'suzano_plataforma_teste'", sql)
        self.assertIn("rolname = 'suzano_receptor_n8n_teste'", sql)
        self.assertIn('SECURITY DEFINER', sql)
        self.assertIn('SET search_path = pg_catalog', sql)
        self.assertIn('REVOKE ALL ON ALL TABLES IN SCHEMA suzano_receptor_ensaio FROM PUBLIC', sql)
        self.assertIn('GRANT EXECUTE ON FUNCTION suzano_receptor_ensaio.reservar(uuid) TO suzano_receptor_n8n_teste', sql)
        self.assertNotIn('GRANT SELECT', sql)
        self.assertNotIn('GRANT INSERT', sql)

    @unittest.skipUnless(JSC.exists(), 'JavaScriptCore indisponível neste computador')
    def test_destino_unico_e_validacao_de_entrada(self):
        codigo = self.nos['Validar pedido']['parameters']['jsCode']
        teste = '''
        const original = SOURCE;
        const dados = {id:'01234567-89ab-4def-8123-456789abcdef', codigo:'123456', destinatario:'aluno@example.test'};
        function executar(src, body) { return new Function('$json', src)({body}); }
        function exigeErro(src, body) { let falhou = false; try { executar(src, body); } catch(e) { falhou = true; } if (!falhou) throw new Error('Esperava bloqueio'); }
        exigeErro(original, dados);
        const pronto = original.replace("'DESTINATARIO_DE_TESTE_NAO_CONFIGURADO'", "'aluno@example.test'");
        if (executar(pronto, dados)[0].json.codigo !== '123456') throw new Error('Pedido válido recusado');
        for (const alteracao of [{codigo:'12345'}, {destinatario:'outro@example.test'}, {id:'invalido'}, {extra:'x'}])
          exigeErro(pronto, Object.assign({}, dados, alteracao));
        '''.replace('SOURCE', json.dumps(codigo))
        resultado = subprocess.run([str(JSC), '-e', teste], capture_output=True, text=True, timeout=10)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)

    @unittest.skipUnless(JSC.exists(), 'JavaScriptCore indisponível neste computador')
    def test_mensagem_exige_reserva_confirmada_no_banco(self):
        for arquivo in ('rascunho-confirmacao-controlada.json', 'ensaio-confirmacao-sem-email.json'):
            fluxo = json.loads((ROOT / arquivo).read_text(encoding='utf-8'))
            codigo = next(no for no in fluxo['nodes'] if no['name'] == 'Preparar mensagem')['parameters']['jsCode']
            teste = '''
            const src = SOURCE;
            const pedido = { id: '01234567-89ab-4def-8123-456789abcdef', codigo: '123456', destinatario: 'aluno@example.test' };
            function buscar() { return {first: () => ({json: pedido})}; }
            const buffer = {from: () => ({toString: () => 'YWJj'})};
            function executar(item) { return new Function('$', '$input', 'Buffer', src)(buscar, {first: () => ({json: item})}, buffer); }
            let falhou = false; try { executar({success:true}); } catch(e) { falhou = true; }
            if (!falhou) throw new Error('Resposta vazia deve bloquear');
            falhou = false; try { executar({identificador:'outro'}); } catch(e) { falhou = true; }
            if (!falhou) throw new Error('Identificador diferente deve bloquear');
            if (!executar({identificador:pedido.id})[0].json.raw) throw new Error('Reserva válida recusada');
            '''.replace('SOURCE', json.dumps(codigo))
            with self.subTest(arquivo=arquivo):
                resultado = subprocess.run([str(JSC), '-e', teste], capture_output=True, text=True, timeout=10)
                self.assertEqual(resultado.returncode, 0, resultado.stderr)


if __name__ == '__main__':
    unittest.main()
