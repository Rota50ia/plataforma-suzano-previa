# Preparação da confirmação por e-mail

> **Atualização de 11/12:** em ensaio separado, Edilson confirmou o recebimento do e-mail na própria caixa e a confirmação do código, sem liberar alunos. Ele informou ter restaurado o destinatário bloqueado no fluxo. Há também um protótipo local de vínculo a pedido fictício; ele não está conectado à interface ou à operação real. Consulte o [handoff atualizado](../HANDOFF-ACESSO-CONFIRMACAO-2026-12-11.md). As decisões e testes mais antigos abaixo são históricos quando divergem desse registro.

## Decisão de produto

Confirmar o acesso ao e-mail usado na compra. Usar apoio humano pelo WhatsApp quando necessário e manter revisão humana de todos os pedidos do primeiro grupo. Quando comprador e aluno forem pessoas diferentes, a confirmação da caixa do comprador não comprova, por si só, o vínculo com o aluno.

## Estado atual

A prova local usa endereços fictícios `@example.test` e entrega um código em uma caixa fictícia em memória, acessível pelo navegador local. Ela não envia e-mails nem pode autenticar alunos reais. A consulta pontual de venda na Eduzz foi testada separadamente; ela ainda não está ligada à interface de conferência.

## Próximas decisões para integrar

