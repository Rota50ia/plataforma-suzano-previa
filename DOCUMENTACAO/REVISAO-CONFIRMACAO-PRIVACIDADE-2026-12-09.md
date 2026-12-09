# Privacidade da confirmação de acesso

Revisão local em 9/12/2026. O teste com envio real continua bloqueado; esta análise não examina os servidores ou seus logs.

## O que foi observado

- O ensaio de confirmação armazena um resumo com chave do código, não o código em texto. O código e o destinatário precisam transitar no corpo da solicitação HTTPS até o receptor durante uma tentativa de envio.
- As páginas de confirmação e de caixa fictícia usam `Cache-Control: no-store`, exigem login e acesso de equipe na implementação local. A caixa fictícia exibe o código por ser uma simulação e não serve para códigos reais. Em 9/12, as páginas de início, aula e conferência da aplicação local também receberam diretivas de não armazenamento e privacidade, verificadas em testes automatizados; isso não elimina dados de caches ou históricos anteriores nem substitui a configuração de produção.
- O transporte local está desabilitado por padrão, usa HTTPS e não faz redirecionamento nem repetição automática. Isso não comprova o sigilo em toda a infraestrutura.
- Nos dois fluxos V3 mostrados no n8n, o formulário Settings exibia `Do not save` para execuções manuais, bem-sucedidas e com erro, e `Default - Do not save` para progresso. Isso não garante que outros componentes ou históricos não armazenem dados.
- A configuração Django examinada é local: `DEBUG = True` e hosts locais. A prévia não está pronta para exposição ou dados reais; a configuração de produção precisa ser separada e revisada, incluindo erro, sessões, cookies, HTTPS e políticas de registro.
- Os arquivos `.env`, `.secrets`, bancos SQLite e fluxos locais com endereços estão cobertos pelo `.gitignore`; isso reduz inclusão acidental em novos commits, mas não verifica arquivos já rastreados nem o histórico.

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
