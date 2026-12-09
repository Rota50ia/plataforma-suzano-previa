# Retomada — limite do receptor e confirmação de acesso

**Privacidade:** revisão estática registrada em `DOCUMENTACAO/REVISAO-CONFIRMACAO-PRIVACIDADE-2026-12-09.md`. A prévia Django usa `DEBUG = True` e está configurada para hosts locais; não deve receber dados reais ou ser publicada como está. Os módulos de envio real seguem desligados. Logs de servidores, proxy, histórico e retenção ainda precisam de revisão com dados fictícios.

**Vínculo entre confirmação e pedido:** foi acrescentada uma proposta revisável e cenários de verificação em `DOCUMENTACAO/REVISAO-CONFIRMACAO-2026-12-08.md`. Nenhum vínculo foi implementado. Comprador e aluno podem diferir; confirmação de caixa não comprova direito e a primeira turma mantém revisão humana. Antes de implementar, definir autenticação, proteção e retenção de endereço e tratamento de falhas.

**Revisão do código de confirmação:** `ConfirmacaoRealTeste` é um ensaio isolado sem vínculo com aluno, pedido, endereço ou sessão. A tela atual usa e-mail fictício; a confirmação do ensaio não libera acesso. Os limites e a validade precisam ser redesenhados e validados para o fluxo de alunos. A revisão consta em `DOCUMENTACAO/REVISAO-CONFIRMACAO-2026-12-08.md`.

**Revisão de envio incerto:** foi acrescentada uma proposta de procedimento em `DOCUMENTACAO/REVISAO-CONFIRMACAO-2026-12-08.md`, baseada no código e nos fluxos locais. Não há mecanismo implementado para resolver `incerto` ou `enviando`; não modificar registros manualmente. A proposta e os cenários de falha precisam de implementação e validação com dados fictícios antes de qualquer uso real.

**Nova concorrência no ensaio V3 sem e-mail:** após o resultado inconclusivo anterior, Edilson esclareceu que o fluxo errado estava aberto; com o ensaio V3 correto em Test workflow, relatou 2 aceitos (HTTP 200), 4 limitados (HTTP 429) e 0 inconclusivos. O cliente valida também o corpo e o identificador dos aceitos. O resultado é compatível com uma reserva anterior na janela de três por hora, mas não confirma sozinho quantas reservas já existiam nem o comportamento de janela vazia. Não repetir imediatamente presumindo janela vazia. Para um ensaio com três vagas, confirmar por leitura a janela ou esperar ao menos uma hora após a última reserva e evitar outros ensaios que a preencham; o horário registrado em São Paulo após o resultado foi aproximadamente 14h38 em 9/12. Nenhum envio real é demonstrado por esse teste.

**Concorrência no ensaio V3:** Edilson executou `testar_concorrencia_ensaio_v3.py` e informou 0 aceitos, 0 limitados e 6 inconclusivos. O primeiro cliente não registrou os códigos HTTP; a causa não foi identificada e nenhuma conclusão sobre o limite é possível. O cliente foi atualizado para exibir contagens por HTTP ou falta de resposta, e testado com respostas simuladas. Não foi repetido. Verificar primeiro o estado do fluxo e os nós executados no n8n antes de qualquer nova tentativa.

**Estado do rascunho V3:** Edilson informou que o fluxo está inativo. A primeira linha de `Validar pedido` segue com `DESTINATARIO_DE_TESTE_NAO_CONFIGURADO`. Não foi feito envio real nesta etapa.

**Destinatário do rascunho V3 conferido:** Edilson copiou a primeira linha de `Validar pedido`, confirmando `DESTINATARIO_DE_TESTE_NAO_CONFIGURADO`. Na versão local essa constante mantém o bloqueio; não foi conferido o código inteiro nem o estado ativo/inativo do fluxo importado. Nenhum destino real foi configurado nesta etapa.

