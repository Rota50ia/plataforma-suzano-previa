# Prova local — acesso e progresso

Esta prova independente usa o catálogo da prévia e **apenas contas fictícias**. Não substitui a prova anterior do repositório `suzano-bot-2.0`, que ainda precisa ser recuperada e comparada. Não usa dados reais e não está pronta para alunos nem para publicação.

## Como experimentar

Com Python 3 instalado, no Terminal, a partir desta pasta:

```sh
python3 app.py
```

Abra http://127.0.0.1:8765 no mesmo computador e escolha uma conta fictícia. Ana e Bia têm acesso, Caio está vencido e Dani aguarda conferência. Abra aulas, registre práticas e volte para a última aula aberta. O progresso persiste no arquivo local `dados-ficticios.sqlite3`, individualizado por conta; ele não entra no Git. Para encerrar, volte ao Terminal e pressione Ctrl+C. Para recomeçar a demonstração, encerre o servidor e exclua esse arquivo.

Se a porta 8765 já estiver ocupada, execute `python3 app.py --porta 8766` e acesse http://127.0.0.1:8766. As duas instâncias usam o mesmo banco fictício.

Com uma conta ativa selecionada, use **Abrir a prévia visual com esta conta fictícia** para experimentar a interface existente com o progresso local: a página inicial mostra a última aula aberta e os pontos, e o botão **Pratiquei** na aula salva a prática. O aviso no alto da página permite trocar de conta. Os itens de coleção e conquistas ainda são demonstrações e não correspondem ao progresso salvo.

Na página das contas fictícias, **Abrir conferência de acesso fictício** apresenta as contas pendentes. É possível salvar uma conferência parcial e retomá-la depois: a conta continua bloqueada até os três itens serem confirmados (identidade, vínculo com o aluno e direito ao Iniciante). Edilson indicou a Eduzz como fonte para conferir o direito, mas esta aplicação não se conecta a ela e não consulta compras. A aprovação simulada cria um período de dois anos a partir do dia da simulação e registra a operação local. Volte à lista e entre com a conta liberada. A operação é de primeira liberação: ela não renova contas vencidas nem sobrescreve liberações existentes. Para um novo ensaio, encerre o servidor e exclua o banco fictício; isso também apaga todo o progresso de demonstração.

A conferência registra se o comprador é o próprio aluno ou outra pessoa. A liberação fictícia exige que essa relação seja informada e que o vínculo tenha sido marcado como conferido; a escolha e a caixa não provam o vínculo real. A conta fictícia Gabi permite testar o caso de comprador diferente. A forma de comprovar a identidade e o vínculo em uma operação real depende de definição.

Edilson aprovou a proposta de confirmar o e-mail da compra e recorrer a atendimento humano pelo WhatsApp quando necessário, com revisão humana para todos os pedidos do primeiro grupo. A prova exige indicar uma confirmação de e-mail simulada ou uma exceção para atendimento pelo WhatsApp e marcar a revisão humana simulada antes da liberação. A prova não envia códigos ou e-mails, não conversa no WhatsApp e não comprova a execução dessas etapas.

`confirmacao_email_ficticia.py` fornece à tela da conferência um ensaio local com endereços `@example.test`: códigos aleatórios de uso único, prazo de 15 minutos e limites de tentativas e emissões. Para testar, abra a conferência de uma conta pendente, siga **Testar código de e-mail fictício**, gere o código e abra a **caixa de e-mail fictícia** para copiá-lo; depois volte e confirme-o. A caixa existe apenas na memória do servidor e é apagada quando ele é reiniciado. Ela não envia mensagens ao Gmail ou n8n. Se a entrega fictícia falhar, o código correspondente é invalidado. A confirmação fictícia não libera acesso; a revisão humana e as demais conferências continuam necessárias. A exceção de WhatsApp é um registro manual simulado. Nenhum desses mecanismos é autenticação de produção.

O produto de referência informado por Edilson é **50299 — SUZANO EXPRESS - CURSO DE PANDEIRO - INICIANTE**, registrado em `produtos-eduzz.json`. Edilson confirmou que esse é o único produto a considerar. A correspondência ainda não foi conferida na API. O código exibido não constitui consulta ou validação de venda.

