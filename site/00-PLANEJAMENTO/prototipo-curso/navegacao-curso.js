(() => {
  const catalogo = window.SUZANO_CATALOGO_PREVIA;
  const itens = [...document.querySelectorAll('.modules .lesson-list > li > .lesson')];
  const nota = document.querySelector('.workspace .note');
  if (!Array.isArray(catalogo) || catalogo.length !== 55 || itens.length !== catalogo.length) {
    if (nota) nota.textContent = 'Não foi possível carregar a lista completa nesta prévia. Atualize a página e tente novamente.';
    return;
  }

  itens.forEach((item, indice) => {
    const aula = catalogo[indice];
    const link = item.tagName === 'A' ? item : document.createElement('a');
    if (link !== item) {
      link.className = item.className;
      link.append(...item.childNodes);
      item.replaceWith(link);
    }
    link.href = `../prototipo-aula-01/index.html?aula=${aula.ordem}`;
    const aviso = link.querySelector('small');
    if (aviso && indice > 0 && aviso.textContent.includes('ainda não disponível')) aviso.remove();
  });
  if (nota) nota.textContent = 'Prévia de navegação com 55 itens. Os títulos e conteúdos ainda serão conferidos; progresso e escolhas não são salvos.';
})();
