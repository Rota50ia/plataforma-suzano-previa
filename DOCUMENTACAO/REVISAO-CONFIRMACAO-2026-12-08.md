# Confirmação de acesso — revisão para o teste controlado

Registro de 8 de dezembro de 2026. O ensaio continua separado da liberação de alunos. O rascunho n8n com Gmail permanece com destinatário não configurado.

## Evidências obtidas

- No PostgreSQL de teste, duas inserções concorrentes do mesmo identificador produziram uma reserva.
- No n8n fictício, pedidos válidos, inválidos, repetidos e simultâneos foram exercitados; a versão v2 retornou 200, 400 e 409 nos casos correspondentes. Uma falha simulada do banco retornou 503; a consulta original foi restaurada e um pedido novo foi aceito.
- No PostgreSQL dedicado `suzano_plataforma_teste`, separado do banco do n8n, passaram 11 testes Django, incluindo emissão e confirmação simultâneas em processos separados. A conexão foi feita pelo túnel SSH e pela ponte restrita ao loopback; os testes usaram dados fictícios e transporte simulado.
- Uma falha de envio provocada em outro fluxo, sem Gmail, retornou 503. A repetição do mesmo identificador recebeu 409. Isso não simula todas as consequências de um timeout do Gmail.
- Pedidos sem credencial e com credencial incorreta ao ensaio v2 receberam 403. No rascunho real v2, um pedido fictício com a chave local chegou à validação e foi recusado com 400 antes da reserva e do Gmail.
- Não se viram os marcadores fictícios na captura das linhas recentes do log n8n. Uma contagem dos logs Traefik da última hora encontrou dez linhas com o caminho do ensaio e nenhuma com os marcadores pesquisados nessas mesmas linhas. Isso não verifica todos os logs, históricos, formatos de múltiplas linhas ou outros sistemas.

## Pontos que impedem conectar a confirmação real

1. **Concorrência no aplicativo.** Foi acrescentada uma linha de controle, atualizada dentro da transação antes da emissão ou confirmação, e uma emissão em andamento impede outra. Testes concorrentes no SQLite local observaram apenas um transporte fictício e apenas uma confirmação do mesmo código; testes em processos separados também passaram no PostgreSQL de teste. Na disputa, o SQLite pode recusar uma operação por bloqueio; essa falha não deve disparar envio ou repetição automática. Ainda faltam validar a configuração do ambiente definitivo, falhas e recuperação operacional. A migration 0005 cria a linha de controle; enquanto não for aplicada ao banco local, o código de confirmação de teste não funciona. Não expor a interface real antes dessas validações.
2. **Limites no receptor.** A reserva única impede reutilização do mesmo identificador, mas não limita pedidos com identificadores novos. Definir e validar limites no receptor, com política operacional para falhas e retenção. Manter o teste restrito ao endereço autorizado por Edilson.
3. **Falha e resposta incertas.** O 503 simulado mostra apenas o caminho de erro do ensaio. Uma falha ou timeout após a reserva pode ocorrer antes, durante ou depois da entrega. Não reenviar automaticamente nem presumir que a mensagem não chegou; definir procedimento humano de reconciliação.
4. **Sigilo de ponta a ponta.** As opções `Do not save` foram conferidas nos fluxos testados. Ainda é preciso avaliar o editor durante testes, logs do n8n, proxy, infraestrutura, retenção, acesso a registros e quaisquer camadas adicionais. O teste de marcadores não prova ausência de registros em todas as camadas.
5. **Configuração e ambiente.** Manter TLS validado, credenciais fora do Git e da conversa, destinatário único no receptor e no aplicativo, e banco isolado. O Python 3.13 local apresentou ausência de certificados padrão no teste anterior; resolver antes de depender dele para HTTPS. O fluxo real v2 segue bloqueado e não deve ser publicado ou usado com códigos reais enquanto essas condições estiverem abertas.

O recebimento de um código confirma acesso à caixa, não identidade ou direito ao curso. A primeira turma continua sujeita à revisão humana e o acesso anterior no Nutror permanece preservado.

