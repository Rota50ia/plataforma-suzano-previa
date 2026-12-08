# Estrutura proposta — Suzano Express 2.0

Registro de trabalho: 7 de dezembro de 2026. Proposta para orientar o desenvolvimento; não representa serviços novos instalados nem decisões finais sobre tecnologia ou publicação.

## Objetivo

Construir a área do aluno com uma experiência clara para iniciantes: entrar com segurança, encontrar o curso e a próxima aula, assistir ao conteúdo autorizado e registrar a própria prática. A plataforma deve preservar a alternativa de acesso no Nutror e permitir uma abertura gradual.

## Distribuição sugerida

```text
Aluno e equipe
      |
      v
Aplicação da plataforma, na VPS Hostinger
  interface + servidor + banco da plataforma
      |                     |
      |                     +-- n8n: envio e automações autorizadas
      +-- Eduzz: conferência de compra, com revisão humana
      +-- Vimeo: vídeos conforme permissões e direitos

HostGator: serviços e páginas existentes
Nutror: acesso original preservado durante a transição
SuzanoBot: serviço existente, integração em etapa futura
```

A VPS KVM 2 apresenta margem nas medições observadas, mas sua capacidade para uso real ainda depende de testes, espaço disponível e consumo dos serviços existentes. O banco da plataforma deve ser isolado do banco de conhecimento do SuzanoBot, com acesso e backups próprios. A tecnologia e a configuração do banco ainda precisam ser escolhidas e validadas.

O endereço `suzano2.suzanoexpress.com.br` foi indicado para a plataforma e já foi usado pela prévia. A construção e os testes devem ocorrer em ambiente separado. Conferir o destino e o DNS atuais antes de decidir qualquer mudança; não substituir a prévia nem publicar sem instrução apropriada.

## Partes da plataforma

1. **Acesso e contas:** entrada segura, recuperação de conta e sessões individuais; confirmação do e-mail de compra e apoio humano quando necessário.
2. **Conferência e liberação:** registrar identidade, vínculo com o aluno e direito ao curso; revisão humana para todos os pedidos do primeiro grupo. Registrar a liberação individual por dois anos, sem renovação automática. Reembolso, exceções, horário, fuso e 29 de fevereiro ainda precisam de política final.
3. **Curso e aulas:** catálogo do Iniciante com os 54 vídeos e a apostila prevista, esta última indisponível até conferência de versão e direitos. Reprodução e permissões precisam ser validadas no ambiente definitivo.
4. **Progresso:** última aula aberta e prática voluntária por aluno; primeira prática por aula elegível vale 20 XP, sem pontuação repetida. Histórico declarado não gera XP. Metas e lembretes são opcionais.
5. **Administração e suporte:** painel restrito para conferência, liberações e acompanhamento de falhas; ações relevantes registradas para auditoria. O processo real de atendimento ainda precisa ser definido.
6. **Integrações:** a aplicação conversa com Eduzz e n8n por canais apropriados e protegidos. A prova pontual da Eduzz e o e-mail manual do n8n ainda não são integração real. Não liberar acesso automaticamente apenas por uma compra encontrada.

## Ponto de partida existente

- `site/` contém a prévia visual, sem contas ou progresso reais.
- `prova-acesso-progresso/` contém uma simulação local com contas e confirmação fictícias. Suas regras e testes podem orientar a nova aplicação, mas o servidor de prova e a seleção de conta não são autenticação nem estão prontos para publicação.
- O serviço SuzanoBot já existente não será alterado nesta etapa. Uma integração posterior deverá passar pelo servidor da plataforma e ser testada separadamente.

## Sequência de trabalho proposta

1. Definir a estrutura do aplicativo e do banco, preservando os serviços existentes e as regras acima.
2. Construir localmente uma primeira jornada integrada com dados fictícios: acesso, curso, aula, prática e retomada.
3. Acrescentar conferência administrativa e as integrações, começando com serviços simulados e testes controlados.
4. Preparar um ambiente de teste isolado na VPS, após verificar recursos, backups e configuração. Não transferir dados reais nessa etapa.
5. Validar autenticação, isolamento, recuperação, backup e restauração, direitos, operação e experiência antes de uma abertura gradual.

Essas etapas não autorizam alterações na VPS, nos domínios, nos serviços existentes ou no acesso de alunos. As decisões de linguagem, framework, implantação e banco de dados permanecem abertas.
