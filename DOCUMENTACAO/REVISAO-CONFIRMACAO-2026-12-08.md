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