## Próximo ensaio: limite no receptor

O limite já existente na aplicação não protege o webhook se ele receber pedidos diretamente; a unicidade do identificador também não impede pedidos novos com identificadores diferentes. O próximo ensaio deve usar um fluxo e armazenamento de teste separados, sem Gmail, e aplicar o limite no próprio receptor.

Como ponto de partida **somente para o ensaio**, usar três reservas novas em uma janela de uma hora para o destinatário fictício único, acompanhando o limite já usado pela prova local. Uma reserva conta mesmo se o envio simulado falhar, pois uma falha real pode ser incerta. Repetir um identificador não cria reserva adicional nem aciona outro envio. Esse número não é uma política aprovada para alunos reais.

O ensaio deve testar três pedidos aceitos e um quarto recusado, duplicatas, chamadas simultâneas com identificadores diferentes, falha de banco, expiração da janela e ausência de reenvio automático. A verificação do limite e a reserva devem ser atômicas sob concorrência; não confiar em uma contagem seguida de inserção sem controle transacional. Uma recusa por limite deve ser distinguível de uma falha técnica, sem incluir código, endereço ou credencial na resposta. Falha no banco deve impedir o envio.

Foi criado o protótipo `integracoes/n8n/limite-receptor-ensaio.sql`, aplicado somente a esquemas temporários no banco Django dedicado. A suíte PostgreSQL de 16 testes passou duas vezes seguidas, incluindo três reservas aceitas e uma limitada, expiração da janela, ausência da linha de controle, rollback, seis pedidos simultâneos com identificadores diferentes e quatro duplicatas simultâneas. Depois foi incluída uma recusa para isolamento diferente de `READ COMMITTED`, e a suíte de 17 testes passou. Esses testes não executam o n8n ou o Gmail. A instalação separada posterior está descrita abaixo. Não usar esses arquivos como migração de produção.

Para o ensaio n8n, foi instalada no mesmo banco dedicado uma estrutura separada, `suzano_receptor_ensaio`, com role própria `suzano_receptor_n8n_teste`. Uma verificação autenticada confirmou que essa role pode executar a função e não tem acesso direto às tabelas. O fluxo `ensaio-limite-sem-email.json` foi importado e testado sequencialmente: aceitou três identificadores novos, respondeu 409 a uma repetição e retornou 429 ao quarto identificador novo. O fluxo não tem Gmail. Concorrência do fluxo completo e falhas adicionais ainda precisam ser testadas. A função e seus privilégios não foram aplicados ao banco do n8n ou a qualquer ambiente real.

O limite por reservas não substitui proteção contra volume de requisições inválidas, autenticação, restrição de destinatário, revisão de logs ou política de retenção. Não alterar a tabela ou as credenciais do fluxo existente até preparar e validar um desenho específico para ele.

## Proposta de procedimento para envio não confirmado

**Ensaio controlado de 11/12:** Edilson relatou que o cliente de tentativa única informou confirmação do código, sem liberação de aluno, e confirmou que recebeu o e-mail na própria caixa. O teste usou rascunho e esquema separados. Edilson informou que restaurou e salvou o destinatário bloqueado depois do ensaio. Não demonstra prontidão para alunos ou tratamento completo de falhas e privacidade. Preservar o bloqueio local de tentativa.

Foi preparado também `plataforma-app/ensaio_email_proprio.py` para um futuro teste único e controlado na caixa própria, ainda não executado. A reserva local precede o envio e permanece após erro ou encerramento do processo; testes simulados incluem interrupção, concorrência, banco privado e resposta incerta. A chave do desafio existe só durante o processo, e nenhuma retomada ou desbloqueio foi implementado. Essa barreira não impede pedidos feitos de outras máquinas e não verifica o encerramento do processamento remoto. O teste real ainda depende de preparar e revisar o receptor e as condições registradas no handoff.

