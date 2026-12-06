# Retomada — acesso e progresso

**Registro:** 6 de dezembro de 2026. Edilson escolheu priorizar acesso e progresso da plataforma Suzano Express 2.0.

## Projeto correto e estado

- O repositório indicado por Edilson é `Rota50ia/plataforma-suzano-previa`. A cópia local está em `~/Desktop/PLATAFORMA SUZANO 2.0 2027/plataforma-suzano-previa/` e aponta para esse endereço.
- Ao iniciar esta etapa, a cópia estava na branch `main`, commit local `f0221c1`. A prova local e este handoff foram criados nessa cópia; consulte o estado do Git e compare com o remoto para confirmar a situação atual.
- A prova local anterior, mencionada nos registros como parte de `Rota50ia/suzano-bot-2.0`, não foi encontrada nas buscas locais realizadas. A solução abaixo foi criada de forma separada e não substitui a comparação com a prova anterior, caso seja recuperada. Edilson confirmou que o projeto de trabalho é o repositório da prévia; não é necessário clonar outro repositório para continuar nele.

## O que foi desenvolvido

Em [prova-acesso-progresso](prova-acesso-progresso/README.md), uma aplicação Python local usa contas fictícias, SQLite e o catálogo de 55 itens da prévia. Ela demonstra bloqueio por situação e período, separação do progresso por conta, retomada da última aula aberta e registro voluntário de prática: 20 XP por primeira prática em cada aula elegível, sem novo XP por repetição. Itens sem vídeo aparecem em preparação.

Na continuação desta sessão, foi incluída uma tela para simular a conferência de identidade, vínculo e direito e a primeira liberação por dois anos para uma conta fictícia pendente. Ela registra o período e impede uma segunda liberação ou renovação automática. As confirmações são apenas caixas de teste, sem validação de pessoas ou compras. A regra provisória de fim para uma liberação em 29 de fevereiro e os detalhes da operação real ainda precisam ser definidos. Consulte o estado do Git para confirmar se esta continuação foi enviada ao remoto.

Edilson informou que a **Eduzz** é onde confere o direito ao curso. A prova mostra essa fonte e permite salvar e retomar uma conferência parcial sem liberar o acesso. Ela não se conecta à Eduzz, e os itens assinalados são fictícios; identidade e vínculo continuam exigindo conferências próprias. Uma segunda conta pendente fictícia foi adicionada para experimentar a continuação sem alterar a liberação anterior.

A conferência fictícia distingue comprador e aluno iguais ou diferentes e exige que a relação seja informada e o vínculo marcado como conferido antes da liberação. A conta fictícia Gabi foi criada para testar essa situação. Nenhuma caixa da prova comprova o vínculo real.

Edilson aprovou a proposta de confirmação pelo e-mail da compra, com apoio humano pelo WhatsApp quando necessário, e revisão humana para todos os pedidos do primeiro grupo. A prova exige registrar a confirmação simulada do e-mail ou uma exceção para análise pelo WhatsApp e também a revisão humana simulada. Não há envio de código ou e-mail, mensagens de WhatsApp, autenticação real ou comprovação efetiva do atendimento. Os detalhes operacionais e de segurança seguem por implementar.

Edilson indicou o produto Eduzz **50299 — SUZANO EXPRESS - CURSO DE PANDEIRO - INICIANTE** e confirmou que é o único produto a considerar. Ele foi incluído na configuração local `prova-acesso-progresso/produtos-eduzz.json` e aparece na revisão fictícia; ainda não foi consultado nem verificado pela API.

