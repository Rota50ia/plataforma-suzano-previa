# Confirmação de e-mail real — preparação do teste controlado

> **Atualização de 11/12:** o teste isolado de código na própria caixa foi realizado: Edilson confirmou o recebimento e o cliente confirmou o código, sem liberar aluno. O destinatário foi restaurado para bloqueado segundo seu relato. Consulte o [handoff atualizado](../HANDOFF-ACESSO-CONFIRMACAO-2026-12-11.md) antes de prosseguir; o texto abaixo registra a preparação e o estado em 7/12, não as pendências atuais.

Registro: 7 de dezembro de 2026, horário de São Paulo.

## O que já foi confirmado

Edilson realizou uma compra própria do produto Iniciante (50299). Ele mostrou a venda paga no painel da Eduzz e uma consulta manual em leitura retornou uma venda paga para o produto e endereço informados. Uma mensagem de teste enviada manualmente pelo n8n, usando a conta remetente indicada, chegou ao endereço de teste de Edilson. Esses testes são independentes: o envio não contém código, não verifica a caixa e não libera acesso.

O fluxo local de entrega a esse endereço está em `integracoes/n8n/teste-entrega-aluno.local.json` e é ignorado pelo Git por conter um endereço pessoal. Ele é manual e não deve ser usado como integração da plataforma.

## Próxima prova integrada

Preparar uma demonstração isolada para a caixa autorizada de Edilson, sem permitir destinatários arbitrários. A aplicação deve emitir um código aleatório de uso único com expiração e limites, armazenar apenas representação protegida no servidor e aceitar a confirmação em uma tela de teste. O código não será mostrado na caixa fictícia nem colocado no Git, URL ou logs.

Foi preparada uma primeira parte local em `plataforma-app/alunos/confirmacao_real_teste.py` e `transporte_email_teste.py`. Os testes simulam o transporte e cobrem geração, código incorreto, expiração, uso único, limites e resposta incerta. O envio fica desabilitado por padrão, exige HTTPS e credencial, e não tenta reenviar automaticamente. A tabela de teste é independente dos pedidos e não libera acesso. Nenhuma tela, credencial real ou receptor n8n está conectado a esses módulos; eles não enviaram códigos. As garantias de concorrência e persistência da prova local precisam de revisão para qualquer operação fora deste ensaio.

O arquivo `integracoes/n8n/rascunho-confirmacao-controlada.json` contém um **rascunho inativo e incompleto**, sem credenciais e com destinatário não configurado; ele recusa solicitações por padrão. Prevê autenticação por cabeçalho, validação de um destinatário fixo, reserva de identificador em PostgreSQL, envio e resposta sem código. O arquivo `integracoes/n8n/registro-envios-teste.sql` descreve uma tabela independente com identificador único, para um banco de teste dedicado. O registro é feito antes do envio; se o resultado for incerto ou falhar depois da reserva, não reenviar o mesmo pedido automaticamente. O SQL foi executado no banco de teste e o rascunho foi importado em um fluxo separado; ele ainda não foi executado.

Três verificações locais passaram para o rascunho: estrutura, contrato da resposta e validação JavaScript simulada. Não são testes do fluxo no n8n ou da entrega. Antes de qualquer uso real, é preciso conferir a conexão isolada e a segurança de rede do banco; configurar credencial própria no webhook e credencial Gmail de envio, com segredos fora do Git e da conversa; verificar o comportamento de duplicatas, concorrência e resposta sem código na versão instalada; revisar todos os locais que possam registrar dados; testar falhas e simultaneidade com código e destinatário fictícios. A ausência de salvamento de execuções no rascunho não garante que infraestrutura, proxies, observabilidade ou o editor não exibam dados. A retenção segura dos identificadores e o limite de uso no receptor também continuam por definir. Só depois disso testar uma mensagem para a caixa autorizada por Edilson.

## Banco de teste preparado

Edilson criou o serviço PostgreSQL `confirmacao-teste` no projeto `suzanoblog`, separado dos bancos existentes. Criou o banco `confirmacao_teste`, a tabela de reserva de identificadores e a role `suzano_envio_teste` com senha definida diretamente no terminal. Foi confirmada permissão para inserir e ler o identificador, sem permissão de atualização ou exclusão. Um ensaio com a role aceitou a primeira inserção e recusou a repetida; a transação foi revertida. Não foram armazenados códigos, destinatários ou dados reais nessa tabela. O comportamento do fluxo completo, segurança de rede, backups e testes de concorrência continuam por verificar.

Edilson configurou no n8n uma credencial separada para a role limitada, usando o host interno indicado pelo Easypanel, e relatou conexão bem-sucedida. A conexão usa a rede interna entre contêineres, sem TLS; isso deve ser revisto antes de qualquer produção. O fluxo real continua sem destinatário e sem ativação.