**Revisão visual do rascunho V3:** Edilson mostrou o fluxo `RASCUNHO V3 - Confirmacao controlada com limite Suzano`; a imagem apresenta validação, reserva, limite, duplicação, envio pelo Gmail e resposta para envio incerto. Reabriu Settings e mostrou `Do not save` para execuções manuais, bem-sucedidas e com erro, e `Default - Do not save` para progresso. A captura não mostra o código do destino nem o estado ativo/inativo; conferir diretamente sem solicitar endereço ou credenciais. A topologia visível e os campos do formulário não comprovam segurança, retenção nas outras camadas ou entrega.

**Continuação de 9/12/2026 — ensaio V3:** Edilson executou `plataforma-app/testar_ensaio_v3.py` e informou HTTP 200 e pedido fictício aceito com identificador confirmado pelo cliente. Na sequência, Edilson executou o cliente com `--repetir` após reabilitar Test workflow e informou HTTP 409 e repetição fictícia recusada. Assim, aceitação e recusa sequencial de duplicação foram observadas no cliente; dependem do fluxo aberto ser o ensaio V3 sem e-mail e não demonstram comportamento sob concorrência nessa cópia. Esta observação depende do fluxo aberto ser o ensaio sem e-mail; não comprova entrega real ou segurança de produção. O arquivo local `plataforma-app/.secrets/ultimo-id-ensaio-v3-aceito` contém apenas o identificador fictício aceito e é ignorado pelo Git.
**Settings conferidos novamente:** Edilson abriu as configurações de `ENSAIO V3 - Confirmacao com limite sem email` e mostrou `Do not save` para execuções manuais, bem-sucedidas e com erro, e `Default - Do not save` para progresso. A captura comprova os valores exibidos nessa abertura; não comprova retenção em outros sistemas. Próximo passo: rever separadamente o rascunho V3 com Gmail, mantendo o destinatário bloqueado, o fluxo inativo e sem envio real.


**Atualização de 9 de dezembro de 2026:** Edilson executou `testar_limite_concorrente.py` contra o fluxo completo de ensaio sem e-mail. O cliente informou **3 aceitos, 3 limitados e 0 inconclusivos**, resultado esperado para seis identificadores fictícios simultâneos. Depois, uma divisão por zero na consulta do bloco de reserva produziu `Reserva nao confirmada` e **HTTP 503**; a consulta original foi restaurada e outro pedido fictício recebeu **HTTP 429**, compatível com as três reservas recentes. Uma chamada sem credencial recebeu **HTTP 403**. A falha foi provocada na consulta: não comprova o comportamento em uma indisponibilidade real de banco ou rede; o 403 não identifica a camada de recusa. Os testes não demonstram segurança do fluxo real ou entrega de e-mail. Privacidade, rede e recuperação permanecem abertas.

Uma chamada autenticada com outro destinatário fictício recebeu **HTTP 400**. Foi criado localmente o [rascunho V3](integracoes/n8n/rascunho-confirmacao-controlada-v3.json), inativo, sem credenciais e com destinatário bloqueado, para combinar o limite de teste com o caminho de envio controlado; só prepara mensagem para reserva aceita com identificador correspondente. Os 12 testes locais de `integracoes/n8n/test_rascunho.py` passaram. Edilson importou o V3 no n8n, informou que configurou credenciais e testou o rascunho bloqueado com dados fictícios: a primeira chamada retornou 403, e após conferência das credenciais a chamada seguinte retornou **HTTP 400**. O caminho executado e as configurações de armazenamento ainda devem ser conferidos; a resposta, isoladamente, não prova o envio nem a segurança do fluxo. O rascunho usa o esquema de ensaio. Não configurar destinatário real, ativar ou enviar código antes de revisar e testar o fluxo completo, falhas, privacidade e rede.

Edilson confirmou visualmente que o V3 bloqueado seguiu por `Validar pedido` e `Responder pedido invalido`, sem passar por reserva ou Gmail. Foi criada a cópia [ensaio-confirmacao-v3-sem-email.json](integracoes/n8n/ensaio-confirmacao-v3-sem-email.json), inativa, com destino fictício e envio simulado, para verificar os demais caminhos do V3 separadamente. Ela não tem nó de envio HTTP ou Gmail; 13 testes locais do pacote de rascunhos passaram. Edilson importou a cópia e identificou um nó solto `Responder envio incerto`; ele foi removido do arquivo local e Edilson foi orientado a removê-lo apenas no ensaio importado, configurar `Header Auth teste 2` e `Postgres receptor limite teste` e conferir `Do not save`. A exclusão do nó solto no fluxo importado não foi confirmada explicitamente; as configurações visíveis foram conferidas depois, como registrado abaixo.

