# Aplicação da plataforma — preparação local

Aplicação local inicial, separada da prova fictícia anterior. Usa sessões Django, catálogo da prévia e banco SQLite próprio para testar a jornada de alunos fictícios. A tela simples oferece um link para a prévia visual existente, conectada ao nome, progresso, retomada e práticas da conta de teste. Não usar com dados reais nem implantar.

Para preparar o ambiente no Mac com Python 3.13 instalado:

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Execute os comandos a partir desta pasta. O ambiente virtual `.venv` não é incluído no Git. Não configure credenciais ou serviços externos nesta etapa.

## Experimentar no Mac

```sh
.venv/bin/python manage.py migrate
.venv/bin/python manage.py criar_contas_ficticias
.venv/bin/python manage.py runserver 127.0.0.1:8770
```

Abra http://127.0.0.1:8770/. Para testes, há duas contas fictícias: `ana_teste` e `bia_teste`, ambas com a senha de demonstração `somente-teste-2026`. O comando de criação não altera contas existentes nem reinicia seu progresso. Encerre o servidor com Control+C. O banco `db.sqlite3` é local, ignorado pelo Git e independente da prova anterior; não o apague se quiser preservar o progresso fictício.

Para ensaiar a conferência, entre com `equipe_teste` e a mesma senha de demonstração. A equipe vê os pedidos de `dani_teste` e `eli_teste` e pode salvar uma conferência parcial ou simular a liberação após completar identidade, vínculo, direito, relação entre comprador e aluno, confirmação fictícia de e-mail ou exceção fictícia de WhatsApp e revisão humana. A confirmação simulada exige gerar um código e confirmá-lo usando uma caixa que existe apenas na memória do processo, em endereços `@example.test`; **nenhuma mensagem real é enviada**. Os códigos expiram em 15 minutos, permitem cinco tentativas e no máximo três emissões por hora. A caixa desaparece quando o servidor reinicia; uma emissão nova invalida o código anterior. Depois da liberação fictícia, a conta pode entrar com a mesma senha de demonstração. O acesso anterior, se existente, não é renovado automaticamente. O prazo é calculado provisoriamente por dois anos, com o tratamento provisório de 29/2 para 28/2. Testes verificam o início inclusivo, o fim exclusivo e esse caso de ano bissexto; a regra final ainda precisa ser definida.

Ao entrar, abra uma aula, registre a prática voluntária e volte ao início; a primeira prática por aula elegível vale 20 XP. Saia e entre com a outra conta para conferir a separação. O link **Abrir a prévia visual com este progresso** permite experimentar a interface existente com a mesma conta. Na prévia visual, somente nome, aulas abertas, retomada, práticas e XP são ligados ao banco da aplicação; os outros elementos continuam ilustrativos. As referências do Vimeo estão sujeitas às permissões existentes. A apostila continua indisponível.

Na tela de curso da aplicação local, a contagem de aulas abertas e praticadas e o botão de retomada usam o progresso da conta fictícia; a prévia estática continua ilustrativa. Se o registro de abertura falhar, o aluno pode tentar novamente antes de registrar a prática.

Os links da lista e de retomada agora abrem diretamente a aula na prévia visual, onde está o vídeo incorporado. A reprodução depende das permissões do Vimeo e deve ser conferida no navegador; as páginas técnicas de teste continuam acessíveis pelas rotas locais anteriores.

## Verificações e limites

O controle local da confirmação real de teste requer a migration `0005`. A migration `0006` acrescenta somente para ensaio um registro de resolução de desafio expirado, sem interface e sem implantação real; ambas foram aplicadas aos bancos temporários de teste, não necessariamente ao banco de demonstração existente. Emissões e confirmações usam controle transacional; uma emissão em andamento ou com resultado incerto bloqueia outra. No SQLite, uma disputa pode resultar em erro de banco bloqueado, sem envio ou confirmação; a concorrência precisa de validação no banco definitivo. A resolução experimental exige confirmação humana sobre o processamento remoto e não verifica isso automaticamente; ainda não constitui procedimento seguro de operação. Não alterar registros manualmente para contornar o bloqueio.

A migration `0007` e `alunos/vinculo_confirmacao_teste.py` acrescentam uma prova local do vínculo entre o desafio de teste e um pedido fictício. Não estão conectados à interface ou a alunos reais; o endereço de teste é derivado dos usuários fictícios, o limite e bloqueio por envio incerto continuam globais e a alteração de endereço ainda exige desenho seguro. As migrations novas foram exercitadas em bancos temporários; não foram aplicadas ao banco da demonstração.

Para a prova PostgreSQL, `requirements-postgres-teste.txt` registra a dependência opcional. `testar_postgres_isolado.py` aceita somente o banco e usuário de teste fixos via loopback, confere proprietário e privilégios, pede a senha sem mostrá-la e executa testes que podem limpar tabelas do banco dedicado. Não usar dados reais. Em 8/12, 11 testes passaram no PostgreSQL de teste, incluindo duas verificações com processos separados. Isso não valida o ambiente definitivo ou entrega real. A ponte SSH temporária foi preparada em `../integracoes/postgres/` e deve ser encerrada após o uso.

Execute `.venv/bin/python manage.py test` para testar login, acesso vencido, catálogo, isolamento, retomada, repetição de prática, ligação da prévia, proteção CSRF, conferência e confirmação fictícias. A aplicação usa configuração de desenvolvimento, chave pública de teste, banco local e senhas de demonstração conhecidas. Não oferece ainda cadastro ou recuperação de conta, confirmação de e-mail real, operação administrativa real, integração Eduzz/n8n, nem as proteções e operação necessárias para alunos reais. O prazo e o acesso das contas são apenas exemplos.
