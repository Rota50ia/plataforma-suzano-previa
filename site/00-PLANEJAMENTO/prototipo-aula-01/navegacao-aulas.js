(() => {
  const catalogo = window.SUZANO_CATALOGO_PREVIA;
  if (!Array.isArray(catalogo) || catalogo.length !== 55) return;

  const valor = new URLSearchParams(location.search).get('aula');
  const numero = valor === null ? 1 : (/^[1-9]\d?$/.test(valor) ? Number(valor) : 0);
  const aula = catalogo.find(item => item.ordem === numero);
  if (!aula) {
    document.title = 'Aula indisponível — Suzano Express';
    const conteudo = document.querySelector('.workspace');
    conteudo.replaceChildren();
    const aviso = document.createElement('p');
    aviso.setAttribute('role', 'alert');
    aviso.textContent = 'Esta aula não está disponível nesta prévia.';
    const retorno = document.createElement('a');
    retorno.href = '../prototipo-curso/index.html';
    retorno.textContent = 'Voltar à lista de aulas';
    conteudo.append(aviso, retorno);
    return;
  }

  document.documentElement.dataset.numeroAula = String(numero);
  const selecionar = seletor => document.querySelector(seletor);
  const escrever = (seletor, valor) => { const elemento = selecionar(seletor); if (elemento) elemento.textContent = valor; };
  const destino = n => `index.html?aula=${n}`;
  document.title = `${aula.titulo} — Suzano Express`;
  escrever('.crumb', `Curso Iniciante / ${aula.modulo} / Item ${aula.ordem_modulo}`);
  escrever('.head .eyebrow', `Curso Iniciante · Item ${String(numero).padStart(2, '0')}`);
  if (numero !== 1) escrever('.head h1', aula.titulo);
  if (aula.titulo.length > 55) selecionar('.head h1').classList.add('aula-titulo-longo');
  escrever('.head p', aula.praticavel ? 'Comece com a aula de Marcos Suzano e avance no seu ritmo.' : 'Explore este conteúdo no seu ritmo.');
  escrever('.lesson-badge', aula.modulo);
  escrever('.module-title', aula.modulo);
  escrever('.video-meta p', aula.descricao_provisoria);
  escrever('.video-meta h2', aula.player ? (aula.praticavel ? 'Aula com Marcos Suzano' : 'Vídeo') : 'Material em preparação');
  const voltar = selecionar('.workspace > .back');
  voltar.href = '../prototipo-curso/index.html';
  voltar.textContent = '← Voltar ao curso';

  const modulo = selecionar('.side .module');
  modulo.querySelectorAll('.lesson-link').forEach(item => item.remove());
  const todos = document.createElement('a');
  todos.className = 'aula-ver-todos';
  todos.href = '../prototipo-curso/index.html';
  todos.textContent = 'Ver todas as aulas →';
  modulo.append(todos);
  catalogo.filter(item => item.modulo === aula.modulo).forEach(item => {
    const link = document.createElement('a');
    link.href = destino(item.ordem);
    link.className = 'lesson-link' + (item.ordem === numero ? ' active' : '');
    if (item.ordem === numero) link.setAttribute('aria-current', 'page');
    const indice = document.createElement('span');
    indice.className = 'lesson-number';
    indice.setAttribute('aria-hidden', 'true');
    indice.textContent = String(item.ordem_modulo).padStart(2, '0');
    const titulo = document.createElement('span');
    titulo.textContent = item.ordem <= 5 ? item.titulo.replace(/ \((.*)\)$/, ' · $1') : item.titulo;
    link.append(indice, titulo);
    modulo.append(link);
  });
  const atual = modulo.querySelector('.lesson-link.active');
  if (atual) modulo.scrollTop = Math.max(0, atual.offsetTop - modulo.offsetTop - modulo.clientHeight / 2);

  const areaVideo = selecionar('.lesson-primary .video-wrap');
  const frame = areaVideo.querySelector('iframe');
  if (aula.player) {
    frame.src = aula.player;
    frame.title = 'Vídeo: ' + aula.titulo;
  } else {
    frame.remove();
    const mensagem = document.createElement('p');
    mensagem.className = 'aula-material-ausente';
    mensagem.textContent = 'A apostila está em preparação e ainda não está disponível nesta prévia.';
    areaVideo.append(mensagem);
  }
  if (numero !== 1) selecionar('.quiet-link')?.remove();
  if (!aula.praticavel) {
    selecionar('#apoio')?.remove();
    selecionar('.side-nav a[href="#apoio"]')?.remove();
    selecionar('.maincol > .context')?.remove();
    selecionar('.sideinfo > .asidebox')?.remove();
  } else if (numero !== 1) {
    const contexto = selecionar('.maincol > .context');
    const card = document.createElement('section');
    card.className = 'pratica-preview';
    const titulo = document.createElement('h2');
    titulo.textContent = 'Tocou depois de assistir?';
    const descricao = document.createElement('p');
    descricao.textContent = 'Pegue o pandeiro e pratique no seu ritmo.';
    const botao = document.createElement('button');
    botao.type = 'button';
    botao.className = 'pratica-action pratica-start';
    const icone = document.createElement('img');
    icone.className = 'pratica-icon';
    icone.src = 'assets/pandeiro.svg';
    icone.alt = '';
    botao.append(icone, document.createTextNode('Pratiquei'));
    const estado = document.createElement('p');
    estado.setAttribute('role', 'status');
    estado.textContent = 'Sua primeira prática vale 20 XP.';
    botao.addEventListener('click', () => {
      estado.textContent = 'Simulação: prática registrada e 20 XP. Nesta prévia, o progresso não é salvo.';
      botao.disabled = true;
    });
    const nota = document.createElement('p');
    nota.className = 'pratica-demo';
    nota.textContent = 'Prévia interativa: progresso e XP são exemplos e não são salvos.';
    card.append(titulo, descricao, botao, estado, nota);
    contexto.insertAdjacentElement('afterend', card);
  }

  const acoes = document.createElement('nav');
  acoes.className = 'aula-navegacao';
  acoes.setAttribute('aria-label', 'Navegação entre aulas');
  const adicionar = (texto, href) => {
    const link = document.createElement('a');
    link.href = href;
    link.textContent = texto;
    acoes.append(link);
  };
  if (numero > 1) adicionar('← Aula anterior', destino(numero - 1));
  adicionar('Ver todas as aulas', '../prototipo-curso/index.html');
  if (numero < catalogo.length) adicionar('Próxima aula →', destino(numero + 1));
  selecionar('.maincol').append(acoes);
})();
