# Handoff geral — Suzano Express 2.0

**Registro:** 6 de dezembro de 2026, noite, horário de São Paulo.
**Objetivo:** retomar o desenvolvimento com Edilson sem perder decisões, trabalho local, testes e pendências.

## Comece por aqui

Edilson priorizou a jornada de **acesso e progresso**. Nesta sessão foram testadas isoladamente a leitura de vendas na Eduzz, o envio de um e-mail pelo n8n/Gmail e uma jornada local de confirmação e liberação com pessoas fictícias. **Essas três peças ainda não estão integradas em uma plataforma real.**

Na próxima sessão:

1. Conferir com `git status` a cópia correta e preservar as alterações locais. No registro inicial, o último commit confirmado no GitHub era `d894555`; Edilson solicitou depois o envio das alterações posteriores. Verificar o estado atual do envio.
2. Retomar pela integração da jornada de acesso: definir onde o aplicativo funcional será hospedado e preparar uma comunicação autenticada e controlada entre o aplicativo e o n8n. Continuar com dados e destinatários de teste até que autenticação, segurança e operação reais estejam prontas.
3. Manter separados os fatos já testados, as simulações e as decisões ainda abertas. Não tratar a prévia visual nem o servidor local como plataforma pronta para alunos.
4. Avançar com autonomia nas tarefas autorizadas. Explicar a Edilson cada passo que precise ser feito por ele; ele prefere instruções práticas, uma etapa de cada vez.

Este documento é um mapa de retomada. As regras detalhadas, o código e os registros anteriores continuam nas pastas indicadas abaixo.

## Pastas e repositório correto

Pasta geral: `~/Desktop/PLATAFORMA SUZANO 2.0 2027/`.

| Material | Local | Situação |
| --- | --- | --- |
| Repositório da plataforma | [plataforma-suzano-previa](./) | Projeto indicado expressamente por Edilson; remoto `https://github.com/Rota50ia/plataforma-suzano-previa.git`. |
| Prévia visual | [site](site/) | Demonstração estática; não oferece acesso real ou progresso persistente no site publicado. |
| Prova local | [prova-acesso-progresso](prova-acesso-progresso/README.md) | Simulação em Python/SQLite com dados fictícios, testes e integração local à prévia. |
| Fluxo de teste Gmail/n8n | [integracoes/n8n](integracoes/n8n/README.md) | Envio manual de teste para a própria caixa; não conectado à plataforma. |
| Preparação de e-mail | [CONFIRMACAO-EMAIL.md](DOCUMENTACAO/CONFIRMACAO-EMAIL.md) | Estado da conexão, decisões e requisitos para confirmação real. |
| Handoff técnico da sessão | [HANDOFF-PROXIMA-SESSAO-2026-12-06.md](HANDOFF-PROXIMA-SESSAO-2026-12-06.md) | Registro mais detalhado dos testes e decisões da sessão. |
| Recuperação anterior | HANDOFF-RETOMADA-APOS-RECUPERACAO.md (material local: `HANDOFF-RETOMADA-APOS-RECUPERACAO.md`) e [handoff de 28/11](HANDOFF-PROXIMA-SESSAO-2026-11-28.md) | Histórico após recuperação do computador e contexto anterior. |
| Estratégia e produto | SUZANO EXPRESS 2.0-2027 (material local: `SUZANO EXPRESS 2.0-2027/README.md`) | Planejamento e decisões anteriores; decisões mais recentes de Edilson prevalecem. |
| Empresa AI-first | EMPRESA-IA-FIRST-SUZANO (material local: `EMPRESA-IA-FIRST-SUZANO/README.md`) | Planejamento separado da operação; não significa que agentes estejam implementados. |
| CRM | crm-suzano-express-github (material local: `crm-suzano-express-github/README.md`) | Material privado com dados potencialmente reais. Não expor, copiar ou abrir registros individuais sem necessidade e autorização. |
| Apostila | `Materiais-do-curso/APOSTILA INICIANTE.pdf` | Arquivo recuperado; versão, correspondência e direitos ainda precisam ser conferidos antes de distribuição. |

A pasta geral não é um repositório Git. As provas mais antigas de `suzano-bot-2.0` eram separadas e não foram localizadas no Mac durante esta retomada. A prova nova foi feita no repositório da plataforma; não assumir que ela contenha ou substitua o trabalho antigo.

## GitHub: o que está salvo e o que falta salvar