`consulta_eduzz_ficticia.py` ensaia offline o formato de consulta da API de vendas com produto, intervalo, comprador fictício e paginação. Exige e-mails `@example.test`, não possui transporte de rede nem credenciais e não está integrado à tela de conferência. Retorno vazio, pagamento, reembolso e falha exigem revisão; nenhum resultado libera acesso. A [API oficial de vendas](https://developers.eduzz.com/reference/api/get-myeduzz-v1-sales) documenta o escopo `myeduzz_sales_read`. A futura conexão real ainda exige projeto de autenticação, testes, proteção dos dados e validação humana.

`verificar_eduzz.py` oferece uma verificação separada da credencial de teste na API de dados da conta. Ela solicita a credencial de forma oculta no Terminal, não a grava nem exibe dados da conta, não segue redirecionamentos e não consulta vendas. A [Eduzz recomenda o token pessoal somente para testes](https://developers.eduzz.com/docs/api/personal-token), não para produção. Não coloque credenciais em arquivos do projeto ou no Git. O fluxo de autenticação para produção continua pendente.

`verificar_vendas_eduzz.py` é um teste de leitura real, executado manualmente pelo responsável no Terminal. Consulta o produto configurado em um intervalo aproximado de 30 dias e exibe apenas o total retornado. Após erro HTTP 400, tenta formatos alternativos de datas e paginação no mesmo intervalo; as respostas continuam sendo processadas somente em memória. A resposta da API pode conter dados de comprador, mas eles não são exibidos nem salvos pelo script. O total inclui os estados de venda retornados pela Eduzz; não representa alunos elegíveis nem confirma períodos anteriores. Um resultado zero não prova que não existam vendas em outros períodos. Não há liberação de acesso nem integração à prova local.

`testar_compra_eduzz.py` permite um ensaio pontual, em leitura, com o e-mail de um comprador e mês de compra escolhidos pelo responsável. Pede token e e-mail em entrada oculta, envia o e-mail à API da Eduzz para filtragem e exibe apenas contagens por situação. Não grava o token, o e-mail ou a resposta no projeto; a Eduzz recebe a consulta. Divergência de produto ou comprador, paginação incompleta, falha de rede ou resposta inconsistente tornam o teste inconclusivo. Um resultado vazio não prova ausência de direito. Nenhuma situação resulta em liberação automática. O intervalo mensal é consultado em UTC e a API pode interpretar formatos de data de maneiras que ainda exigem validação com exemplos reais.

Execute os testes com:

```sh
python3 -m unittest -v
```

## O que foi implementado

- As regras de vigência e prazo da simulação ficam em `regras_acesso.py`, separadas da interface e do banco para facilitar sua revisão e evolução; elas ainda não constituem autenticação nem autorização de produção.
- Acesso fictício com período de liberação, incluindo bloqueio antes da data inicial e a partir da data final. As datas iniciais de Ana, Bia e Caio são exemplos. A primeira liberação de uma conta pendente por meio da conferência simulada dura dois anos a partir da aprovação.
- Consulta do catálogo da prévia, abertura de aulas disponíveis e retomada da última aula aberta por conta.
- Registro voluntário de prática para itens elegíveis, uma vez por aula e conta, com 20 XP por prática única. Abrir uma aula não registra prática.
- Apostila e demais itens sem player aparecem em preparação e não podem ser registrados como abertos ou praticados.

## Limites

A seleção de conta não é autenticação: qualquer pessoa com acesso local pode escolher qualquer uma delas e simular uma liberação. As caixas são declarações de teste e não conferem identidade, vínculo, compra ou direito. Não há renovação, suporte real, segurança de produção ou integração com o Nutror. A regra de 29 de fevereiro usa, provisoriamente, 28 de fevereiro como data de fim exclusivo dois anos depois; a política e o tratamento de fusos e horários precisam ser definidos para operação real. O vídeo usa a referência provisória da prévia; disponibilidade e direitos precisam de conferência. Não coloque dados reais aqui, não exponha o servidor na rede e não copie esta pasta para o cPanel. A integração é carregada apenas pelo servidor local; a prévia estática em `site/`, inclusive no cPanel, permanece independente e não salva progresso.
