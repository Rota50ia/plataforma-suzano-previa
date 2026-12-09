# Navegação das aulas na prévia

A prévia estática permite abrir os 55 itens pela lista do curso. Na página de cada item, o menu lateral apresenta os itens do módulo atual e um acesso à lista completa; há também links para o item anterior e o próximo. No celular, a navegação entre itens fica no conteúdo da página.

As 54 referências de vídeo estão no catálogo da prévia. A apostila é um conteúdo independente e aparece em preparação: não há arquivo disponível nesta demonstração. O Teoria GIG é um curso independente apresentado como bônus na oferta; seus exemplos de 1 a 11 estão agrupados em três vídeos, conforme a lista do Nutror.

## Arquivos

- `site/00-PLANEJAMENTO/catalogo-aulas-previa.js` reúne a ordem, os módulos, os títulos, as referências de vídeo e as descrições provisórias dos 55 itens.
- `site/00-PLANEJAMENTO/prototipo-curso/navegacao-curso.js` transforma os itens da lista do curso em links para a prévia de cada aula.
- `site/00-PLANEJAMENTO/prototipo-aula-01/navegacao-aulas.js` seleciona o item pelo parâmetro `aula`, preenche a página e monta o menu do módulo e a navegação anterior/próxima.
- `site/00-PLANEJAMENTO/prototipo-aula-01/navegacao-aulas.css` contém os ajustes visuais da navegação e do estado de material em preparação.

Exemplo: `prototipo-aula-01/index.html?aula=2` abre o segundo item. Sem o parâmetro, abre o primeiro. Números inválidos exibem uma mensagem de indisponibilidade e um link de retorno.

## Limites e conferências

- Os dados da prévia são uma cópia independente do catálogo da prova funcional em `SUZANOBOT-GITHUB/PILOTO-LOCAL/`; alterações em uma cópia não atualizam a outra automaticamente.
- As referências de vídeo, títulos e descrições continuam sujeitos à revisão audiovisual e pedagógica. Ter um link ou player na prévia não comprova reprodução no domínio definitivo, correspondência do conteúdo ou direitos.
- Prática e XP são demonstrações e não ficam salvos. Nos bônus não há marcação de prática nessa prévia. Contas, autorização e progresso reais ainda não foram implementados aqui.
- Na conferência local, foram verificados os 55 links, títulos, referências de player, menus por módulo, limites de navegação e um endereço inválido. Também foram testadas a navegação e a prática simulada em uma janela de 390 px. Os vídeos foram bloqueados nesse teste de navegação; ele não comprova reprodução ou qualidade audiovisual.

## Aplicação local com conta fictícia

Quando a prévia é aberta pela aplicação Django local, a tela de curso mostra a contagem de aulas abertas e praticadas da conta e o botão de retomada aponta para a última aula aberta. A barra percentual e a seleção ilustrativa de aula são ocultadas nesse contexto, pois não representam o progresso salvo. A prévia estática continua sem persistência.

Se falhar o registro de abertura de uma aula na aplicação local, a tela oferece **Tentar novamente**. A prática permanece bloqueada até a abertura ser registrada. Esses comportamentos foram verificados por simulações locais; não comprovam o funcionamento em navegador, produção ou dispositivos reais. A reprodução dos vídeos continua sujeita às permissões do Vimeo.
