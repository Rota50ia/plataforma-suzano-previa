# Suzano Express — prévia visual privada

> **Plano mestre atualizado em 08/12/2026:** consulte o [plano de abertura e acompanhamento](https://github.com/Rota50ia/suzano-bot-2.0/blob/main/DOCUMENTACAO/PLANO-OPERACIONAL-2027/PLANO-MESTRE-OPERACIONAL-2027.md) no repositório privado SuzanoBot. A aplicação local e os ensaios descritos abaixo ainda não constituem operação para alunos reais.

> **Próxima sessão:** comece pelo [handoff mais recente sobre limite do receptor](HANDOFF-LIMITE-RECEPTOR-2026-12-08.md), complementado pelo [registro anterior de 8/12](HANDOFF-RETOMADA-2026-12-08.md), pelo [registro de 7/12](HANDOFF-PROXIMA-SESSAO-2026-12-07.md), pelo [handoff geral](HANDOFF-GERAL-RETOMADA-2026-12-06.md) e pelo [handoff técnico de acesso e progresso](HANDOFF-PROXIMA-SESSAO-2026-12-06.md). O [handoff de 28/11](HANDOFF-PROXIMA-SESSAO-2026-11-28.md) e os [resultados da triagem automática](DOCUMENTACAO/REVISAO-AUTOMATICA-2026-11-28/ACOMPANHAMENTO.md) preservam o histórico. A triagem não equivale à aprovação integral do conteúdo, do áudio ou dos direitos.

Prévia estática para revisão da interface da plataforma. O conteúdo está em `site/`.

Leia [as instruções para o cPanel](LEIA-ME-CPANEL.md) antes de disponibilizar a prévia. A pasta de hospedagem deve estar protegida por senha e acessível por HTTPS antes de receber os arquivos. O repositório deve permanecer privado.

Este projeto é uma demonstração visual: acesso de alunos, progresso real, compras, SuzanoBot, suporte e integrações ainda estão em preparação. A navegação local cobre os 55 itens; as referências dos 54 vídeos dependem das permissões do Vimeo no domínio escolhido, e a apostila está em preparação. Não use esta prévia para atender alunos.

Consulte a [documentação da navegação](DOCUMENTACAO/NAVEGACAO-AULAS.md) para ver o funcionamento, os arquivos e os limites da prévia, e a [paleta de cores](DOCUMENTACAO/PALETA-CORES.md) para as decisões visuais.

Uma [prova local de acesso e progresso](prova-acesso-progresso/README.md) usa contas fictícias e o catálogo da prévia. Ela é independente do site estático e não deve ser enviada ao cPanel nem usada com alunos reais.

Há também uma [aplicação Django em preparação local](plataforma-app/README.md), com sessões e progresso para contas fictícias. A confirmação real de e-mail e a integração com Eduzz/n8n ainda não estão ligadas à jornada; esta aplicação não está pronta para implantação ou uso com alunos.

As provas locais anteriores de acesso e progresso estavam no repositório separado `Rota50ia/suzano-bot-2.0`, que não é sincronizado com esta prévia. A prova aqui descrita foi desenvolvida separadamente. Os áudios e as transcrições dos vídeos permanecem apenas no ambiente local de revisão e não integram este repositório.