No ensaio V3 sem e-mail, uma chamada com identificador fictício novo retornou **HTTP 429**, com mensagem `Limite de teste atingido`. Uma falha SQL simulada em `Reservar identificador` retornou **HTTP 503**; após a instrução de restaurar a consulta original, uma nova chamada retornou novamente **HTTP 429**. Isso demonstra esses caminhos no ensaio, não indisponibilidade real do banco. Ainda faltam testar aceitação e duplicação nessa cópia quando houver capacidade na janela, além de confirmar visualmente as configurações de execução.

Uma chamada autenticada ao ensaio V3 sem e-mail, com outro destinatário fictício, retornou **HTTP 400**. Uma chamada sem credencial retornou **HTTP 403**; a camada específica de recusa não foi identificada. A repetição de um identificador fictício do ensaio anterior retornou **HTTP 409**, mesmo com o limite vigente. Uma chamada com código fictício em formato inválido também retornou **HTTP 400**.

Edilson mostrou as configurações dos dois fluxos V3 no n8n: salvamento de execuções manuais, bem-sucedidas e com erro em `Do not save`, e progresso em `Default - Do not save`. As capturas mostram os valores no formulário; não comprovam retenção de outras camadas nem, isoladamente, que as configurações foram salvas e reabertas.

Enquanto a janela de limite termina, a lógica local de confirmação foi reforçada: um envio com estado `incerto` agora impede outra emissão, tal como um envio em andamento. Os 10 testes de `alunos.test_confirmacao_real_teste` passaram no SQLite de teste. O módulo não está ligado à interface ou ao Gmail; o procedimento de análise e resolução de envios incertos ainda precisa ser projetado e testado, sem alteração manual de registros para contornar o bloqueio.

**Registro:** 8 de dezembro de 2026, antes de Edilson sair. Este é o registro mais recente; complementa o [handoff de 8/12](HANDOFF-RETOMADA-2026-12-08.md) e a [revisão da confirmação](DOCUMENTACAO/REVISAO-CONFIRMACAO-2026-12-08.md).

## Comece por aqui

**Preferência de comunicação confirmada em 9/12:** Edilson aprovou instruções curtas e completas, diretamente aplicáveis, com uma breve explicação quando necessária e uma lista clara das ações e credenciais pelo nome. Evitar explicações longas e excesso de etapas fragmentadas; encerrar indicando o que ele deve informar quando concluir. Nunca pedir valores de credenciais.

Edilson quer seguir com a estrutura da plataforma e a confirmação de acesso por e-mail. Ele prefere instruções práticas, agrupando ações simples conforme a preferência acima, e pediu para manter poucas abas do Terminal. A investigação de atualização do n8n e de outros webhooks, assim como alterações no SuzanoBot, continuam para depois.

O último resultado foi o ensaio sequencial do **limite de reservas no n8n**, em fluxo e banco de teste: três identificadores fictícios novos foram aceitos, a repetição do primeiro foi recusada com HTTP 409, e o quarto identificador novo recebeu HTTP 429 e `Limite de teste atingido`. O fluxo não usa Gmail e não enviou mensagens.

**Próximo passo:** testar seis pedidos fictícios simultâneos no fluxo completo. O cliente [testar_limite_concorrente.py](plataforma-app/testar_limite_concorrente.py) está preparado, mas **ainda não foi executado**. O programa espera três aceitos e três limitados; respostas diferentes, falhas de rede ou um webhook de teste que não receba as seis chamadas tornam o ensaio inconclusivo. Não contar uma resposta HTTP 200 isolada como aceitação: o cliente confere também o JSON e o identificador.

