# Handoff — diagnóstico do SuzanoBot na prévia

## Atualização de 11/12 — prazo e retomada

Edilson informou prazo até **20/12/2026** e pouco tempo disponível diariamente. Perguntou especificamente o que falta para o bot ficar operacional. A obrigatoriedade do SuzanoBot no primeiro grupo ainda não foi decidida; não adiá-lo como se isso estivesse aprovado. O [plano mestre atualizado](../suzano-bot-2.0/DOCUMENTACAO/PLANO-OPERACIONAL-2027/PLANO-MESTRE-OPERACIONAL-2027.md) contém marcos propostos, sem garantia de prazo ou autorização de abertura.

**Situação:** o serviço já respondeu perguntas com fontes em teste local por ponte SSH; a janela na prévia publicada abre, mas a consulta falhou. O HTTP 503 anterior era genérico e a causa ainda não foi determinada. Para operar na prévia privada: diagnosticar o contexto do PHP web, configuração privada, permissões, cURL e rede; corrigir somente a causa confirmada; depois testar uma pergunta conhecida e sua fonte. Não repetir perguntas até haver motivo diagnóstico, e nunca solicitar ou exibir token.

**Para alunos reais:** além do teste ponta a ponta, conectar o bot ao acesso individual da plataforma, revisar limites e custos, testar falhas e suporte e definir conteúdo e fontes aprovados. A base de revisão das 500 perguntas não equivale a 500 respostas aprovadas. Pode-se propor um conjunto inicial menor e revisado; o escopo pedagógico continua a decidir com Edilson.

**Acesso SSH da HostGator:** em tentativa posterior, uma chave privada foi compartilhada na conversa e deve ser tratada como comprometida. Edilson foi orientado a desautorizar a chave anterior, criou outra e informou que a configuração no cPanel estava correta; não houve verificação independente da desautorização da chave antiga. Antes de depender desse acesso, confirmar a revogação da chave anterior sem exibir qualquer chave ou senha. A chave nova foi baixada para o Mac e teve permissões locais restringidas. O ambiente do agente não pôde abrir conexão à porta SSH, enquanto uma tentativa no Terminal de Edilson chegou a pedir senha da conta. Não há confirmação de que a identidade do servidor foi verificada ou de que a autenticação por chave funcionou. A investigação foi pausada a pedido de Edilson para retomar o n8n.

**Atualizado em 10 de dezembro de 2026, por volta das 16h (Brasília).** Continuação de `HANDOFF-SUZANOBOT-REVISAO-2026-12-10.md`. O usuário pediu para encerrar e retomar em outra sessão.

## Objetivo e situação atual

Concluir a integração do SuzanoBot de revisão à prévia protegida em `https://suzano2.suzanoexpress.com.br`. A interface de conversa já abre, mas a consulta ainda falha. **Não afirmar que a integração está funcionando ponta a ponta.**

Na última tentativa, ao perguntar “O que é o pandeiro?”, a interface exibiu “Não foi possível consultar o SuzanoBot agora. Tente novamente mais tarde.” Em uma tentativa anterior, a aba Network mostrou `suzanobot-revisao.php` com HTTP **503** e resposta:

```json
{"erro":"Revisão temporariamente indisponível."}
```

Esse erro genérico é produzido em várias verificações do PHP e não identifica sozinho a causa. Não foi capturada a resposta da tentativa mais recente, feita depois da orientação para corrigir a permissão da pasta. A mensagem na interface continuou igual, mas não prova que o retorno específico permaneceu o mesmo.

## O que foi feito nesta sessão