- Edilson executou `git push` no Terminal e o GitHub confirmou `342c7da..d894555 main -> main` para **`d894555` — Prepara conferência de acesso com Eduzz**.
- Após esse envio, foram criados ou modificados localmente a confirmação de e-mail fictícia, sua caixa em memória, a integração à interface local, testes, opção de porta, documento de preparação de e-mail, fluxo de teste n8n e atualizações do handoff. Edilson solicitou um novo envio dessas alterações; conferir o resultado e o estado atual do remoto.
- Este arquivo é a cópia versionada do handoff geral; a versão original também está na pasta pai, que não é Git. Consultar `git status --short --branch` e revisar o conteúdo antes de commit ou envio.
- O banco `prova-acesso-progresso/dados-ficticios.sqlite3`, caches e arquivos de credenciais definidos no `.gitignore` não devem ser incluídos no Git. Não colocar segredos em documentação, código ou comandos compartilhados.
- O agente teve falhas de resolução DNS para `github.com` e não conseguiu abrir portas locais no seu ambiente, embora o Terminal de Edilson tenha conseguido acessar o GitHub e iniciar o servidor. Isso é uma limitação observada do ambiente do agente, não prova de falha no Mac.
- Quando Edilson pedir novo envio, preparar e conferir os arquivos e testes primeiro. Se o agente ainda não tiver rede, ele pode executar no Terminal: `git -c credential.helper=osxkeychain push origin main` a partir do repositório, como já fez. Não pedir que ele envie token pela conversa.
- Atualizar o GitHub não publica o site no cPanel. O estado da prévia publicada não foi comparado com o repositório nesta sessão.

## Jornada de acesso: decisões confirmadas

1. O produto informado por Edilson como único para essa verificação é **50299 — SUZANO EXPRESS - CURSO DE PANDEIRO - INICIANTE**, na Eduzz.
2. O direito precisa ser conferido com identidade, vínculo e situação do curso. Comprador e aluno podem ser pessoas diferentes: o pagamento isolado não prova o vínculo.
3. A regra registrada inclui alunos elegíveis com matrícula ativa ou compra do Iniciante, inclusive matrícula expirada, sujeito à conferência de identidade, vínculo e direito. **Matrícula expirada não significa automaticamente que uma venda Eduzz com status `expired` deva ser considerada elegível.** Status, reembolso, chargeback e exceções precisam de política e revisão.
4. Os elegíveis receberão **dois anos gratuitos a partir da liberação individual**. Condições após o vencimento seguem em aberto. Não renovar automaticamente nem alterar liberação anterior sem uma regra aprovada.
5. Confirmar acesso ao e-mail usado na compra e usar **apoio humano pelo WhatsApp quando necessário**. Edilson aceitou a proposta de revisão humana de **todos os pedidos do primeiro grupo**, mesmo quando compra e e-mail coincidirem.
6. A confirmação do e-mail mostra controle da caixa, não comprova identidade civil nem que o comprador autorizou outro aluno. Em situações de terceiros ou incerteza, manter pendente até conferência humana.
7. Preservar o acesso original no **Nutror** durante a transição e oferecer esse caminho como alternativa. A liberação individual na nova plataforma não deve modificar automaticamente o acesso antigo.
8. O tratamento de **29 de fevereiro** na prova é provisório: 28 de fevereiro, dois anos depois, como fim exclusivo. A regra final, fuso, horário e comunicação ao aluno ainda precisam ser definidos antes de operação real.

## Progresso e experiência do aluno

- A navegação do Iniciante contém **55 itens: 54 vídeos e uma apostila prevista**. A apostila está em preparação; não disponibilizá-la até conferir versão, correspondência e direitos.
- A prova local registra abertura da aula, retomada e prática por conta fictícia. **“Pratiquei” é voluntário**, sem tempo mínimo de vídeo. A primeira prática por aula elegível vale **20 XP**; repetição não soma de novo. Histórico apenas declarado não gera XP.
- Meta semanal e lembretes são opcionais. A prévia visual oferece “Sem meta por enquanto”.
- A interface da prova usa o catálogo da prévia; dados salvos localmente são fictícios. O progresso no `site/` publicado continua estático. A caixa fictícia de códigos existe apenas em memória e se perde quando o servidor reinicia.
- Edilson testou separação de contas, bloqueios de contas vencida e pendente, prática e pontos, confirmação fictícia e liberações. Gabi e Iara foram liberadas na simulação, com prazo exibido de 06/12/2026 até antes de 06/12/2028.
- A jornada real ainda precisa de autenticação, persistência confiável, isolamento entre alunos, recuperação de conta, prevenção de duplicações, estados de erro, privacidade e operação. Não usar a seleção de contas da prova como login.

## Eduzz: o que foi testado e o que falta