As três reservas do ensaio sequencial podem continuar dentro da janela de uma hora. Foi preparado [preparar_janela_limite_ensaio.py](plataforma-app/preparar_janela_limite_ensaio.py), que, sob bloqueio transacional, move **somente os três registros informados** para 61 minutos atrás, sem apagá-los; se as reservas recentes forem diferentes dos três IDs, cancela toda a alteração. **Edilson ainda não executou esse programa**: ao ser orientado, perguntou sobre a aba e em seguida precisou sair. Não presumir que a janela tenha sido alterada.

Se menos de uma hora tiver passado e as reservas ainda forem exatamente as três abaixo, o comando preparado na pasta `plataforma-app/` é:

```sh
.venv/bin/python preparar_janela_limite_ensaio.py \
  26a2474c-7dfc-4588-92d3-75d8dcef2a8a \
  93e74478-7a05-48fc-b9de-df0a0d6ae505 \
  998a5b26-7a18-4c98-9851-9292c1307996
```

Ele pede a senha do proprietário `suzano_plataforma_teste` sem mostrá-la. Os IDs são fictícios. Se a janela já tiver expirado, o programa pode recusar a operação, como foi projetado; nesse caso não forçar nem alterar dados por suposição. Conferir a contagem atual no banco de teste por um meio de leitura controlado e seguir com uma janela disponível. Não apagar registros, não mudar os dados de outros bancos e não pedir senha na conversa.

Quando a janela estiver disponível, deixar o fluxo **`ENSAIO - Limite de reservas sem email`** em **Test workflow** e executar, a partir de `plataforma-app/`, com o Python do sistema que já funcionou com HTTPS no Mac:

```sh
/usr/bin/python3 testar_limite_concorrente.py
```

O cliente envia seis identificadores diferentes e dados fictícios ao webhook de **teste**, sem reenvios automáticos. Avaliar as contagens e, se necessário, os blocos no n8n. Não tratar rejeição de conexão ou webhook indisponível como prova de que o limite funcionou.

## Banco de teste, rede e acesso

- O serviço PostgreSQL de teste é `suzanoblog_confirmacao-teste`, no projeto Easypanel `suzanoblog`. **Ele não tem porta publicada.** Não confundir com os bancos do SuzanoBot ou o WordPress.
- `confirmacao_teste` é o banco anterior, usado pelos ensaios n8n anteriores. `suzano_plataforma_teste` é outro banco no mesmo serviço, criado exclusivamente para os testes Django e do receptor. Não executar testes Django ou migrations em `confirmacao_teste`.
- A role proprietária `suzano_plataforma_teste` não tem privilégios administrativos. A role `suzano_receptor_n8n_teste` é exclusiva do receptor fictício; uma conexão autenticada confirmou que consegue executar a função e não tem acesso direto às tabelas. As senhas foram criadas por Edilson no terminal e não foram compartilhadas.
- No banco dedicado, o esquema persistente de ensaio é `suzano_receptor_ensaio`; a função `reservar(uuid)` aplica um limite **provisório de três reservas novas por hora**, retorna estados distintos para aceitação, duplicação e limite e usa uma linha transacional de controle. É uma prova para um destinatário fictício, não política de produção. Não apagar o esquema ou ajustar seus dados fora do escopo do ensaio.
- O host da rede interna usado na nova credencial n8n é `suzanoblog_confirmacao-teste`, porta 5432. A credencial é **Postgres receptor limite teste**; o Header Auth do fluxo fictício é **Header Auth teste 2**. A credencial real **Header Auth account** é separada. Não abrir, copiar, regenerar ou compartilhar seus valores por suposição.
- Para o Mac acessar o PostgreSQL, foi usada uma ponte temporária no **loopback** da VPS mais túnel SSH, sem expor porta pública. O código revisável está em [ponte-local-teste.py](integracoes/postgres/ponte-local-teste.py); uma cópia temporária foi colocada na VPS em `/tmp/suzano-ponte-YxjJFx/ponte-local-teste.py`, caminho que pode desaparecer após reinício. A ponte dura no máximo 20 minutos ou até Control+C. A última aba pode estar aberta quando Edilson sair; orientá-lo a encerrá-la e não presumir que continua ativa na próxima sessão.
- A conexão SSH foi estabelecida sem enviar senhas pela conversa. Caso o cliente apresente novo aviso de chave do servidor, comparar a impressão digital com a exibida pelo console confiável da VPS; não aceitar uma alteração por suposição.
- `psycopg` e `psycopg-binary` 3.3.10 foram instalados na `.venv` após download HTTPS pela VPS e conferência SHA-256 com o PyPI. O Mac não conseguiu acessar `files.pythonhosted.org` diretamente; não desativar TLS para contornar isso. A dependência opcional está em [requirements-postgres-teste.txt](plataforma-app/requirements-postgres-teste.txt).