1. Identificar a conta remetente e o serviço de e-mail usado por ela. O uso de cPanel para a prévia não confirma que o domínio use o mesmo serviço para enviar e-mails.
2. Identificar o serviço de hospedagem que executará o aplicativo funcional. O servidor Python da prova é local e a prévia estática no cPanel não executa essa integração por si só.
3. Preparar um serviço de envio compatível com o provedor escolhido, com credenciais armazenadas fora do código e controle sobre falhas e limites. Não inserir senhas ou chaves no repositório ou na conversa.
4. Confirmar os registros de autenticação do domínio para o serviço selecionado, inclusive SPF e DKIM, e avaliar DMARC. Em cPanel, a tela [Email Deliverability](https://docs.cpanel.net/cpanel/email/email-deliverability-in-cpanel/) pode mostrar problemas quando a função estiver disponível. Registros DNS não devem ser modificados sem verificar o serviço e os registros já existentes.
5. Implementar confirmação real com identificador aleatório, prazo limitado, uso único, limites de tentativas e envio, respostas que não revelem se uma conta existe e armazenamento protegido. A aprovação humana continua separada da confirmação do e-mail.
6. Testar primeiro com uma caixa controlada pelo responsável: entrega, expiração, repetição, reenvio, erro de envio e revisão humana. Antes de usar dados de alunos, implementar autenticação e controle de acesso apropriados e validar o fluxo operacional.

O prazo de 15 minutos usado na prova local é um valor de teste e não uma decisão final. A operação de envio para a plataforma, suas credenciais de produção e configurações necessárias ainda não foram realizadas ou verificadas. Um envio real isolado para a própria caixa foi testado conforme registrado abaixo.

## Remetente indicado

Edilson informou que usa **suzanoexpresspandeiro@gmail.com** como remetente. Um envio real isolado para essa mesma caixa foi testado com sucesso, conforme relato dele. Por se tratar de um endereço `@gmail.com`, não devemos alterar os registros DNS de `suzanoexpress.com.br` para configurar essa conta.

Uma opção a avaliar é autenticar no Gmail por OAuth e solicitar apenas o escopo de envio `https://www.googleapis.com/auth/gmail.send`. Segundo a [documentação do Google](https://developers.google.com/workspace/gmail/api/auth/scopes), esse escopo é sensível e pode requerer verificação. O [guia de início rápido](https://developers.google.com/workspace/gmail/api/quickstart/python?hl=pt-br) exige projeto no Google Cloud e Gmail API habilitada; o exemplo do Google é para teste, e o ambiente de produção precisará de desenho próprio. Não salvar arquivos de credenciais ou tokens no Git. A prova local atual usa Python 3.9 no Mac; o guia consultado requer Python 3.10.7 ou posterior, portanto a versão precisará ser verificada ou atualizada se essa implementação for adotada.

Edilson informou **suzano-express-2** como projeto no Google Cloud e enviou imagem mostrando a Gmail API ativada nele. Depois foi criado um cliente OAuth Web separado, autorizado para teste com escopo de envio. Não presumir que o nome informado seja o ID do projeto.

Na Google Auth Platform, Edilson mostrou um cliente OAuth Web chamado **suzano express 2**, com origens e URLs de retorno em `https://n8n.edilsonmorais.com.br`, incluindo um caminho identificado como Gmail. O console alerta que há cliente sujeito a exclusão por inatividade. Edilson esclareceu que **esse endereço é do n8n antigo e não é mais o atual**. Ainda não foi identificado se esse cliente antigo é utilizado por alguma integração remanescente. Não modificar, excluir ou regenerar a credencial antes de identificar seu uso. O Google documenta [a política de exclusão de clientes OAuth inativos](https://support.google.com/cloud/answer/15549257).

O endereço informado para o n8n atual é `https://edilson-dark-n8n.7lvlou.easypanel.host/`. Um envio manual para a própria caixa foi testado nele; a ligação com a plataforma ainda não. A URL de retorno foi copiada da credencial exibida pelo próprio n8n. A implementação atual da credencial Gmail no [código público do n8n](https://github.com/n8n-io/n8n/blob/master/packages/nodes-base/credentials/GmailOAuth2Api.credentials.ts) inclui permissões amplas por padrão; a instalação apresentada não mostrou opção de escopos personalizados e por isso foi usada outra credencial, descrita abaixo.

Edilson mostrou na lista do n8n atual uma credencial **rota50ia**, do tipo **Gmail OAuth2 API**. A imagem não confirma qual conta Gmail está ligada, suas permissões, se a credencial está conectada ou se algum fluxo a usa. Não editar nem substituir a credencial antes de identificar seu uso.

A tela da credencial `rota50ia` mostra a URL de retorno `https://edilson-dark-n8n.7lvlou.easypanel.host/rest/oauth2-credential/callback` e o estado “Saved”. Isso confirma que essa credencial está salva, não que sua autorização Gmail funcione. A nova conexão de teste usa uma credencial OAuth2 genérica separada.

Ao tentar autenticar `rota50ia`, a tela do Google mostrada por Edilson pediu permissões amplas, inclusive leitura e exclusão permanente de mensagens. A orientação foi interromper essa autorização e preparar uma credencial separada com o mínimo necessário. A versão atual do código público do n8n inclui opção **Custom Scopes** para a credencial Gmail, mas Edilson informou que ela não apareceu em sua instalação. Interromper uma nova autorização não comprova revogação de permissões eventualmente concedidas no passado.

Como a opção de personalizar escopos não apareceu na credencial Gmail da instalação, foi configurada uma credencial **OAuth2 API** genérica com `gmail.send` e um cliente OAuth Web separado no Google Cloud. Edilson confirmou a autorização após a tela do Google listar apenas o envio de e-mail. Foi preparado um [fluxo de teste manual](../integracoes/n8n/README.md) para enviar exclusivamente à própria caixa. Edilson informou que a mensagem de teste chegou. A conexão da plataforma e o uso em produção permanecem pendentes.

Próximo passo de integração real: definir onde o aplicativo funcional será hospedado e preparar um canal autenticado entre ele e o n8n, com proteção contra chamadas indevidas, repetição e registro de códigos ou dados sensíveis. A plataforma deverá manter a confirmação e a decisão humana sob seu próprio controle, tratando falhas ou atrasos de envio sem liberar acesso. A prova local e o fluxo manual de teste não constituem esse canal.

O Google [informa limites de envio para contas Gmail](https://support.google.com/mail/answer/22839?hl=pt-BR). Antes de usar em operação, verificar volume, entrega e alternativa para falhas. Não foi enviado nenhum e-mail e nenhuma conta Google foi conectada pela plataforma.