**Protótipo local de 11/12:** foi acrescentada uma operação isolada para cancelar um desafio expirado em `enviando` ou `incerto`, apenas após indicação explícita de que o processamento remoto foi conferido como encerrado e com um responsável ativo da equipe. A operação registra responsável e estado anterior, não envia mensagem e mantém o limite de emissões. Se a auditoria falha, o cancelamento é revertido; uma resposta tardia simulada não reativa o código. A afirmação de encerramento é informada pelo operador e não é uma verificação técnica automática. O protótipo não possui interface nem vínculo a pedido, autenticação da operação, procedimento comprovado para identificar o encerramento remoto ou teste PostgreSQL; não está autorizado para operação real. A migration `0006` foi aplicada somente aos bancos temporários de teste.

Revisão de 9/12/2026, preparada durante os ensaios com dados fictícios. É uma proposta operacional; os mecanismos de resolução para operação real ainda não estão implementados e o fluxo real continua bloqueado.

Em 11/12, dois testes locais adicionais ligaram a lógica de emissão ao transporte simulado. Quando o receptor fictício recebe o pedido e a resposta expira, a emissão fica `incerto`, o código não confirma e uma nova emissão é bloqueada sem outra chamada. Uma interrupção simulada durante o transporte mantém o estado `enviando` e também bloqueia nova emissão. Os dois testes passaram com banco SQLite temporário, sem rede e sem e-mail. Não simulam reinício real, confirmam entrega ou implementam recuperação; ambas as situações continuam exigindo procedimento seguro de resolução.

Em seguida, dois testes adicionais usaram subprocessos e um arquivo SQLite temporário. No primeiro, o processo encerrou abruptamente durante o transporte fictício; no segundo, terminou depois de registrar o estado `incerto`. Em ambos, um processo novo observou o estado persistido, recusou o código fictício correto e bloqueou uma nova emissão antes de chamar o transporte. Os testes passaram sem rede ou e-mail; não verificam PostgreSQL, queda da máquina, resultado de entrega ou recuperação operacional.

Outro teste local simulou um receptor que continua processando depois que a aplicação recebe timeout. Mesmo após o trabalho fictício terminar, o estado permaneceu `incerto` e outra emissão foi bloqueada, sem nova chamada. A simulação usa threads no processo de teste e não substitui teste de rede, n8n ou Gmail real.

Verificações locais adicionais exercitaram resposta inválida, identificador diferente, recusa, resposta excessiva e HTTP 503. Em todos os casos, o estado ficou `incerto`, o código não confirmou, uma segunda emissão foi bloqueada e a mensagem observada não exibiu o código, o destinatário, a credencial ou o detalhe privado fictício. Os casos usam transporte simulado; não examinam logs de servidores ou o n8n importado.

1. **Interromper novas tentativas.** Se houver erro do transporte, falha do Gmail, resposta inesperada ou timeout, tratar o resultado como incerto. Não reenviar o mesmo código nem gerar outro automaticamente; não liberar acesso pelo resultado incerto.
2. **Separar os fatos.** Consultar apenas os estados e identificadores de teste necessários, sem registrar códigos, credenciais ou conteúdo de mensagens. Uma falha na reserva pode impedir o caminho para o Gmail; uma falha após a reserva não comprova se houve entrega. Uma resposta de sucesso do fluxo não confirma leitura ou entrega na caixa.
3. **Preservar o bloqueio.** A lógica local marca `incerto` nas falhas capturadas e bloqueia outra emissão enquanto houver `incerto` ou `enviando`. Uma interrupção do processo pode deixar `enviando`. O código atual não disponibiliza procedimento de resolução; não alterar registros manualmente para contornar o bloqueio.
4. **Verificação humana.** Para um futuro teste autorizado apenas no endereço próprio de Edilson, verificar com ele se houve recebimento, sem compartilhar o código no chat. O recebimento não prova por si só que o desafio permanece válido. Mesmo sem mensagem visível, não presumir que não houve entrega nem forçar novo envio.
5. **Projetar a recuperação antes de usar.** Definir quem pode decidir, quais evidências mínimas registrar, como invalidar com segurança o desafio e como autorizar uma nova tentativa controlada após a resolução; implementar e testar a operação com dados fictícios em ambientes isolados. Confirmar que qualquer desafio expirado ou não aceito permanece sem liberar acesso.

