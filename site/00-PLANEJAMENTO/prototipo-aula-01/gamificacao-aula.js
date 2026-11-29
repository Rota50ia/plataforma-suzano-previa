(() => {
  if (document.documentElement.dataset.numeroAula && document.documentElement.dataset.numeroAula !== '1') return;
  const context = document.querySelector('.maincol > .context');
  if (!context) return;
  const check = '<svg viewBox="0 0 14 14" aria-hidden="true"><path d="M2 7.5l3 3 7-7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  const card = document.createElement('section');
  card.className = 'pratica-preview';
  card.setAttribute('aria-labelledby', 'pratica-heading');
  card.innerHTML = `<div class="pratica-idle"><h2 id="pratica-heading">Tocou depois de assistir?</h2><p>Pegue o pandeiro, toque o exercício e registre aqui.</p></div><button class="pratica-action pratica-start" type="button"><img class="pratica-icon" src="assets/pandeiro.svg" alt="">Pratiquei</button><p class="pratica-points">Sua primeira prática vale 20 XP.</p><div class="pratica-asked" hidden><div class="pratica-state" role="status">${check} Praticado hoje · +20 XP</div><h2>Boa! Como foi?</h2><div class="pratica-options"><button class="pratica-option" type="button" data-answer="consegui">Consegui</button><button class="pratica-option" type="button" data-answer="rever" aria-pressed="false">Preciso rever</button><button class="pratica-option" type="button" data-answer="travei" aria-pressed="false">Travei</button></div><div class="pratica-guidance" hidden></div><div class="pratica-footer"><button class="pratica-secondary pratica-next" type="button">Pular</button><button class="pratica-secondary pratica-reset" type="button">Simular novamente</button></div></div><p class="pratica-demo">Prévia interativa: progresso e XP são exemplos e não são salvos.</p>`;
  context.insertAdjacentElement('afterend', card);
  const idle=card.querySelector('.pratica-idle'), start=card.querySelector('.pratica-start'), points=card.querySelector('.pratica-points'), asked=card.querySelector('.pratica-asked'), guidance=card.querySelector('.pratica-guidance'), next=card.querySelector('.pratica-next');
  const modal=document.createElement('dialog');
  modal.className='pratica-conquista';
  modal.setAttribute('aria-labelledby','conquista-titulo');
  modal.innerHTML=`<div class="conquista-content"><div class="conquista-celebracao"><img src="assets/conquista-primeira-pratica.png" alt=""><h2 id="conquista-titulo" class="conquista-titulo-acessivel" tabindex="-1">Conquista desbloqueada: Primeira prática</h2></div><div class="conquista-detalhes"><p>Você tocou. É assim que tudo começa.</p><div class="conquista-recompensas"><div class="conquista-xp"><strong>+20 XP</strong><span>Total: 20 XP</span></div><div class="conquista-extra"><svg width="36" height="36" viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="20" fill="none" stroke="#e4c862" stroke-width="4" stroke-dasharray="7 3.6"/><text x="24" y="30" text-anchor="middle" font-size="17" font-weight="700" fill="#e4c862" font-family="Georgia,serif">7</text></svg><div><span>Também</span><strong>Os 7 sons</strong></div></div></div><div class="conquista-progress"><div class="conquista-progress-label"><span>Próximo: Exercício 2 · Sons médios</span><strong>1 de 5</strong></div><div class="conquista-track" role="progressbar" aria-label="Exercícios iniciais praticados, exemplo" aria-valuenow="1" aria-valuemin="0" aria-valuemax="5"><span></span></div></div><div class="conquista-acoes"><button class="pratica-action conquista-continue" type="button">Continuar</button><a class="conquista-collection" href="../prototipo-colecao/index.html">Ver minha coleção</a><span class="pratica-demo">Prévia: conquistas e pontos ilustrativos.</span></div></div></div>`;
  document.body.append(modal);
  let conquestOpener;
  const showConquest=(event)=>{if(!modal.open){conquestOpener=event.currentTarget;modal.showModal();modal.querySelector('#conquista-titulo').focus();}};
  const reset=()=>{idle.hidden=false;start.hidden=false;points.hidden=false;asked.hidden=true;guidance.hidden=true;guidance.textContent='';next.textContent='Pular';card.querySelectorAll('[aria-pressed]').forEach(el=>el.setAttribute('aria-pressed','false'));start.focus();};
  start.addEventListener('click',()=>{idle.hidden=true;start.hidden=true;points.hidden=true;asked.hidden=false;asked.querySelector('[data-answer="consegui"]').focus();});
  card.querySelectorAll('.pratica-option').forEach(button=>button.addEventListener('click',()=>{
    const answer=button.dataset.answer;
    if(answer==='consegui'){showConquest({currentTarget:button});return;}
    card.querySelectorAll('[aria-pressed]').forEach(el=>el.setAttribute('aria-pressed',String(el===button)));
    guidance.hidden=false;next.textContent='Ver conquista';
    if(answer==='rever') guidance.innerHTML='Tudo bem rever. Você pode assistir novamente ou <a href="#apoio">ver o apoio do Felipe</a>.';
    if(answer==='travei') {
      guidance.innerHTML='Travar faz parte. <button type="button" class="pratica-open-bot">Falar com o SuzanoBoT</button>';
      guidance.querySelector('.pratica-open-bot').addEventListener('click',()=>document.querySelector('.suzanobot-link')?.click());
    }
  }));
  next.addEventListener('click',showConquest);
  card.querySelector('.pratica-reset').addEventListener('click',reset);
  modal.querySelector('.conquista-continue').addEventListener('click',()=>{ window.location.href='../prototipo-curso/index.html#exercicio-2'; });
  modal.addEventListener('close',()=>conquestOpener?.focus());
})();
