# Handoff — integração do SuzanoBot à prévia publicada

**Atualizado em 10 de dezembro de 2026.** Este handoff registra a etapa atual para continuar a integração sem repetir configurações já concluídas.

## Objetivo

Disponibilizar o SuzanoBot de revisão dentro da prévia já publicada em `https://suzano2.suzanoexpress.com.br`, protegida temporariamente por senha no cPanel. Os alunos ainda não têm acesso. A senha é uma proteção de entrada da prévia, não um sistema de contas de aluno.

## Estado confirmado

- O serviço SuzanoBot existente continua separado e funcionando na VPS. A revisão usa a rota privada `/v1/revisao/responder`; conteúdo de respostas continua identificado como material em revisão.
- Foi criado no EasyPanel o serviço isolado `suzanoblog/suzanobot-revisao`, que encaminha somente essa rota. O gateway tem token próprio no ambiente do servidor; não colocar token em JavaScript, Git, URL pública, captura de tela ou conversa.
- O domínio HTTPS do gateway é `https://suzanoblog-suzanobot-revisao.7lvlou.easypanel.host`. O endpoint `/healthz` respondeu `{"status":"ok"}`. O gateway foi testado na rede interna com resposta HTTP 400 a uma pergunta vazia, mostrando que alcança o bot; isso não é uma chamada válida de IA.
- Código da integração foi enviado ao GitHub: `plataforma-suzano-previa` commit `1675f87` e `suzano-bot-2.0` commit `c76bdda`.
- O pacote local `../PACOTE-SUZANOBOT-REVISAO.zip` contém somente `suzanobot-revisao.php` e `00-PLANEJAMENTO/suzanobot-previa.js`; ambos correspondem aos arquivos versionados. O PHP teve a sintaxe conferida. A interface foi verificada localmente, mas ainda não foi instalada nem testada ponta a ponta na hospedagem.
- Edilson criou a proteção por senha em **Privacidade de diretórios** para a raiz `suzano2.suzanoexpress.com.br` e confirmou que funcionou em janela anônima.

## Próximo passo

Preparar a configuração privada do PHP no cPanel:

1. No **Gerenciador de arquivos**, criar a pasta oculta `.suzanobot` diretamente em `/home1/suzano27/`, fora da pasta do domínio e de qualquer diretório público. Se ela já existir, não substituir seu conteúdo.
2. Nessa pasta, criar `revisao.json` com esta estrutura, sem enviar nem fotografar o token:

   ```json
   {
     "url": "https://suzanoblog-suzanobot-revisao.7lvlou.easypanel.host/v1/revisao/responder",
     "token": "COLE_AQUI_O_TOKEN_DE_REVISAO"
   }
   ```

   O token deve ser copiado do valor `SUZANO_TOKEN_REVISAO` no ambiente do gateway EasyPanel e colado diretamente no editor do arquivo. Nunca é necessário compartilhá-lo no chat.

3. Garantir acesso restrito aos arquivos (idealmente pasta `0700`, arquivo `0600`) e confirmar que o PHP da hospedagem consegue ler a configuração e criar o controle de limite dentro dessa pasta.
4. Antes de atualizar arquivos públicos, baixar uma cópia do atual `00-PLANEJAMENTO/suzanobot-previa.js` pelo cPanel. Depois enviar e extrair o ZIP na raiz exata do domínio, substituindo apenas `suzanobot-revisao.php` e `00-PLANEJAMENTO/suzanobot-previa.js`. Preservar `.htaccess`, `.htpasswd` e os demais arquivos existentes.
5. Em janela anônima, validar que a página e o PHP pedem autenticação. Já autenticado, abrir o bot e testar uma pergunta conhecida sobre o pandeiro; esperar uma resposta marcada como revisão. Pedir a fonte na mesma conversa para conferir a referência sem gerar outra chamada de IA.

## Se a integração não responder

- `{"status":"ok"}` em `/healthz` verifica apenas a saúde do gateway; não prova que o PHP da hospedagem está configurado.
- O PHP falha fechado se a hospedagem não fornecer `REMOTE_USER` e `AUTH_TYPE=Basic`, se não localizar `~/.suzanobot/revisao.json`, ou se HTTPS/cURL estiver indisponível. Diagnosticar somente indicadores booleanos e códigos de erro; nunca imprimir token ou conteúdo do arquivo.
- Não desativar validação TLS. Não deixar arquivo de diagnóstico no diretório público.
- Uma pergunta real pode gerar custo de API. Testar apenas uma pergunta conhecida e evitar dados pessoais.

## Arquivos e Git

- Integração e instruções técnicas: [DOCUMENTACAO/SUZANOBOT-REVISAO-PUBLICADA.md](DOCUMENTACAO/SUZANOBOT-REVISAO-PUBLICADA.md), [site/suzanobot-revisao.php](site/suzanobot-revisao.php), [site/00-PLANEJAMENTO/suzanobot-previa.js](site/00-PLANEJAMENTO/suzanobot-previa.js).
- O pacote ZIP fica na pasta pai do repositório, `../PACOTE-SUZANOBOT-REVISAO.zip`.
- Ao retomar, conferir `git status --short --branch` nos dois repositórios e preservar alterações anteriores do usuário. No momento deste registro, `plataforma-suzano-previa` tem modificações locais em `plataforma-app/README.md` e `plataforma-app/alunos/tests.py`; `suzano-bot-2.0` também tem alterações locais de pesquisa e handoff. Não descartar nem incluir essas alterações por acidente.
- O handoff e os passos no cPanel são documentação de trabalho; não significam que a integração já esteja publicada.
