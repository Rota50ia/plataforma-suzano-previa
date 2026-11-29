# Handoff — Plataforma Suzano Express

**Registro:** 28 de novembro de 2026, após a triagem automática dos vídeos.

> **Correção posterior de Edilson:** Teoria GIG, apostila e Iniciante são conteúdos independentes. Os exemplos do Teoria GIG vão de 1 a 11, sem a divisão 9A/9B antes presumida. A lista no Nutror agrupa os exemplos nos vídeos 1 a 4, 5 a 8 e 9 a 11. A revisão audiovisual continua pendente; não procurar partes 9A ou 9B.

> **Continuidade:** a tela de boas-vindas desta prévia oferece “Sem meta por enquanto”. É uma demonstração estática: nenhuma escolha é salva. A prova funcional separada no repositório `suzano-bot-2.0` também passou a aceitar a ausência de meta e recebeu uma opção manual para tentar carregar vídeos novamente ou acessar o Nutror. As duas cópias continuam independentes; a publicação no cPanel é uma operação separada da atualização deste Git.

> **Lembrete para quando configurar o SuzanoBot:** quando o acesso gratuito vencer após dois anos, encaminhar ao suporte pelo WhatsApp uma solicitação para avaliar nova liberação. A prova separada já identifica vencimentos fictícios e simula o aviso no terminal, sem renovar. Ainda faltam a aplicação de produção, o agendamento permanente e a ligação real ao WhatsApp. Ver `SUZANOBOT-GITHUB/ACESSO-LOCAL/LEIA-ME.md` e `SUZANOBOT-GITHUB/BASE-SUZANOBOT/SUPORTE-ALUNO-N8N.md` na pasta irmã; a prévia estática não executa essa automação.

> **Visual das páginas aprovado por Edilson em 28/11:** manter a carinha laranja enviada por ele em início, curso e aula e usar `#FF9628` nas letras do nome SuzanoBot, preservando o desenho original da marca. Posteriormente Edilson pediu o mesmo desenho da aula em todas as páginas. A escolha é para as páginas da prévia, não para alterar a identidade do bot em outros contextos. O envio ao GitHub não significa publicação no cPanel.

> **Paleta:** Edilson incluiu o laranja `#FF9628`; ver [paleta de cores](DOCUMENTACAO/PALETA-CORES.md). O uso visual aprovado é o nome do SuzanoBot nas páginas da prévia.

> **Menu da aula:** o item “Ajuda” foi restaurado no menu lateral e aponta para o espaço do SuzanoBot. Nesta prévia estática o bot e o suporte continuam em preparação. Na prova funcional separada passaram, posteriormente, 57 testes de acesso e 17 testes do piloto; isso não demonstra operação real.

> **Padronização posterior:** a pedido de Edilson, início, curso e aula usam o mesmo desenho `› SuzanoBot_` da página da aula nos cabeçalhos e cards de ajuda, mantendo o laranja aprovado. A publicação no cPanel é uma operação separada do envio ao GitHub.

> **Navegação das aulas:** a pedido de Edilson, a prévia estática abre os 55 itens pelo curso, com menu lateral clicável para o módulo atual, acesso à lista completa e links de aula anterior e próxima. Os 54 vídeos usam as referências provisórias do catálogo; o item 54 informa que a apostila está em preparação. A prática e os pontos são demonstrações sem persistência. A reprodução dos vídeos no endereço publicado e o conteúdo continuam sujeitos às conferências registradas. Consulte a [documentação da navegação](DOCUMENTACAO/NAVEGACAO-AULAS.md).

## Repositórios e cópias

- Este repositório é `Rota50ia/plataforma-suzano-previa`: contém a prévia estática em `site/` e sua documentação. A prévia não é uma plataforma funcional de alunos. O conteúdo de `DOCUMENTACAO/` não deve ser copiado para a pasta pública de hospedagem.
- `SUZANOBOT-GITHUB` é outro repositório, `Rota50ia/suzano-bot-2.0`, com alterações preexistentes e arquivos ainda não rastreados. Nele ficam as provas locais `ACESSO-LOCAL/` e `PILOTO-LOCAL/`; não estão incluídas neste repositório. Consulte seu estado no Git antes de alterá-las. As cópias e prévias não são sincronizadas automaticamente.
- A pasta principal local `PLATAFORMA 2027 SUZANO` não é, ela própria, um repositório Git. Seus materiais completos de revisão permanecem no Mac; este repositório guarda um resumo documental sem áudios ou transcrições.

## Estado atual