## Resultados e limites das verificações

- A suíte Django no PostgreSQL dedicado passou com **17 testes**, incluindo emissão e confirmação em processos separados, limite de três reservas, expiração, rollback, seis pedidos simultâneos com IDs diferentes, duplicatas simultâneas e bloqueio de isolamento diferente de `READ COMMITTED`.
- Uma execução anterior com `--keepdb` falhou em cinco testes porque o `flush` da execução anterior havia removido a linha de controle criada pela migration. A regra falhou fechada; a preparação dos testes foi corrigida, e duas execuções consecutivas de 16 testes passaram antes de acrescentar o teste de isolamento, seguido da suíte de 17 testes aprovada. A linha não é recriada automaticamente pelo serviço real: sua ausência deve bloquear a confirmação.
- No n8n, o primeiro pedido ao novo fluxo de limite recebeu HTTP 503 porque a credencial não entregava a senha como texto; um pedido posterior conectou e foi aceito. Não registrar nem pedir detalhes de senha.
- Na última checagem local, os quatro testes dos programas de preparação da janela e de concorrência passaram. Eles são testes simulados e não substituem o ensaio real do fluxo n8n.
- O fluxo anterior de falha simulada retornou 503, e a repetição do identificador retornou 409. Isso não comprova a resposta a um timeout real no Gmail. As opções de salvamento do fluxo de limite no n8n foram conferidas como **Do not save**; isso não garante ausência de dados no editor, proxy, histórico ou observabilidade.
- Uma captura das linhas visíveis do log n8n não mostrou os marcadores de um pedido fictício. Uma consulta por contagem no Traefik encontrou dez linhas relacionadas ao caminho de ensaio, sem os marcadores fictícios nessas linhas. São evidências parciais, não auditoria completa de privacidade ou retenção.

## Confirmação real ainda bloqueada

O fluxo separado **`RASCUNHO V2 - Confirmacao controlada Suzano`** tem Gmail configurado, mas o destinatário permanece como `DESTINATARIO_DE_TESTE_NAO_CONFIGURADO`. Uma chamada autenticada com dados fictícios foi recusada com HTTP 400 antes da reserva e do Gmail. Não configurar destinatário real, ativar/publicar o fluxo ou enviar códigos até revisar limites, rede, privacidade, falhas, recuperação e operação. O endereço próprio de Edilson foi autorizado anteriormente para um futuro teste controlado; não registrar o endereço desnecessariamente nem usar o fluxo com terceiros.

Confirmação de e-mail não prova identidade ou direito ao curso. A primeira turma continua com revisão humana; o acesso original no Nutror deve ser preservado. O prazo de dois anos, a prática voluntária e as demais decisões estão no [handoff geral](HANDOFF-GERAL-RETOMADA-2026-12-06.md).

## Git e arquivos locais

O diretório `plataforma-suzano-previa` contém alterações e arquivos novos não commitados, inclusive este handoff, os fluxos, os testes e a aplicação Django. O último commit local é `5a97f28`; `origin/main` é apenas a referência local armazenada e não foi consultada na rede nesta etapa. Não presumir que o trabalho mais recente esteja no GitHub. Não foi feito commit nem push nesta etapa.

Antes de qualquer commit ou envio, revisar arquivos e testes e manter fora do Git `db.sqlite3`, `.venv`, `.secrets`, credenciais, dados pessoais desnecessários e arquivos `*.local.json`. A migration local `0005` foi exercitada nos bancos temporário e PostgreSQL de teste, mas não foi aplicada ao `db.sqlite3` local; não apagar esse banco fictício, pois contém progresso de demonstração. A pasta pai não é um repositório Git. Publicar a prévia no cPanel é operação diferente de enviar código ao GitHub.
