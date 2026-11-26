(() => {
  document.querySelectorAll('.suzanobot-link, .assistant-shortcut summary').forEach(el => {
    el.addEventListener('click', event => {
      event.preventDefault();
      alert('O SuzanoBot e o suporte estão em preparação nesta prévia.');
    });
  });
})();
