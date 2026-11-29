'use strict';
const screen = document.querySelector('#screen');
const label = document.querySelector('#step-label');
const progress = document.querySelector('#progress');
const state = { step: 'origem', origem: null, aula: '', meta: null, lembrete: null, dias: [], horario: '', editando: false };
const diasSemana = [
  { id: 'seg', curto: 'Seg', nome: 'Segunda-feira' },
  { id: 'ter', curto: 'Ter', nome: 'Terça-feira' },
  { id: 'qua', curto: 'Qua', nome: 'Quarta-feira' },
  { id: 'qui', curto: 'Qui', nome: 'Quinta-feira' },
  { id: 'sex', curto: 'Sex', nome: 'Sexta-feira' },
  { id: 'sab', curto: 'Sáb', nome: 'Sábado' },
  { id: 'dom', curto: 'Dom', nome: 'Domingo' }
];
const esc = (s) => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const choice = (name, value, title, subtitle, selected) => `<label class="choice"><input type="radio" name="${name}" value="${value}" ${selected ? 'checked' : ''}><span class="mark"></span><span><strong>${title}</strong><small>${subtitle}</small></span></label>`;
const heading = (title, desc) => `<h2 tabindex="-1">${title}</h2><p>${desc}</p>`;
const actions = (back = true, next = 'Continuar') => `<div class="actions">${back ? '<button class="secondary" type="button" data-action="back">Voltar</button>' : ''}<button class="primary" type="button" data-action="next">${next}</button></div>`;
function nextLesson() {
  if (state.origem === 'novo') return 'Aula 01 · ' + AULAS[0];
  if (state.aula === 'nao-lembro') return 'Escolher uma aula no curso';
  const n = Number(state.aula);
  if (n === 47) return 'Você chegou à última aula do percurso';
  return `Aula ${String(n + 1).padStart(2, '0')} · ${AULAS[n]}`;
}
function render() {
  const steps = state.origem === 'antigo' ? ['origem','aula','meta','lembrete','resumo'] : ['origem','meta','lembrete','resumo'];
  const i = Math.max(0, steps.indexOf(state.step));
  label.textContent = state.step === 'resumo' ? 'Tudo pronto' : `Passo ${i + 1} de ${steps.length - 1}`;
  progress.style.width = `${state.step === 'resumo' ? 100 : (i + 1) / (steps.length - 1) * 100}%`;
  if (state.step === 'origem') {
    screen.innerHTML = heading('Já estudou o Suzano Express antes?', 'Assim encontramos um bom ponto de partida para você.') + `<div class="choices">${choice('origem','antigo','Sim, já estudei','Vou contar até onde cheguei.', state.origem === 'antigo')}${choice('origem','novo','Não, é minha primeira vez','Quero começar pelo Exercício 1.', state.origem === 'novo')}</div>` + actions(false);
  } else if (state.step === 'aula') {
    const opts = AULAS.map((a,i) => `<option value="${i+1}" ${state.aula === String(i+1) ? 'selected' : ''}>Aula ${String(i+1).padStart(2,'0')} · ${esc(a)}</option>`);
    screen.innerHTML = heading('Qual foi a última aula que você concluiu?', 'Que bom ter você de volta! Escolha uma aula ou diga que não se lembra. Você poderá mudar essa escolha.') + `<label class="field-label" for="aula">Última aula concluída</label><select class="select" id="aula"><option value="">Selecione uma opção</option><option value="nao-lembro" ${state.aula === 'nao-lembro' ? 'selected' : ''}>Não me lembro</option><optgroup label="Módulo 1 · Exercícios iniciais">${opts.slice(0,5).join('')}</optgroup><optgroup label="Módulo 2 · Bem-vindo ao mundo do pandeiro">${opts.slice(5).join('')}</optgroup></select><p class="note">Essa informação é declarada por você. Ela não representa uma importação do seu histórico.</p>` + actions();
  } else if (state.step === 'meta') {
    screen.innerHTML = heading('Quer definir uma meta semanal?', 'A meta é opcional. Escolha o que combina com sua rotina; você pode mudar depois.') + `<div class="choices goals">${choice('meta','sem-meta','Sem meta por enquanto','Quero praticar no meu ritmo.',state.meta===null)}${[2,3,5].map(n=>choice('meta',n,String(n),'dias por semana',state.meta===n)).join('')}</div>` + actions();
  } else if (state.step === 'lembrete') {
    const dias = diasSemana.map(d => `<label class="day-choice"><input type="checkbox" name="dia" value="${d.id}" aria-label="${d.nome}" ${state.dias.includes(d.id) ? 'checked' : ''}><span>${d.curto}</span></label>`).join('');
    screen.innerHTML = heading('Quer receber lembretes para praticar?', 'Você decide se gostaria de receber lembretes por e-mail durante a sua jornada.') + `<div class="choices">${choice('lembrete','sim','Sim, gostaria','Quero receber lembretes por e-mail.',state.lembrete==='sim')}${choice('lembrete','nao','Agora não','Prefiro seguir sem lembretes.',state.lembrete==='nao')}</div><div class="reminder-settings" id="reminder-settings" ${state.lembrete === 'sim' ? '' : 'hidden'}><fieldset class="day-fieldset"><legend>Em quais dias?</legend><p class="note day-help">Escolha os dias em que você quer receber o e-mail.</p><div class="day-choices">${dias}</div></fieldset><label class="field-label" for="horario">Em qual horário?</label><input class="time-input" id="horario" type="time" value="${esc(state.horario)}"><p class="note">Você poderá alterar essas escolhas quando quiser.</p></div><p class="note">Nesta prévia, suas escolhas não são salvas e nenhum e-mail é enviado.</p>` + actions(true,'Ver resumo');
  } else {
    let last = state.origem === 'novo' ? 'Primeira vez no curso' : state.aula === 'nao-lembro' ? 'Não me lembro da última aula' : `Aula ${String(state.aula).padStart(2,'0')} · ${esc(AULAS[Number(state.aula)-1])}`;
    const destination = state.origem === 'novo' ? '../prototipo-aula-01/index.html' : '../prototipo-curso/index.html';
    const button = state.origem === 'novo' ? 'Conhecer a primeira aula' : 'Explorar o curso';
    const lembreteResumo = state.lembrete === 'sim'
      ? `Por e-mail<br><span class="note">${diasSemana.filter(d => state.dias.includes(d.id)).map(d => d.nome).join(', ')} · ${esc(state.horario)}</span>`
      : 'Agora não';
    const metaResumo = state.meta === null ? 'Sem meta por enquanto' : `${state.meta} dias por semana`;
    screen.innerHTML = heading('Tudo pronto para começar.', 'Confira suas escolhas e siga para a prévia do curso.') + `<dl class="summary"><div class="summary-row"><dt>Sua experiência</dt><dd>${last}${state.origem === 'antigo' ? '<br><span class="note">Informação declarada por você</span>' : ''}<button type="button" class="link-button" data-edit="${state.origem === 'antigo' ? 'aula' : 'origem'}">Alterar</button></dd></div><div class="summary-row"><dt>Próximo passo sugerido</dt><dd>${esc(nextLesson())}</dd></div><div class="summary-row"><dt>Meta semanal</dt><dd>${metaResumo}<button type="button" class="link-button" data-edit="meta">Alterar</button></dd></div><div class="summary-row"><dt>Lembretes</dt><dd>${lembreteResumo}<button type="button" class="link-button" data-edit="lembrete">Alterar</button></dd></div></dl><p class="info">${state.origem === 'antigo' && state.aula !== 'nao-lembro' && state.aula !== '47' ? 'Na prévia, escolha uma aula para continuar. Seu progresso não será salvo.' : 'Explore as aulas e encontre um ritmo confortável para você.'}</p><div class="actions"><button class="secondary" type="button" data-action="back">Voltar</button><a class="primary complete-link" href="${destination}">${button}</a></div>`;
  }
  const next = screen.querySelector('[data-action="next"]');
  if (next) next.disabled = (state.step === 'origem' && !state.origem) || (state.step === 'aula' && !state.aula) || (state.step === 'lembrete' && (!state.lembrete || (state.lembrete === 'sim' && (!state.dias.length || !state.horario))));
  const h = screen.querySelector('h2');
  if (state.focus) h.focus({preventScroll:true});
}
screen.addEventListener('change', e => {
  if (e.target.name === 'origem') { state.origem = e.target.value; state.aula = ''; }
  if (e.target.id === 'aula') state.aula = e.target.value;
  if (e.target.name === 'meta') state.meta = e.target.value === 'sem-meta' ? null : Number(e.target.value);
  if (e.target.name === 'lembrete') state.lembrete = e.target.value;
  if (e.target.name === 'dia') {
    state.dias = e.target.checked ? [...new Set([...state.dias, e.target.value])] : state.dias.filter(d => d !== e.target.value);
  }
  if (e.target.id === 'horario') state.horario = e.target.value;
  const settings = screen.querySelector('#reminder-settings');
  if (settings) settings.hidden = state.lembrete !== 'sim';
  const next = screen.querySelector('[data-action="next"]');
  if (next) next.disabled = (state.step === 'origem' && !state.origem) || (state.step === 'aula' && !state.aula) || (state.step === 'lembrete' && (!state.lembrete || (state.lembrete === 'sim' && (!state.dias.length || !state.horario))));
});
screen.addEventListener('click', e => {
  const edit = e.target.closest('[data-edit]');
  if (edit) { state.step = edit.dataset.edit; state.editando = true; state.focus = true; render(); return; }
  const action = e.target.closest('[data-action]')?.dataset.action;
  if (!action) return;
  if (action === 'next') {
    if (state.editando && state.step !== 'origem') { state.step = 'resumo'; state.editando = false; }
    else if (state.step === 'origem') { state.editando = false; state.step = state.origem === 'antigo' ? 'aula' : 'meta'; }
    else if (state.step === 'aula') state.step = 'meta';
    else if (state.step === 'meta') state.step = 'lembrete';
    else if (state.step === 'lembrete') state.step = 'resumo';
  } else if (state.editando) { state.step = 'resumo'; state.editando = false; }
  else if (state.step === 'resumo') state.step = 'lembrete';
  else if (state.step === 'lembrete') state.step = 'meta';
  else if (state.step === 'meta') state.step = state.origem === 'antigo' ? 'aula' : 'origem';
  else if (state.step === 'aula') state.step = 'origem';
  state.focus = true; render();
});
render();
