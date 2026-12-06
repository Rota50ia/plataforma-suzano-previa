# Ensaio manual de envio pelo Gmail

O arquivo `teste-gmail-manual.json` é um fluxo de teste para importar no n8n atual. Ele está inativo e só possui gatilho manual. Não contém credenciais, códigos de confirmação ou dados de alunos. Cada execução bem-sucedida envia uma mensagem de teste real de `suzanoexpresspandeiro@gmail.com` para essa mesma caixa.

1. No n8n, crie um fluxo e importe o arquivo JSON pelo menu de opções. Verifique o destinatário no nó **Preparar mensagem de teste**.
2. No nó **Enviar somente para a caixa da Suzano**, escolha a credencial **OAuth2 API** criada para envio. O arquivo não inclui credencial vinculada.
3. Confira que o método é `POST`, o endereço termina em `/users/me/messages/send` e o corpo contém apenas a mensagem de teste.
4. Execute manualmente apenas quando estiver pronto para enviar uma mensagem para a própria caixa. Verifique a caixa de entrada e o resultado no n8n.

O fluxo não cria nem confirma contas, não consulta a Eduzz e não deve ser acionado pela plataforma. A integração com códigos reais de acesso, a verificação de entrega, a proteção de dados e a operação de produção ainda precisam ser desenvolvidas.

Edilson informou que a mensagem de teste chegou à caixa da Suzano após o procedimento manual. Essa confirmação não demonstra o envio de códigos reais nem a integração com a plataforma.

O formato da mensagem e o endpoint seguem a [documentação da API Gmail](https://developers.google.com/workspace/gmail/api/guides/sending). Em OAuth externo no modo de teste, o n8n documenta que tokens podem expirar em sete dias, exigindo reconexão; veja a [documentação do n8n](https://docs.n8n.io/integrations/builtin/credentials/google/oauth-single-service/).