- Edilson criou na Developer Hub o aplicativo **Suzano Express — Conferência de acesso**, em **Desenvolvimento**, com moderação **Aprovado**, website `https://suzano2.suzanoexpress.com.br` e escopo `myeduzz_sales_read` visível. A confirmação de que é a conta correta para a futura operação ainda merece validação segura.
- O token pessoal de teste foi inserido por Edilson de forma oculta no Terminal. A API aceitou uma consulta de conta; nenhum token foi compartilhado na conversa nem salvo no projeto. A documentação da Eduzz indica token pessoal para testes, não produção.
- Uma consulta de vendas ao produto **50299** foi aceita e retornou **4 registros** em intervalo aproximado de 30 dias. O total pode incluir diferentes status e não representa necessariamente quatro alunos elegíveis.
- Uma consulta individual informada localmente por e-mail e mês retornou **`paga: 1`**. O programa exibiu somente contagens; o endereço e os detalhes de compra não foram enviados à conversa nem salvos pelo script. A Eduzz recebe o e-mail na consulta.
- Um primeiro pedido retornou HTTP 400. Foram adicionadas alternativas de formato de data/paginação e uma delas funcionou, mas não foi identificada a causa exata nem qual formato foi aceito. Não presumir que toda paginação ou todo histórico estejam validados.
- Arquivos: `prova-acesso-progresso/verificar_eduzz.py`, `verificar_vendas_eduzz.py`, `testar_compra_eduzz.py`, `consulta_eduzz_ficticia.py` e `produtos-eduzz.json`. A consulta real é um teste manual em Terminal, **não** uma integração da plataforma ou autorização de liberação.
- Falta desenhar e implementar autenticação/renovação para a operação, tratamento de datas e fuso, consulta histórica e paginação completa, falhas e limites, status controversos, reconciliação e segurança. Um resultado vazio é inconclusivo, principalmente se o e-mail ou período estiver errado. Nunca liberar automaticamente só pelo resultado da consulta.
- Fonte técnica: [listagem de vendas da Eduzz](https://developers.eduzz.com/reference/api/get-myeduzz-v1-sales). O endereço da prévia informado como Website **não é** a URL de retorno OAuth da Eduzz; o fluxo de produção ainda precisa ser projetado.

## Gmail e n8n: o que foi testado e o que falta

- Conta indicada para envio: `suzanoexpresspandeiro@gmail.com`. Edilson informou projeto Google Cloud **suzano-express-2** e mostrou a Gmail API ativada. Não presumir que o nome seja necessariamente o ID do projeto.
- n8n atual informado: `https://edilson-dark-n8n.7lvlou.easypanel.host/`. A URL de retorno mostrada na credencial é `https://edilson-dark-n8n.7lvlou.easypanel.host/rest/oauth2-credential/callback`.
- Havia uma credencial Gmail OAuth2 chamada **rota50ia**. Ao tentar autorização, o Google mostrou permissões amplas, incluindo leitura e exclusão permanente; Edilson foi orientado a não concluir essa autorização. Não se sabe se havia autorização anterior nem se essa credencial é usada em outros fluxos. Não editá-la ou apagá-la por suposição.
- Como a instalação não apresentou a opção de escopos personalizados na credencial Gmail, Edilson configurou uma credencial **OAuth2 API genérica** separada e um novo cliente OAuth Web no Google Cloud, usando escopo **`https://www.googleapis.com/auth/gmail.send`**. A tela de autorização mostrada pedia apenas envio e informava que o aplicativo não foi verificado pelo Google. Edilson relatou que a autorização deu certo.
- Foi preparado o fluxo [teste-gmail-manual.json](integracoes/n8n/teste-gmail-manual.json), sem credenciais no arquivo, com gatilho manual e destinatário fixo igual ao remetente. Edilson informou que a mensagem de teste chegou à própria caixa. Isso valida **o envio isolado**, não a confirmação real de e-mail, a integração com a plataforma ou a entrega para alunos.
- O cliente OAuth antigo **suzano express 2** no Google Cloud apontava para `n8n.edilsonmorais.com.br`, endereço que Edilson esclareceu ser do n8n antigo. O Google mostrou aviso de possível exclusão por inatividade em cerca de 30 dias. Investigar se alguma integração remanescente usa esse cliente antes de modificar ou excluir; não confundir com o novo cliente. [Política do Google](https://support.google.com/cloud/answer/15549257).
- Falta criar e testar um canal **autenticado** entre o aplicativo funcional e o n8n, com controle de quem pode pedir envios, limites, idempotência, proteção contra reprodução, tratamento de falhas e sem vazar códigos por logs. O n8n não deve se tornar endpoint público que qualquer pessoa possa usar para disparar mensagens.
- O código de confirmação real precisa ser de uso único, com validade, limite de tentativas e armazenamento protegido; a aprovação humana deve continuar separada. O fluxo local não é seguro para produção e a caixa fictícia mostra códigos no navegador por ser uma simulação.
- Confirmar situação da tela OAuth, modo de teste e renovação dos tokens. O n8n documenta que tokens em aplicativos externos em teste podem expirar em sete dias; não prometer funcionamento permanente. Avaliar necessidade de verificação Google e serviço de e-mail adequado ao volume antes da abertura real.
- Não solicitar senha, Client Secret, access token, refresh token ou códigos temporários em conversa; não registrar segredos no Git. Não enviar mensagens a alunos ou terceiros sem instrução apropriada. Um teste para a própria caixa deve ser claro e controlado.

## Testes e execução local

Em 06/12, ao criar este registro, **37 testes automatizados passaram** com `python3 -m unittest -q` dentro de `prova-acesso-progresso/`. Eles cobrem regras fictícias, isolamento, verificação de código e falha de entrega, revisão humana, consultas simuladas e tratamento de respostas. A integração real entre os serviços, autenticação de produção, reprodução de vídeos e segurança operacional não foram demonstradas por esses testes.

Para a prova local no Mac:

```sh
cd "$HOME/Desktop/PLATAFORMA SUZANO 2.0 2027/plataforma-suzano-previa/prova-acesso-progresso"
python3 app.py --porta 8767
```

Abrir `http://127.0.0.1:8767`. Se a porta estiver ocupada, encerrar a instância anterior com Control+C na janela correspondente ou escolher outra porta livre. As instâncias compartilham o banco fictício local; a caixa fictícia de mensagens é separada por processo. Não usar dados reais nessa prova. A conta Iara já foi liberada na demonstração; não apagar o banco sem necessidade, pois isso apaga o progresso fictício.

## Conteúdo, direitos e outras frentes ainda abertas

- Conferir qualidade de som e imagem das aulas, relação musical entre exemplos/explicações/câmeras lentas e dúvidas identificadas. A triagem automática não é revisão integral nem legenda aprovada. As transcrições e áudios brutos antigos não foram localizados; o resumo e a planilha estão em [DOCUMENTACAO/REVISAO-AUTOMATICA-2026-11-28](DOCUMENTACAO/REVISAO-AUTOMATICA-2026-11-28/).
- As 54 referências de vídeo foram conferidas anteriormente e iniciaram em teste silenciado em 28/11, mas permissões do Vimeo, reprodução no ambiente definitivo e direitos continuam a confirmar. O teste anterior não comprovou a qualidade do conteúdo.
- A apostila recuperada precisa ter versão, correspondência e direitos confirmados. **Teoria GIG, apostila e Iniciante são conteúdos independentes**; os exemplos do Teoria GIG vão de 1 a 11, sem divisão 9A/9B.
- Vídeos de apoio com Felipe Almeida ainda serão produzidos. Tratamento final de bônus continua em aberto.
- Para abertura gradual ainda faltam, entre outras frentes: acesso real, aulas e direitos, progresso, gamificação, SuzanoBot, bônus, suporte, segurança, operação e alternativa no Nutror. Definir grupo inicial e responsáveis antes de qualquer abertura a alunos.
- O SuzanoBot na prévia continua sendo demonstração. A identidade visual aprovada usa a carinha laranja e `#FF9628` no nome nas páginas; não presumir que o bot real ou as automações de WhatsApp estejam ativos.
- O registro anterior sugere encaminhar ao suporte, após o vencimento dos dois anos, pedido para avaliar eventual nova liberação. A automação real de WhatsApp, critérios e operação ainda precisam ser implementados e confirmados; não renovar automaticamente.
- A operação AI-first e o CRM são frentes complementares, não prova de integração com a plataforma. Preservar privacidade dos dados comerciais e não anunciar agentes ou conexões como existentes sem teste.

## Limites para a próxima sessão

- Não enviar mensagens externas, conceder acessos reais, publicar, modificar DNS, permissões ou automações existentes sem instrução apropriada e validação do estado. Preparar primeiro um resultado concreto e revisável quando necessário.
- Não usar o token de testes da Eduzz como solução de produção; não expor senha do Google, Client Secret, token de GitHub ou dados de alunos. Pedir apenas que Edilson insira credenciais diretamente nos campos seguros das ferramentas quando necessário.
- Antes de reaproveitar qualquer credencial ou fluxo n8n, identificar sua finalidade e permissões. O cliente antigo de OAuth e a credencial `rota50ia` não devem ser modificados por suposição.
- O envio ao GitHub até o commit `d894555` foi confirmado; Edilson solicitou depois o envio das atualizações mais recentes. O site publicado e o Git são operações distintas.
