(() => {
  'use strict';
  // A prévia lembra os avisos somente na aba atual. Não representa preferência de conta.
  const fechadoNestaPagina = new Set();
  const marcados = new WeakSet();
  const avisos = [];
  let aberto = null;
  const prefixo = 'suzano-previa-dica-v1-';
  function jaFechou(id) {
    try { return sessionStorage.getItem(prefixo + id) === '1'; }
    catch (_) { return fechadoNestaPagina.has(id); }
  }
  function guardarFechamento(id) {
    fechadoNestaPagina.add(id);
    try { sessionStorage.setItem(prefixo + id, '1'); } catch (_) { /* A dica funciona sem armazenamento. */ }
  }
  function novidades(classe) {
    const bloco = document.createElement('details');
    bloco.className = 'novidades ' + classe;
    const resumo = document.createElement('summary');
    resumo.textContent = 'Conhecer as novidades';
    const conteudo = document.createElement('div');
    conteudo.className = 'novidades-conteudo';
    const intro = document.createElement('p');
    intro.textContent = 'Explore no seu ritmo. Você pode voltar a estas orientações quando quiser.';
    const lista = document.createElement('ul');
    [
      ['Escolha por onde continuar.', ' Se já estudou, conte onde parou ou escolha uma aula.'],
      ['Registre sua prática.', ' Use o botão “Pratiquei” quando quiser marcar seu avanço.'],
      ['Encontre ajuda.', ' O SuzanoBoT e o suporte estão sendo preparados para acompanhar seus estudos.']
    ].forEach(([titulo, texto]) => {
      const item = document.createElement('li');
      const forte = document.createElement('strong'); forte.textContent = titulo;
      item.append(forte, document.createTextNode(texto)); lista.append(item);
    });
    conteudo.append(intro, lista); bloco.append(resumo, conteudo);
    return bloco;
  }
  const intro = document.querySelector('.main > .intro');
  if (intro) intro.insertAdjacentElement('afterend', novidades('novidades-boas-vindas'));
  const boasVindas = document.querySelector('.workspace > .welcome');
  if (boasVindas) boasVindas.append(novidades('novidades-inicio'));

  function visivel(elemento) {
    if (!elemento.isConnected || elemento.hidden || !elemento.getClientRects().length) return false;
    const r = elemento.getBoundingClientRect();
    return r.bottom > 0 && r.top < window.innerHeight && r.right > 0 && r.left < window.innerWidth;
  }
  function mostrarProximo() {
    const proximo = avisos.find(a => !jaFechou(a.id) && a.caixa.isConnected && visivel(a.alvo));
    if (aberto === proximo && aberto?.caixa.isConnected && !aberto.caixa.hidden) return;
    if (aberto?.caixa.isConnected) aberto.caixa.hidden = true;
    aberto = null;
    if (proximo) { proximo.caixa.hidden = false; aberto = proximo; }
  }
  function adicionar(id, alvo, local, texto) {
    if (!alvo || !local || marcados.has(local) || jaFechou(id)) return;
    marcados.add(local);
    const caixa = document.createElement('aside');
    caixa.className = 'dica-contextual'; caixa.hidden = true;
    caixa.setAttribute('aria-label', 'Dica sobre ' + id);
    const mensagem = document.createElement('p'); mensagem.textContent = texto;
    const fechar = document.createElement('button'); fechar.type = 'button'; fechar.textContent = '×';
    fechar.setAttribute('aria-label', 'Fechar dica sobre ' + id);
    fechar.addEventListener('click', () => {
      guardarFechamento(id); caixa.hidden = true; aberto = null;
      if (typeof alvo.focus === 'function') {
        if (!alvo.matches('a, button, summary, input, select, textarea, [tabindex]')) alvo.setAttribute('tabindex', '-1');
        alvo.focus({preventScroll: true});
      }
      mostrarProximo();
    });
    caixa.append(mensagem, fechar); local.insertAdjacentElement('afterend', caixa);
    avisos.push({id, alvo, caixa});
    const ordem = {'prática': 0, 'ajuda': 1, 'coleção': 2};
    avisos.sort((a, b) => ordem[a.id] - ordem[b.id]);
    if (id === 'prática' || id === 'ajuda') alvo.addEventListener('click', () => {
      guardarFechamento(id); caixa.hidden = true;
      if (aberto?.caixa === caixa) aberto = null;
      mostrarProximo();
    }, {once: true});
  }
  function descobrir() {
    const pratica = document.querySelector('.pratica-start:not([hidden]), .botao-pratiquei');
    adicionar('prática', pratica, pratica, 'Quando praticar, toque em “Pratiquei” para registrar seu avanço.');
    const colecao = document.querySelector('.colecao-intro');
    adicionar('coleção', colecao, colecao, 'Aqui você acompanha os marcos da sua jornada.');
    mostrarProximo();
  }
  const observador = new MutationObserver(descobrir);
  observador.observe(document.body, {childList: true, subtree: true});
  window.addEventListener('scroll', mostrarProximo, {passive: true});
  window.addEventListener('resize', mostrarProximo, {passive: true});
  descobrir();
})();
