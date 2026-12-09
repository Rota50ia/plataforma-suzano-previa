/* Integração da prévia à aplicação local; a prévia estática permanece independente. */
(() => {
  const aviso = document.createElement('div');
  aviso.style.cssText = 'padding:10px 18px;background:#fff0d7;color:#242424;font:14px/1.4 system-ui;text-align:center';
  aviso.textContent = 'Demonstração local com contas fictícias · ';
  const trocar = document.createElement('a');
  trocar.href = '/';
  trocar.textContent = 'Voltar à conta de teste';
  aviso.append(trocar);
  document.body.prepend(aviso);

  const request = async (acao, aula) => {
    const csrf = document.cookie.split('; ').find(item => item.startsWith('csrftoken='))?.split('=')[1];
    const opts = acao ? {method: 'POST', headers: {'Content-Type': 'application/x-www-form-urlencoded', 'X-CSRFToken': csrf || ''},
      body: new URLSearchParams({acao, aula: String(aula)})} : {};
    const resposta = await fetch('/api/progresso/', opts);
    const dados = await resposta.json();
    if (!resposta.ok) throw new Error(dados.erro || 'Não foi possível consultar o progresso.');
    return dados;
  };
  const inicio = location.pathname.includes('/prototipo-inicio/');
  const aulaPagina = location.pathname.includes('/prototipo-aula-01/');
  const curso = location.pathname.includes('/prototipo-curso/');

  if (inicio) {
    const resume = document.querySelector('.resume');
    const progresso = document.querySelector('.progresso-card');
    resume.hidden = true;
    progresso.hidden = true;
    request().then(dados => {
      document.querySelector('.welcome h1').textContent = `Olá, ${dados.nome}.`;
      const item = dados.ultima_aula;
      resume.querySelector('h3').textContent = item ? item.titulo : 'Comece pelo Exercício 1';
      resume.querySelector('.lesson').textContent = item ? `Última aula aberta · ${item.modulo}` : 'Sua primeira aula está esperando.';
      resume.querySelector('.resume-progress').remove();
      resume.querySelector('.button').href = `../prototipo-aula-01/index.html?aula=${item ? item.ordem : 1}`;
      resume.querySelector('.resume-note').textContent = 'Última aula aberta nesta demonstração local.';
      progresso.querySelector('.progresso-xp').textContent = `${dados.xp} XP`;
      progresso.querySelector('.progresso-marco').remove();
      progresso.querySelector('.caminho-mensagem').textContent = `${dados.praticadas.length} aula(s) com prática registrada · ${dados.abertas.length} aula(s) abertas.`;
      progresso.querySelector('.progresso-colecao').remove();
      progresso.querySelector('.progresso-exemplo').textContent = 'Progresso fictício salvo neste computador.';
      resume.hidden = false;
      progresso.hidden = false;
    }).catch(() => { aviso.append(' Não foi possível carregar o progresso. Volte e escolha a conta novamente.'); });
  }

  if (curso) {
    const nota = document.querySelector('.note');
    if (nota) nota.textContent = 'Demonstração local: as aulas abertas e as práticas ficam salvas para a conta fictícia selecionada.';
    const percurso = document.querySelector('.course-progress');
    if (percurso) percurso.hidden = true;
    const legenda = document.querySelector('.lesson-legend');
    if (legenda) legenda.hidden = true;
    document.querySelectorAll('.modules .lesson.current').forEach(item => {
      item.classList.remove('current');
      const descricao = item.querySelector('small');
      if (descricao && descricao.textContent.includes('exemplo')) descricao.remove();
    });
    request().then(dados => {
      if (!percurso) return;
      const contagem = percurso.querySelector('.progress-caption span:last-child');
      const barra = percurso.querySelector('.progress-track');
      const detalhe = percurso.querySelector('.progress-info small');
      const continuar = percurso.querySelector('.progress-button');
      if (contagem) contagem.textContent = `${dados.praticadas.length} aula(s) praticada(s)`;
      if (barra) barra.remove();
      if (detalhe) detalhe.textContent = `${dados.abertas.length} aula(s) aberta(s) nesta conta.`;
      if (continuar) continuar.href = `../prototipo-aula-01/index.html?aula=${dados.ultima_aula ? dados.ultima_aula.ordem : 1}`;
      percurso.hidden = false;
    }).catch(() => { aviso.append(' Não foi possível carregar o progresso. Volte e escolha a conta novamente.'); });
  }

  if (aulaPagina) {
    const numero = Number(document.documentElement.dataset.numeroAula);
    const item = window.SUZANO_CATALOGO_PREVIA?.find(a => a.ordem === numero);
    document.querySelectorAll('.pratica-preview').forEach(card => card.remove());
    if (!item || !item.player) return;
    const contexto = document.querySelector('.maincol > .context');
    const card = document.createElement('section');
    card.className = 'pratica-preview';
    const titulo = document.createElement('h2');
    titulo.textContent = item.praticavel ? 'Tocou depois de assistir?' : 'Seu progresso';
    const status = document.createElement('p');
    status.setAttribute('role', 'status');
    status.textContent = 'Salvando abertura da aula…';
    card.append(titulo, status);
    if (contexto) contexto.insertAdjacentElement('afterend', card);
    else document.querySelector('.lesson-primary')?.insertAdjacentElement('afterend', card);
    const botao = document.createElement('button');
    botao.className = 'pratica-action';
    botao.type = 'button';
    botao.textContent = 'Pratiquei';
    botao.disabled = true;
    if (item.praticavel) card.append(botao);
    const tentarNovamente = document.createElement('button');
    tentarNovamente.type = 'button';
    tentarNovamente.className = 'pratica-action';
    tentarNovamente.textContent = 'Tentar novamente';
    tentarNovamente.hidden = true;
    card.append(tentarNovamente);
    const atualizar = dados => {
      const praticada = dados.praticadas.includes(numero);
      status.textContent = praticada ? `Prática registrada · ${dados.xp} XP no total.` : 'Aula aberta. Sua primeira prática vale 20 XP.';
      if (!item.praticavel) status.textContent = 'Abertura da aula salva nesta demonstração.';
      botao.disabled = praticada;
      botao.textContent = praticada ? 'Prática já registrada' : 'Pratiquei';
    };
    const salvarAbertura = async () => {
      tentarNovamente.hidden = true;
      tentarNovamente.disabled = true;
      botao.disabled = true;
      status.textContent = 'Salvando abertura da aula…';
      try {
        atualizar(await request('abrir', numero));
      } catch (_) {
        status.textContent = 'Não foi possível salvar a abertura da aula. Tente novamente.';
        tentarNovamente.hidden = false;
      } finally {
        tentarNovamente.disabled = false;
      }
    };
    tentarNovamente.addEventListener('click', salvarAbertura);
    salvarAbertura();
    botao.addEventListener('click', async () => {
      botao.disabled = true;
      try { atualizar(await request('praticar', numero)); }
      catch (_) { status.textContent = 'Não foi possível salvar a prática. Tente novamente.'; botao.disabled = false; }
    });
  }
})();
