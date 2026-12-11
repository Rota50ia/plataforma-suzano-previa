# Privacidade da confirmação de acesso

## Atualização de 11/12 — evidências e próximos pontos

Edilson já mostrou as configurações dos dois fluxos V3 e, depois, confirmou os valores de armazenamento no rascunho com Gmail: execuções manuais, bem-sucedidas e com erro em `Do not save`, e progresso em `Default - Do not save`. Não repetir a conferência como se não tivesse ocorrido. Isso demonstra os valores mostrados no n8n naquele momento; não demonstra ausência de informações no editor durante a execução, em logs externos, backups ou em versões anteriores.

Os ensaios mais recentes sem Gmail confirmaram recusa sem credencial (HTTP 403), recusa de destinatário fictício diferente (HTTP 400), resposta do transporte e uso único do código na aplicação isolada. São evidências de teste, não uma verificação completa das credenciais do rascunho de envio nem da retenção dos componentes. A revisão anterior dos logs do n8n e Traefik foi parcial e não deve ser tratada como auditoria completa.

Após os testes, Edilson informou que a lista `Executions` do fluxo isolado estava vazia. Essa observação cobre o histórico exibido para esse fluxo naquele momento; não comprova ausência de dados no editor, em outros fluxos, logs, backups ou infraestrutura.

Na VPS, Edilson consultou contagens dos logs das duas horas anteriores, sem exibir conteúdo: no serviço `edilson_dark_n8n`, 8 linhas e nenhuma ocorrência pesquisada; no `easypanel-traefik`, 210 linhas, das quais 3 mencionaram o caminho do ensaio isolado e nenhuma continha os marcadores fictícios pesquisados de destinatário, código ou credencial. Não foram identificadas linhas do ensaio nos logs do n8n e a consulta não prova que os dados não tenham sido registrados em outro período, formato, serviço ou camada. O ensaio não usava Gmail e não demonstra privacidade do envio real.

Antes do futuro envio à própria caixa de Edilson, falta completar a análise do caminho de dados e da recuperação de falhas, com evidências proporcionais ao teste: conferir o que fica disponível no editor durante a execução e nos componentes de registro relevantes, limitar acesso e retenção, e definir como agir se a entrega ficar incerta. O rascunho local mantém o destino bloqueado; o teste não foi feito. O fluxo de alunos e o ambiente definitivo exigem revisão separada.

Os parágrafos a seguir registram a revisão local de 9/12/2026. Naquela data, o teste com envio real ainda estava bloqueado e a análise não examinava os servidores ou seus logs; as evidências posteriores estão na atualização acima e no [handoff de 11/12](../HANDOFF-ACESSO-CONFIRMACAO-2026-12-11.md).

## O que foi observado

- O ensaio de confirmação armazena um resumo com chave do código, não o código em texto. O código e o destinatário precisam transitar no corpo da solicitação HTTPS até o receptor durante uma tentativa de envio.
- As páginas de confirmação e de caixa fictícia usam `Cache-Control: no-store`, exigem login e acesso de equipe na implementação local. A caixa fictícia exibe o código por ser uma simulação e não serve para códigos reais. Em 9/12, as páginas de início, aula e conferência da aplicação local também receberam diretivas de não armazenamento e privacidade, verificadas em testes automatizados; isso não elimina dados de caches ou históricos anteriores nem substitui a configuração de produção.
- O transporte local está desabilitado por padrão, usa HTTPS e não faz redirecionamento nem repetição automática. Isso não comprova o sigilo em toda a infraestrutura.
- Nos dois fluxos V3 mostrados no n8n, o formulário Settings exibia `Do not save` para execuções manuais, bem-sucedidas e com erro, e `Default - Do not save` para progresso. Isso não garante que outros componentes ou históricos não armazenem dados.
- A configuração Django examinada é local: `DEBUG = True` e hosts locais. A prévia não está pronta para exposição ou dados reais; a configuração de produção precisa ser separada e revisada, incluindo erro, sessões, cookies, HTTPS e políticas de registro.
- Os arquivos `.env`, `.secrets`, bancos SQLite e fluxos locais com endereços estão cobertos pelo `.gitignore`; isso reduz inclusão acidental em novos commits, mas não verifica arquivos já rastreados nem o histórico.

Em 11/12, uma busca pelos nomes de arquivos atualmente rastreados não encontrou `.env`, `.secrets`, arquivos `.sqlite3` ou `*.local.json` nesses padrões. Isso não examina o conteúdo dos demais arquivos, o histórico Git, cópias locais ou outros nomes que possam conter dados sensíveis.

## Pendências para o fluxo real

1. Mapear o caminho completo do código e do endereço: navegador, aplicação, proxy, n8n, Gmail, suporte e caixa do destinatário; identificar quem acessa cada parte e por quanto tempo.
2. Verificar em ambiente fictício o comportamento de logs de aplicação, n8n, proxy, serviços e observabilidade, incluindo exceções e cabeçalhos. Usar somente marcadores fictícios e reportar contagens ou presença/ausência, sem copiar conteúdos sensíveis.
3. Revisar retenção e exclusão de registros antigos, backups e permissões. A configuração `Do not save` atual não apaga automaticamente histórico anterior.
4. Preparar configuração de implantação separada da prévia: `DEBUG` desligado, TLS, gestão de segredos, hosts, proteção de sessão e tratamento de erros, com verificações apropriadas ao ambiente real.
5. Definir quais dados mínimos a equipe precisa para acompanhar um pedido e como atender um incidente sem solicitar códigos ou credenciais na conversa.
6. Antes de qualquer teste com código real, avaliar a exposição no editor do n8n e em todas as demais camadas; não usar a caixa fictícia nem a prévia local como fluxo real.

Estas são pendências de projeto e revisão, não comprovação de falha concreta nem autorização para ativar, publicar ou alterar os serviços.

## Respostas dos arquivos V3 revisadas localmente

Em 9/12, duas verificações foram adicionadas à suíte local dos arquivos do rascunho e do ensaio V3. Elas conferem que os corpos de erro são JSON fixo com apenas estado e mensagem genérica e que a expressão de sucesso, quando avaliada com pedido fictício, retorna somente aceitação e identificador. Os 15 testes locais de `integracoes/n8n/test_rascunho.py` passaram.

Essas verificações analisam os arquivos e uma expressão simulada: não confirmam que os fluxos importados sejam idênticos, que o n8n execute os nós da mesma maneira, nem que logs, editor, proxy ou outros componentes estejam livres de dados.