Depois, Edilson salvou uma credencial exclusiva para o webhook e selecionou a credencial Gmail no rascunho. Foi preparado `integracoes/n8n/ensaio-confirmacao-sem-email.json`, um fluxo separado, inativo, que aceita apenas `aluno@example.test` e substitui o envio Gmail por uma etapa simulada. Usa o mesmo banco de teste. O cliente local `plataforma-app/testar_receptor_ficticio.py` envia um pedido por vez somente à URL de teste e pode repetir o identificador para conferir a deduplicação; usa um valor de autenticação fictício próprio, não a credencial real. Não ativar o webhook real nem enviar códigos reais enquanto as pendências de segurança e privacidade estiverem abertas.

O primeiro teste de ponta a ponta do ensaio foi aceito, mas **a repetição do mesmo identificador também recebeu confirmação**, apesar do teste anterior diretamente no PostgreSQL ter bloqueado uma segunda inserção. O fluxo não enviava e-mails. Os dois arquivos locais receberam uma verificação adicional: a mensagem só é preparada se o Postgres retornar o identificador recém-reservado. Cinco testes locais do rascunho passaram, incluindo simulação de resposta vazia ou divergente. Edilson aplicou a correção ao fluxo fictício importado: um pedido novo foi aceito e a repetição parou no bloco de preparação, com o erro de reserva ausente ou pedido repetido. Essa rejeição aparece como erro técnico e ainda precisa de tratamento mais claro; a causa exata do comportamento anterior não foi comprovada.

Ao inspecionar as configurações do fluxo fictício importado, Edilson mostrou que as opções para salvar execuções bem-sucedidas, com erro e manuais apareciam como **Default - Save**, embora o arquivo JSON local tenha solicitado não salvar. Não supor que configurações do JSON foram aplicadas: ajustar e verificar cada fluxo no painel, inclusive o fluxo real separado, e avaliar registros de infraestrutura e exposição em tempo de execução. Até o momento os dados enviados ao ensaio eram fictícios e a credencial dele era pública e distinta da credencial reservada para o fluxo real.

Edilson alterou as três opções no fluxo fictício para **Do not save** e confirmou após reabrir as configurações; o progresso de execução também aparece como **Default - Do not save**. Isso não comprova exclusão de execuções anteriores nem impede a exibição de dados no editor durante testes ou em outros registros.

As mesmas três opções foram configuradas e verificadas após reabrir o fluxo real separado; o progresso também aparece como **Default - Do not save**. Isso não prova que logs de infraestrutura estejam livres de dados sensíveis, nem substitui o teste de autenticação, permissões, concorrência e entrega. Edilson informou ter atualizado o bloco de proteção de duplicação no fluxo real importado; sua aplicação e comportamento no n8n ainda precisam ser verificados sem enviar mensagens reais.

**Edilson informou que aplicou a correção ao fluxo real importado**, mas essa alteração ainda não foi verificada nem testada no n8n. Não ativá-lo até validar concorrência, falhas, limites, segurança dos dados de execução e os demais requisitos. Nenhum código real foi enviado.

A comunicação da aplicação com n8n precisa de canal autenticado, transporte HTTPS, destino limitado, controle contra repetição e tratamento de falhas. O n8n deve rejeitar chamadas não autenticadas, validar conteúdo e destinatário, não persistir códigos em dados de execução e informar ao aplicativo se aceitou ou falhou. Como falhas de rede podem deixar o resultado do envio incerto, um reenvio não pode ser tratado como seguro sem um desenho de idempotência.

O n8n possui URLs distintas para teste e produção; a URL de teste pode exibir os dados recebidos no editor. As configurações de armazenamento variam por tipo de execução. Antes de trafegar um código, conferir as opções disponíveis na instalação e onde dados de execução ou infraestrutura podem ser registrados. Fontes: [Webhook n8n](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/) e [configurações do fluxo](https://docs.n8n.io/workflows/settings/).

Um teste concluído deve demonstrar entrega, confirmação do código correto, rejeição de código errado, expirado ou repetido e tratamento de falhas. Confirmar o e-mail não comprova identidade nem direito de matrícula. A liberação do primeiro grupo permanece sujeita a revisão humana, e a integração Eduzz de produção ainda deve ser projetada.

## Limites

Não reutilizar o fluxo manual como endpoint público; não publicar a prova local, não alterar fluxos existentes e não liberar contas de alunos reais. A confirmação fictícia existente tem chave pública de desenvolvimento, caixa de teste e controles inadequados para uso real. Não transportar códigos em registros de execução, prints ou mensagens na conversa. Os serviços existentes do SuzanoBot permanecem fora do escopo.
