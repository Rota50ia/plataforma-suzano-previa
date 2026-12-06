# Retomada — acesso e progresso

**Registro:** 6 de dezembro de 2026. Edilson escolheu priorizar acesso e progresso da plataforma Suzano Express 2.0.

## Projeto correto e estado

- O repositório indicado por Edilson é `Rota50ia/plataforma-suzano-previa`. A cópia local está em `~/Desktop/PLATAFORMA SUZANO 2.0 2027/plataforma-suzano-previa/` e aponta para esse endereço.
- Ao iniciar esta etapa, a cópia estava na branch `main`, commit local `f0221c1`. A prova local e este handoff foram criados nessa cópia; consulte o estado do Git e compare com o remoto para confirmar a situação atual.
- A prova local anterior, mencionada nos registros como parte de `Rota50ia/suzano-bot-2.0`, não foi encontrada nas buscas locais realizadas. A solução abaixo foi criada de forma separada e não substitui a comparação com a prova anterior, caso seja recuperada. Edilson confirmou que o projeto de trabalho é o repositório da prévia; não é necessário clonar outro repositório para continuar nele.

## O que foi desenvolvido

Em [prova-acesso-progresso](prova-acesso-progresso/README.md), uma aplicação Python local usa contas fictícias, SQLite e o catálogo de 55 itens da prévia. Ela demonstra bloqueio por situação e período, separação do progresso por conta, retomada da última aula aberta e registro voluntário de prática: 20 XP por primeira prática em cada aula elegível, sem novo XP por repetição. Itens sem vídeo aparecem em preparação.

O servidor local oferece um link para abrir a interface visual existente com a conta fictícia escolhida. Nessa experiência, a página inicial mostra a última aula aberta e os pontos salvos, e o botão **Pratiquei** registra a prática. A integração é carregada apenas pelo servidor da prova; a prévia estática em `site/`, inclusive sua possível cópia no cPanel, continua independente e não salva progresso.

## Validação realizada

- Passaram seis testes automatizados, cobrindo catálogo, períodos e estados de acesso, bloqueios, persistência, isolamento entre contas, registro único de prática e integração dos endpoints locais. A sintaxe do JavaScript também foi verificada.
- No navegador do Mac, Edilson confirmou acesso bloqueado para Caio vencido e Dani aguardando conferência, e informou que a separação de Bia estava correta.
- Edilson abriu a interface integrada, viu a conta Ana e confirmou que os pontos foram somados após nova prática. No momento deste registro, o banco fictício local mostrava Ana com duas aulas abertas, duas práticas e 40 XP; última aula aberta: Exercício 5. Esses dados locais podem mudar ou ser apagados, e o banco está ignorado pelo Git.
- A reprodução dos vídeos, a segurança, a operação real e a identidade ou elegibilidade dos alunos não foram validadas por esses testes.

## Como iniciar

No Terminal do Mac:

```sh
cd "$HOME/Desktop/PLATAFORMA SUZANO 2.0 2027/plataforma-suzano-previa/prova-acesso-progresso"
python3 app.py
```

Abrir `http://127.0.0.1:8765`, escolher uma conta fictícia ativa e seguir o link para a prévia visual. Para encerrar, usar Control+C no Terminal. Detalhes e limitações estão no [README da prova](prova-acesso-progresso/README.md).

## Próxima etapa e cuidados

Continuar o desenvolvimento de acesso de alunos, começando pelo desenho e validação da conferência de identidade, vínculo e direito ao curso. A regra registrada é conceder dois anos gratuitos aos alunos elegíveis a partir de sua liberação individual, com preservação do acesso original ao Nutror. É necessário definir e implementar autenticação real, concessão e vencimento, operação de suporte e segurança antes de uso por alunos reais. As datas fictícias da prova **não implementam** a concessão de dois anos. Não colocar dados reais na prova, não expô-la à rede e não publicá-la no cPanel.

Os handoffs anteriores preservam as demais regras e decisões: [28/11](HANDOFF-PROXIMA-SESSAO-2026-11-28.md) e [retomada após recuperação](../HANDOFF-RETOMADA-APOS-RECUPERACAO.md). Metas e lembretes seguem opcionais, e o Nutror permanece como alternativa.

## GitHub e ambiente

Edilson autenticou o Git no Terminal do Mac e uma consulta de leitura ao repositório separado do SuzanoBot retornou um HEAD. Nenhum token foi compartilhado na conversa. Os comandos executados pelo agente continuaram sem resolver `github.com`, mesmo após a autenticação: isso aponta para uma restrição de rede do ambiente do agente, separada da autenticação. Não presumir que o acesso remoto do agente esteja resolvido; não solicitar que o token seja enviado em mensagens. A abertura de portas locais também foi bloqueada para o agente, mas o servidor funcionou quando Edilson o iniciou no Terminal do Mac.