- `git status` nos dois repositórios confirmou alterações locais preexistentes, que foram preservadas. O handoff anterior também está sem rastreamento no repositório da prévia. Não descartar nem incluir alterações por acidente.
- O ZIP local `../PACOTE-SUZANOBOT-REVISAO.zip` foi conferido: contém apenas `suzanobot-revisao.php` e `00-PLANEJAMENTO/suzanobot-previa.js`; ambos correspondiam aos arquivos locais versionados.
- O usuário criou `.suzanobot` na pasta inicial da conta e `revisao.json` dentro dela, informando que colou diretamente o valor de `SUZANO_TOKEN_REVISAO` do EasyPanel. **Não pedir nem registrar o token em chat, capturas, logs ou arquivos públicos.** A localização informada é `/home1/suzano27/.suzanobot/revisao.json`; ela ainda não foi verificada tecnicamente pelo processo PHP da hospedagem.
- O usuário baixou uma cópia do `suzanobot-previa.js` anterior antes da substituição.
- O ZIP foi enviado e extraído no cPanel. O PHP `suzanobot-revisao.php` foi visto na raiz do domínio, com aproximadamente 6,49 KB. Abrir o PHP diretamente retornou “Método indisponível”, comportamento esperado para GET, e o usuário informou que a proteção de usuário e senha foi solicitada. Isso não comprova a configuração da consulta POST.
- A primeira extração ou upload não substituiu o JavaScript antigo. Após navegar pelo link do diretório de `suzano2.suzanoexpress.com.br` na tela **Domínios** do cPanel e fazer o upload com sobrescrita, o usuário confirmou que o arquivo passou a ter 6,18 KB e que sua primeira linha começa com `/* Conversa privada de revisão`. A janela de conversa então passou a abrir.
- Na raiz do domínio, as capturas mostraram também `PACOTE-SUZANOBOT-REVISAO.zip` e outro arquivo chamado `suzano-express-previa-ok.zip`. Não há confirmação de remoção de nenhum deles; não excluir arquivos sem verificar seu propósito e as consequências.
- A pasta `.suzanobot` apareceu em captura com permissão **600**, sem execução. Foi orientado alterá-la para **700**, mantendo o arquivo `revisao.json` com **600**. O usuário prosseguiu para novo teste, mas não confirmou explicitamente os valores finais; verificar antes de concluir que a correção foi aplicada. Permissões restritas só funcionarão se o processo PHP tiver acesso como o proprietário apropriado.

## Próximo passo recomendado

O usuário manifestou frustração com a repetição de testes que não explicavam a causa. Seja objetivo, faça diagnóstico com evidências e evite novas perguntas ao bot até haver motivo para testar.

Foi perguntado se a ferramenta **Terminal** aparece no cPanel, mas o usuário solicitou este handoff antes de responder. Se estiver disponível, preparar uma verificação segura que apresente apenas indicadores e códigos, sem ler ou imprimir o token, perguntas, conteúdo de configuração ou credenciais. Não deixar diagnóstico no diretório público. Lembrar que o PHP de linha de comando pode rodar com usuário, HOME, módulos e permissões diferentes do PHP web; resultados CLI, isoladamente, não provam o comportamento da hospedagem web.

Verificar, sem expor segredos:

1. Permissões finais da pasta e do arquivo; existência e legibilidade pelo contexto do PHP web e possibilidade de criar o controle de limite dentro da pasta privada.
2. HOME real detectado pelo PHP web e localização da pasta privada em relação ao document root; diagnosticar com indicadores booleanos, evitando caminhos sensíveis desnecessários.
3. Se o JSON é válido, se URL e token atendem às validações do PHP e se cURL está disponível; imprimir somente indicadores, nunca valores de credenciais.
4. Se necessário, verificar logs apropriados do servidor com cuidado para não expor informações privadas. A resposta `Revisão temporariamente indisponível` pode corresponder a várias verificações antes da chamada ao gateway. O PHP também pode retornar outra mensagem 503 caso a chamada ao gateway falhe.
5. Só após corrigir a causa, testar uma pergunta conhecida e pedir a fonte na mesma conversa. Uma pergunta real pode gerar custo de API.

Não desativar TLS nem a proteção por senha. O token do gateway permanece no servidor; a senha da prévia é uma proteção temporária, não um sistema de contas de alunos.

## Referências

- Handoff anterior: `HANDOFF-SUZANOBOT-REVISAO-2026-12-10.md`.
- Implementação: `site/suzanobot-revisao.php` e `site/00-PLANEJAMENTO/suzanobot-previa.js`.
- Documentação: `DOCUMENTACAO/SUZANOBOT-REVISAO-PUBLICADA.md`.
- Gateway registrado no handoff anterior: serviço isolado `suzanoblog/suzanobot-revisao` no EasyPanel. O `/healthz` respondia antes, o que não demonstra configuração correta do PHP nem teste completo de IA.