### O que a revisão do código encontrou

- A reserva ocorre antes do nó Gmail. O rascunho encaminha a saída de erro do Gmail para uma resposta HTTP 503 de envio não confirmado; isso não distingue falha anterior à entrega de resposta perdida após o envio.
- A chamada local de transporte usa timeout de 15 segundos. Se a resposta não for confirmada nesse prazo, o trabalho remoto pode não ter terminado. Não confundir timeout com certeza de que não houve envio.
- A lógica local guarda apenas um resumo do código e o prazo de 15 minutos. A confirmação exige estado `aceito`, código correto, prazo válido e tentativas abaixo do limite. A confirmação isolada não libera acesso.
- O código atual trata como `incerto` até algumas falhas de configuração que ocorrem antes da chamada de rede. Essa postura conservadora pode bloquear o ensaio sem que uma mensagem tenha sido enviada. Refinar a distinção somente com provas e testes, mantendo a regra conservadora quando a fase do erro for desconhecida.
- A topologia local e a captura do n8n mostram caminhos de falha, mas não demonstram os resultados de uma indisponibilidade real de Gmail ou de rede. Configurações `Do not save` não comprovam ausência de dados em logs do proxy ou em outras camadas.

### Cenários que faltam validar em ambiente fictício

- Interrupção antes da reserva, depois da reserva e depois da tentativa de envio.
- Timeout da aplicação enquanto o receptor continua executando; resposta de sucesso perdida ou tardia: há simulação local com bloqueio confirmado, mas falta validar o comportamento na rede e nos serviços reais.
- Reinício durante `enviando` e recuperação de estado `incerto` sem reenvio automático: o bloqueio após reinício foi verificado localmente com SQLite; ainda faltam PostgreSQL, falhas reais e resolução controlada.
- Ação humana autorizada de resolução e emissão posterior, incluindo concorrência, auditoria mínima e bloqueio de desafios anteriores.
- Privacidade nos componentes envolvidos e verificação das permissões do processo de recuperação.

## Revisão da criação e validação do código

No módulo local `alunos/confirmacao_real_teste.py`, o código de teste tem seis dígitos e validade de 15 minutos. O banco guarda um resumo com chave, e não o código em texto. A confirmação exige estado `aceito`, código correto, prazo válido e menos de cinco tentativas; após a confirmação, o mesmo desafio não pode ser usado novamente. O limite de três emissões por hora é global ao ensaio e provisório.

A revisão identificou limites que precisam ser resolvidos antes de conectar esse mecanismo à plataforma:

- O registro `ConfirmacaoRealTeste` é isolado e **não está vinculado a aluno, pedido, endereço ou sessão**. Não usá-lo como prova de identidade, matrícula ou autorização de acesso.
- A tela atual usa apenas `email_ficticio`; o código de envio controlado não está ligado a ela. A confirmação isolada não cria acesso de aluno.
- A validade começa quando o registro é criado, antes de o transporte terminar. Envio lento pode deixar menos tempo útil para o destinatário; o sistema deve recusar o código após o prazo, mesmo que o e-mail chegue depois.
- Reemissão controlada cancela desafios anteriores que estejam `aceito`; a resolução de `incerto` ou `enviando` ainda não existe. Não alterar dados diretamente para permitir uma nova emissão.
- Os limites atuais e a linha única de controle foram definidos para um ensaio isolado. Antes de uso por alunos, definir limites por contexto adequado, proteção das rotas, vínculo com pedido e conta, privacidade, operações de suporte e recuperação de falhas; validar em ambiente de teste.

Os testes locais existentes cobrem validade, uso único, limite de tentativas e emissão com transporte simulado. Não demonstram entrega de e-mail, identidade ou autorização de matrícula.

## Proposta de vínculo da confirmação ao pedido

