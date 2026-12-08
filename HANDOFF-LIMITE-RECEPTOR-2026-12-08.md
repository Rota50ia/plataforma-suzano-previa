# Retomada — limite do receptor e confirmação de acesso

**Registro:** 8 de dezembro de 2026, antes de Edilson sair. Este é o registro mais recente; complementa o [handoff de 8/12](HANDOFF-RETOMADA-2026-12-08.md) e a [revisão da confirmação](DOCUMENTACAO/REVISAO-CONFIRMACAO-2026-12-08.md).

## Comece por aqui

Edilson quer seguir com a estrutura da plataforma e a confirmação de acesso por e-mail. Ele prefere instruções práticas, uma etapa por vez, e pediu para manter poucas abas do Terminal. A investigação de atualização do n8n e de outros webhooks, assim como alterações no SuzanoBot, continuam para depois.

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