Foi preparado `consulta_eduzz_ficticia.py`, ensaio sem rede e com endereços fictícios para paginação e leitura mínima de respostas de vendas; todos os resultados seguem para revisão humana. A [API de vendas Eduzz](https://developers.eduzz.com/reference/api/get-myeduzz-v1-sales) documenta o escopo `myeduzz_sales_read`. Ainda não há consulta real de vendas nem decisão automática implementadas. A URL de retorno e o fluxo OAuth ainda precisam ser definidos e implementados para produção.

Posteriormente, Edilson criou o aplicativo **Suzano Express — Conferência de acesso** na Developer Hub. A imagem apresentada mostra status Desenvolvimento, moderação Aprovado, website `https://suzano2.suzanoexpress.com.br` e escopo `myeduzz_sales_read`, sem escopos pendentes. Foi preparado um teste local independente de conectividade de conta, `verificar_eduzz.py`, que recebe um token pessoal de teste por entrada oculta e não o salva. O token pessoal é indicado pela Eduzz apenas para testes; não enviar credenciais na conversa ou no Git.

Edilson executou depois a verificação no Terminal do Mac e informou a mensagem **“Conexão de teste aceita pela Eduzz. Nenhuma venda foi consultada.”** Isso confirma que a API aceitou a credencial no endpoint de conta; o teste não exibiu nem confirmou qual conta, não consultou vendas e não valida o escopo de vendas. O token não foi compartilhado na conversa. A próxima etapa é preparar uma consulta de leitura limitada ao produto 50299, com revisão humana, proteção dos dados e verificação de conta e acesso, sem conceder acesso automaticamente.

Foi preparado `verificar_vendas_eduzz.py` para testar a consulta de leitura do produto 50299 em intervalo aproximado de 30 dias, exibindo somente o total recebido; dados de comprador podem passar pela memória, mas não são exibidos ou salvos. Na execução no Mac, a Eduzz respondeu HTTP 400 mencionando datas e paginação; a causa ainda não foi identificada. O script foi ajustado para tentar formatos alternativos no mesmo intervalo e apresentar apenas categorias conhecidas de parâmetros eventualmente citadas no erro. O resultado não determina elegibilidade, não confirma histórico completo e não libera acesso.

Após o ajuste, Edilson executou o teste e informou que a consulta foi aceita para o produto 50299, com **4 registros** no intervalo aproximado de 30 dias. O script não exibiu nem salvou dados de compradores e não liberou acesso. O total pode incluir diferentes situações de venda, não comprova elegibilidade e não cobre o histórico completo. O teste não identificou qual alternativa de formato foi aceita; não presumir a causa exata do HTTP 400 anterior.

Foi preparado `testar_compra_eduzz.py` para uma consulta pontual, em leitura, por e-mail de comprador e mês informados localmente, exibindo apenas contagens por situação e sem salvar os dados no projeto ou liberar acesso. A API da Eduzz recebe o e-mail e o período é tratado em UTC; resultados vazios exigem cuidado. Edilson executou a consulta individual e informou o resultado **paga: 1**, sem enviar o e-mail ou detalhes da compra na conversa. Isso valida o ensaio relatado, mas não comprova a identidade da pessoa aluna, seu vínculo com o comprador ou o direito de acesso.

Para o campo **Website** do aplicativo na Developer Hub, Edilson indicou `https://suzano2.suzanoexpress.com.br`. Esse endereço é registrado como website indicado, e não como URL de retorno OAuth; o cadastro na Eduzz e o endereço definitivo da plataforma ainda não foram confirmados. Os registros anteriores identificam esse domínio como prévia.

O servidor local oferece um link para abrir a interface visual existente com a conta fictícia escolhida. Nessa experiência, a página inicial mostra a última aula aberta e os pontos salvos, e o botão **Pratiquei** registra a prática. A integração é carregada apenas pelo servidor da prova; a prévia estática em `site/`, inclusive sua possível cópia no cPanel, continua independente e não salva progresso.

## Validação realizada

- Passaram 29 testes automatizados, cobrindo também a confirmação de e-mail e revisão humana simuladas, a relação fictícia entre comprador e aluno, a consulta individual simulada, as verificações de conta e de vendas com respostas simuladas e diagnóstico sem expor o conteúdo de erros, a consulta fictícia e sua paginação, o produto informado, a conferência parcial, as três confirmações simuladas, a liberação por dois anos, o bloqueio de repetição e uma data bissexta, além de catálogo, acesso, persistência, isolamento, prática e integração local. A sintaxe do JavaScript também foi verificada.
- No navegador do Mac, Edilson confirmou acesso bloqueado para Caio vencido e Dani aguardando conferência, e informou que a separação de Bia estava correta.
- Edilson abriu a interface integrada, viu a conta Ana e confirmou que os pontos foram somados após nova prática. No momento deste registro, o banco fictício local mostrava Ana com duas aulas abertas, duas práticas e 40 XP; última aula aberta: Exercício 5. Esses dados locais podem mudar ou ser apagados, e o banco está ignorado pelo Git.
- Depois da inclusão da tela de conferência, Edilson informou que o teste da liberação fictícia funcionou no navegador. Isso confirma o ensaio relatado, não a conferência de identidade ou a liberação de alunos reais.
- Após a inclusão da conferência parcial e da indicação da Eduzz como fonte de direito, Edilson confirmou que a conta fictícia permaneceu bloqueada no teste com a conferência incompleta. Não relatou separadamente a persistência da marcação após recarregar.
- Edilson enviou uma imagem do histórico com a liberação fictícia de Eli, de 06/12/2026 até antes de 06/12/2028, junto da liberação anterior de Dani. O registro confirma a exibição da liberação na simulação.
- A reprodução dos vídeos, a segurança, a operação real e a identidade ou elegibilidade dos alunos não foram validadas por esses testes.

## Como iniciar

No Terminal do Mac:

```sh
cd "$HOME/Desktop/PLATAFORMA SUZANO 2.0 2027/plataforma-suzano-previa/prova-acesso-progresso"
python3 app.py
```

Abrir `http://127.0.0.1:8765`, escolher uma conta fictícia ativa e seguir o link para a prévia visual. Para encerrar, usar Control+C no Terminal. Detalhes e limitações estão no [README da prova](prova-acesso-progresso/README.md).

## Próxima etapa e cuidados

Continuar o desenvolvimento de acesso de alunos, validando a simulação e desenhando a conferência real de identidade, vínculo e direito ao curso. A regra registrada é conceder dois anos gratuitos aos alunos elegíveis a partir de sua liberação individual, com preservação do acesso original ao Nutror. É necessário definir e implementar autenticação real, concessão e vencimento, operação de suporte e segurança antes de uso por alunos reais. A liberação por dois anos existe somente na simulação; as datas iniciais dos exemplos Ana, Bia e Caio permanecem ilustrativas. Não colocar dados reais na prova, não expô-la à rede e não publicá-la no cPanel.

Os handoffs anteriores preservam as demais regras e decisões: [28/11](HANDOFF-PROXIMA-SESSAO-2026-11-28.md) e [retomada após recuperação](../HANDOFF-RETOMADA-APOS-RECUPERACAO.md). Metas e lembretes seguem opcionais, e o Nutror permanece como alternativa.

## GitHub e ambiente

Edilson autenticou o Git no Terminal do Mac e uma consulta de leitura ao repositório separado do SuzanoBot retornou um HEAD. Nenhum token foi compartilhado na conversa. Os comandos executados pelo agente continuaram sem resolver `github.com`, mesmo após a autenticação: isso aponta para uma restrição de rede do ambiente do agente, separada da autenticação. Não presumir que o acesso remoto do agente esteja resolvido; não solicitar que o token seja enviado em mensagens. A abertura de portas locais também foi bloqueada para o agente, mas o servidor funcionou quando Edilson o iniciou no Terminal do Mac.