**Protótipo local em 11/12:** `alunos/vinculo_confirmacao_teste.py` e migration `0007` vinculam um desafio de ensaio a um `PedidoFicticio` antes do transporte e verificam a conta ou equipe de teste, finalidade e resumo protegido do endereço fictício. As chamadas de teste não enviam mensagens. Os testes verificaram código de outro pedido, usuário não autorizado, expiração, uso único, falha de transporte e que reemissão de um pedido não cancela o código de outro. Confirmar não altera a conferência ou o acesso; a revisão humana continua separada. A migration foi aplicada só em bancos temporários de teste.

O protótipo não está ligado a uma interface, sessão autenticada ou transporte n8n da plataforma, e não serve para dados reais. O endereço ainda deriva de nomes fixos de demonstração. Se o endereço diferente for observado durante uma tentativa, o desafio é cancelado; não há mecanismo que registre toda mudança de endereço, de modo que uma mudança e reversão entre tentativas não está coberta. Antes de uso real, implementar alteração controlada e invalidação atômica, retenção e proteção do endereço, autenticação e autorização do ator pela sessão e testes em PostgreSQL. Os limites globais e o bloqueio global por envio incerto também são provisórios e não são isolamento operacional por aluno. Não usar `PedidoFicticio` como modelo de produção.

Objetivo: permitir que a confirmação de uma caixa seja atribuída ao pedido correto, mantendo separadas a validação do e-mail e a decisão humana de liberar o curso. As regras abaixo continuam sendo uma proposta para a operação real.

1. Criar um desafio associado a um pedido específico e à finalidade de confirmar um endereço específico. Registrar qual endereço foi escolhido para a conferência por meio protegido e uma versão ou referência estável desse endereço; se o endereço do pedido for alterado, invalidar desafios ainda pendentes para o endereço anterior.
2. Criar e consultar o desafio apenas a partir de um pedido autorizado para o usuário ou para a equipe, conforme a etapa da jornada. A confirmação deve conferir o vínculo com o pedido e a finalidade em servidor, além do identificador, código, prazo e estado. Não aceitar um identificador válido para outro pedido ou outra sessão por simples troca de parâmetro.
3. Aplicar a transição de estado de uso único dentro de uma transação, de modo que uma concorrência não confirme o mesmo desafio duas vezes. Estabelecer limites por desafio e por contexto relevante, com limites adicionais no receptor; os valores definitivos dependem da política para alunos.
4. Registrar a confirmação da caixa separadamente das conferências de identidade, vínculo e direito ao curso. Se comprador e aluno forem pessoas diferentes, a confirmação do e-mail não prova que o comprador autorizou o aluno. No primeiro grupo, todos os pedidos continuam sujeitos à revisão humana.
5. Em caso de falha ou resposta incerta, manter o pedido sem conclusão automática, bloquear reemissão enquanto o estado não for resolvido e aplicar o procedimento de análise de envio não confirmado. O acesso anterior no Nutror permanece preservado.

### Verificações necessárias para a implementação

- Código válido do pedido A não confirma o pedido B; outro usuário ou sessão sem autorização não consegue iniciar, consultar ou confirmar o desafio.
- Alteração do endereço invalida o desafio anterior; reemissão e confirmação simultâneas não deixam dois códigos utilizáveis.
- Código expirado, já utilizado, cancelado ou acima do limite de tentativas é recusado sem liberar acesso.
- A mensagem de erro não revela código, credencial, endereço completo desnecessário ou existência de conta a quem não deve saber.
- Confirmação de e-mail não altera diretamente direito ao curso nem cria acesso; a liberação exige as conferências humanas e segue as demais regras acordadas.
- Testar o vínculo e as disputas no PostgreSQL de teste isolado, além dos testes locais, sem modificar a base real ou enviar e-mail.

Antes da implementação, confirmar o desenho exato de autenticação e autorização por etapa, a proteção e retenção dos dados de endereço, o tratamento de comprador diferente do aluno e o procedimento autorizado de resolução de envio incerto. Não adaptar `PedidoFicticio` para produção apenas por existir uma simulação.
