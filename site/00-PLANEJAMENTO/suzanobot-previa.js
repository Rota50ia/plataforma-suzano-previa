/* Conversa privada de revisão; a credencial da API permanece no servidor. */
(() => {
  const endereco = new URL('../suzanobot-revisao.php', document.currentScript.src);
  const rosto = new URL('prototipo-aula-01/assets/suzanobot-rosto-oficial.png', document.currentScript.src);
  const dialogo = document.createElement('dialog');
  dialogo.className = 'bot-dialog';
  dialogo.setAttribute('aria-labelledby', 'bot-dialog-title');
  dialogo.innerHTML = `<div class="bot-panel"><header class="bot-header"><img class="bot-portrait" alt=""><div class="bot-title"><strong id="bot-dialog-title">SuzanoBoT</strong><span>Seu apoio na jornada do pandeiro</span></div><button class="bot-close" type="button" aria-label="Fechar conversa">✕</button></header><div class="bot-body"><p class="bot-welcome">Olá! O que você gostaria de aprender ou esclarecer?</p><div class="bot-conversation" aria-live="polite"></div></div><footer class="bot-footer"><form class="bot-form"><input class="bot-input" aria-label="Sua mensagem para o SuzanoBoT" placeholder="Escreva para o SuzanoBoT..." maxlength="1000" autocomplete="off"><button class="bot-send" type="submit" aria-label="Enviar mensagem">➜</button></form><p class="bot-preview-note">Prévia privada: respostas em revisão.</p><p class="bot-support-status">O suporte está em preparação.</p></footer></div>`;
  dialogo.querySelector('.bot-portrait').src = rosto.href;
  document.body.append(dialogo);
  const input = dialogo.querySelector('.bot-input');
  const conversa = dialogo.querySelector('.bot-conversation');
  const corpo = dialogo.querySelector('.bot-body');
  const enviar = dialogo.querySelector('.bot-send');
  let fontes = [];
  let abertura = null;

  function pedeFontes(texto) {
    const valor = texto.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
    return /\b(fontes?|referencias?|bibliografia|citacoes?)\b/.test(valor) ||
      /\bde onde (voce )?(vem|veio|saiu|tirou)\b/.test(valor) ||
      /\bonde (voce )?(pesquisou|encontrou|leu)\b/.test(valor);
  }

  function pedeFontesAnteriores(texto) {
    const valor = texto.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[?!.,]+$/g, '').trim();
    if (pedeFontes(valor) && /\b(essa|esse|essas|esses|dessa|desse|dessas|desses|anterior|ultima|utilizadas?|usadas?|usou|utilizou|consultou)\b/.test(valor)) return true;
    return /^(qual|quais)( e| sao| foi| foram)? (a |as )?(fonte|fontes|referencia|referencias)( (dessa resposta|da resposta|que voce usou|dessas informacoes))?$/.test(valor) ||
      /^(de onde (voce )?(veio|vem|saiu|tirou) (isso|essa informacao|essas informacoes)|qual a sua fonte|fontes?|referencias?)$/.test(valor);
  }

  function mensagem(tipo, texto) {
    const bloco = document.createElement('div');
    bloco.className = 'bot-message ' + tipo;
    bloco.textContent = texto;
    conversa.append(bloco);
    corpo.scrollTop = corpo.scrollHeight;
    return bloco;
  }

  function mostrarFontes(bloco) {
    if (!fontes.length) return;
    const lista = document.createElement('div');
    lista.className = 'bot-sources';
    const titulo = document.createElement('strong');
    titulo.textContent = 'Fontes';
    lista.append(titulo);
    fontes.forEach(fonte => {
      const linha = document.createElement('div');
      linha.textContent = `[${fonte.referencia}] ${fonte.titulo}`;
      lista.append(linha);
    });
    bloco.append(lista);
  }

  function mostrarResposta(bloco, texto) {
    bloco.replaceChildren();
    texto.split('\n').forEach((linha, indice) => {
      if (indice) bloco.append(document.createElement('br'));
      const titulo = linha.match(/^#{1,6}\s+(.+)$/);
      if (titulo) {
        const forte = document.createElement('strong');
        forte.textContent = titulo[1];
        bloco.append(forte);
        return;
      }
      linha.split(/(\*\*[^*]+\*\*)/g).forEach(parte => {
        if (parte.startsWith('**') && parte.endsWith('**')) {
          const forte = document.createElement('strong');
          forte.textContent = parte.slice(2, -2);
          bloco.append(forte);
        } else bloco.append(document.createTextNode(parte));
      });
    });
  }

  document.querySelectorAll('.suzanobot-link, .assistant-shortcut summary').forEach(elemento => {
    elemento.addEventListener('click', evento => {
      evento.preventDefault();
      abertura = elemento;
      if (!dialogo.open) dialogo.showModal();
      input.focus();
    });
  });
  dialogo.querySelector('.bot-close').addEventListener('click', () => dialogo.close());
  dialogo.addEventListener('close', () => abertura?.focus());
  dialogo.addEventListener('click', evento => { if (evento.target === dialogo) dialogo.close(); });

  dialogo.querySelector('.bot-form').addEventListener('submit', async evento => {
    evento.preventDefault();
    const pergunta = input.value.trim();
    if (!pergunta) return;
    mensagem('user', pergunta);
    input.value = '';
    const resposta = mensagem('demo', 'Consultando...');
    if (pedeFontesAnteriores(pergunta)) {
      resposta.textContent = fontes.length ? 'Aqui estão as fontes da resposta anterior.' : 'Faça uma pergunta primeiro para consultar as fontes.';
      mostrarFontes(resposta);
      corpo.scrollTop = corpo.scrollHeight;
      return;
    }
    enviar.disabled = true;
    input.disabled = true;
    try {
      const retorno = await fetch(endereco.href, {
        method: 'POST', credentials: 'same-origin', redirect: 'error',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({pergunta})
      });
      const dados = await retorno.json();
      if (!retorno.ok || typeof dados.resposta !== 'string') throw new Error('Não foi possível consultar o SuzanoBot agora.');
      mostrarResposta(resposta, dados.resposta);
      fontes = Array.isArray(dados.fontes) ? dados.fontes.filter(f =>
        f && typeof f.referencia === 'string' && typeof f.titulo === 'string') : [];
      if (pedeFontes(pergunta)) mostrarFontes(resposta);
    } catch (_) {
      resposta.textContent = 'Não foi possível consultar o SuzanoBot agora. Tente novamente mais tarde.';
      fontes = [];
    } finally {
      enviar.disabled = false;
      input.disabled = false;
      corpo.scrollTop = corpo.scrollHeight;
      input.focus();
    }
  });
})();