- O endereço `https://suzano2.suzanoexpress.com.br/` é uma prévia, não uma plataforma pronta para alunos reais.
- O catálogo do Iniciante tem 55 itens: 54 vídeos e uma apostila. Os 54 vídeos iniciaram em teste silenciado no domínio HTTPS em 28/11; os 54 IDs foram comparados com os players correspondentes no Nutror em duas datas. Isso não equivale à revisão de conteúdo ou direitos.
- A triagem local extraiu os áudios dos 54 vídeos com duração compatível com a dos players, mediu níveis e processou reconhecimento automático de fala. Em oito vídeos não foi detectada fala, o que não caracteriza defeito. Há erros nas transcrições, inclusive repetições suspeitas na entrevista. Não usá-las como legendas aprovadas.
- Os [resultados e limites](DOCUMENTACAO/REVISAO-AUTOMATICA-2026-11-28/ACOMPANHAMENTO.md), a [planilha técnica](DOCUMENTACAO/REVISAO-AUTOMATICA-2026-11-28/acompanhamento.csv) e as [observações por aula](DOCUMENTACAO/REVISAO-AUTOMATICA-2026-11-28/OBSERVACOES-INICIAIS.md) estão neste repositório. No Mac, a pasta `PLATAFORMA 2027 SUZANO/00-PLANEJAMENTO/REVISAO-AUTOMATICA-2026-11-28/` contém também áudios, transcrições, quadros, scripts e a triagem integral. Esse material bruto não foi incluído no Git.
- Pontos inconclusivos: o complemento “sons médios” no título da aula 2 e a correspondência musical entre exemplos, explicações e câmeras lentas. Nenhum deles foi declarado erro. A hipótese de partes 9A/9B foi descartada pelo esclarecimento posterior de Edilson. Outros detalhes estão nas observações.
- Os vídeos de apoio de Felipe ainda não foram gravados. Manter o espaço provisório aprovado como no Exercício 1 e avançar nas frentes independentes; o tratamento dos bônus segue em aberto. Uma apostila de 13 páginas é candidata, mas versão, correspondência e direitos não foram aprovados. A cópia personalizada do Nutror não deve ser distribuída como está.

## Jornada e regras

- A prova local Django integra acesso fictício, boas-vindas, 55 itens, retomada e prática; há painel fictício de revisão com histórico que não publica conteúdo. O piloto local separado também usa contas fictícias. Os dois não demonstram segurança ou operação de produção. Bancos em `/private/tmp` podem ser removidos pelo sistema.
- Em 28/11, passaram **49 testes** da prova de acesso e **16 testes** do piloto local. Esses testes foram executados nas cópias de `SUZANOBOT-GITHUB`; não transformam essas provas em produção nem confirmam uma instalação remota.
- A primeira abertura deve incluir gamificação, SuzanoBot, bônus e Nutror como alternativa, além de acesso, aulas, progresso, suporte, segurança e operação. Será gradual, começando por um grupo pequeno ainda a definir.
- Alunos elegíveis receberão dois anos gratuitos contados da liberação individual: matrícula ativa ou compra do Iniciante na lista, inclusive com matrícula expirada, sujeita à conferência de identidade, vínculo e direito. Comprador e aluno podem ser pessoas diferentes. Condições posteriores permanecem em aberto; preservar o acesso original no Nutror.
- “Pratiquei” é voluntário, sem tempo mínimo de vídeo. A primeira prática por aula elegível vale 20 XP; repetições não somam novamente e histórico apenas declarado não gera XP. A meta semanal e os lembretes são opcionais.
- O fluxo de WhatsApp para revisar acessos é uma simulação local; não comprova troca real de mensagens, autenticação do responsável ou consulta real de compra. Não enviar mensagens, conceder acesso real ou alterar automações sem instrução adequada.

## Próximas ações

1. Usar a triagem para avançar na análise da qualidade do som, das imagens, das relações entre versões musicais e das dúvidas de conteúdo. Não transformar ausência de fala, erros do reconhecedor ou diferenças de título em falha confirmada sem evidência.
2. Continuar o desenvolvimento da jornada integrada em ambiente apropriado e fictício, incluindo administração de conteúdo, estados indisponíveis, persistência e testes de acesso. O painel atual salva rascunhos locais e não publica no curso.
3. Avançar nas frentes obrigatórias do mapa local: direitos e acesso reais, gamificação, SuzanoBot, suporte, Nutror como alternativa, segurança, operação e piloto controlado. Não anunciar a plataforma como pronta.
4. Antes de operações no Git, confirmar qual dos dois repositórios é o alvo e consultar o estado remoto e local. Não copiar o assistente ativo do outro repositório para a prévia de cPanel sem revisar as diferenças: nesta prévia o assistente e o suporte permanecem como aviso de preparação.

## Retomada rápida

Leia este handoff, o [README](README.md), os registros da triagem e, no Mac, o mapa de pendências da pasta principal. Comece pela frente independente indicada por Edilson, preservando as alterações existentes e distinguindo testes locais de produção.
