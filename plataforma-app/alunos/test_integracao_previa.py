"""Verifica a recuperação da prévia local sem servidor ou rede externa."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JSC = Path('/System/Library/Frameworks/JavaScriptCore.framework/Versions/A/Helpers/jsc')


class IntegracaoPreviaTest(unittest.TestCase):
    @unittest.skipUnless(JSC.exists(), 'JavaScriptCore indisponível neste computador')
    def test_falha_de_abertura_permite_tentar_novamente_e_praticar(self):
        script = (ROOT / 'integracao-previa.js').read_text(encoding='utf-8')
        teste = r'''
        class Elemento {
          constructor(tag) { this.tagName=tag; this.children=[]; this.listeners={}; this.style={}; this.hidden=false; this.disabled=false; this.textContent=''; }
          append(...itens) { this.children.push(...itens); }
          prepend(item) { this.children.unshift(item); }
          setAttribute() {}
          addEventListener(nome, fn) { this.listeners[nome]=fn; }
          insertAdjacentElement(pos, item) { globalThis.card=item; }
        }
        const contexto=new Elemento('section');
        const document={
          body:new Elemento('body'), documentElement:{dataset:{numeroAula:'1'}}, cookie:'csrftoken=ficticio',
          createElement:tag => new Elemento(tag),
          querySelectorAll:() => [],
          querySelector:selector => selector === '.maincol > .context' ? contexto : null
        };
        const location={pathname:'/previa/prototipo-aula-01/index.html'};
        const window={SUZANO_CATALOGO_PREVIA:[{ordem:1,player:'video',praticavel:true}]};
        class URLSearchParams { constructor(dados) { this.dados=dados; } }
        let chamadas=0;
        async function fetch(url, opts) {
          chamadas++;
          if (chamadas === 1) throw new Error('rede indisponível');
          return {ok:true,json:async () => ({praticadas: chamadas === 3 ? [1] : [], xp: chamadas === 3 ? 20 : 0})};
        }
        new Function('document','location','window','URLSearchParams','fetch',SOURCE)(document,location,window,URLSearchParams,fetch);
        async function validar() {
          for (let i=0;i<10;i++) await Promise.resolve();
          const [titulo,status,praticar,tentar] = card.children;
          if (!praticar.disabled || tentar.hidden || !status.textContent.includes('Não foi possível')) throw new Error('A falha inicial não permitiu nova tentativa segura');
          await tentar.listeners.click();
          if (!tentar.hidden || praticar.disabled || !status.textContent.includes('Aula aberta')) throw new Error('A reabertura não habilitou a prática');
          await praticar.listeners.click();
          if (!praticar.disabled || !status.textContent.includes('20 XP') || chamadas !== 3) throw new Error('A prática não foi registrada corretamente');
        }
        validar().catch(erro => { print(erro.stack); quit(1); });
        '''.replace('SOURCE', json.dumps(script))
        resultado = subprocess.run([str(JSC), '-e', teste], capture_output=True, text=True, timeout=10)
        self.assertEqual(resultado.returncode, 0, resultado.stdout + resultado.stderr)


    @unittest.skipUnless(JSC.exists(), 'JavaScriptCore indisponível neste computador')
    def test_curso_exibe_progresso_real_e_retoma_ultima_aula(self):
        script = (ROOT / 'integracao-previa.js').read_text(encoding='utf-8')
        teste = r'''
        class Elemento {
          constructor() { this.children=[]; this.style={}; this.hidden=false; this.textContent=''; this.href=''; this.removido=false; }
          append(...itens) { this.children.push(...itens); }
          prepend(item) { this.children.unshift(item); }
          remove() { this.removido=true; }
        }
        const contagem=new Elemento(), barra=new Elemento(), detalhe=new Elemento(), continuar=new Elemento(), percurso=new Elemento(), legenda=new Elemento(), nota=new Elemento();
        const componentes={'.progress-caption span:last-child':contagem,'.progress-track':barra,'.progress-info small':detalhe,'.progress-button':continuar};
        percurso.querySelector = selector => componentes[selector] || null;
        let atualRemovida=false;
        const exemplo=new Elemento(); exemplo.textContent='Você está aqui · exemplo';
        const aula={classList:{remove:nome => {if(nome==='current') atualRemovida=true;}},querySelector:() => exemplo};
        const seletores={'.note':nota,'.course-progress':percurso,'.lesson-legend':legenda};
        const document={body:new Elemento(),cookie:'',createElement:() => new Elemento(),querySelector:selector => seletores[selector] || null,querySelectorAll:() => [aula]};
        const location={pathname:'/previa/prototipo-curso/index.html'};
        const window={};
        async function fetch() {return {ok:true,json:async () => ({praticadas:[1,2],abertas:[1,2,3],ultima_aula:{ordem:3}})};}
        new Function('document','location','window','fetch',SOURCE)(document,location,window,fetch);
        async function validar() {
          for (let i=0;i<10;i++) await Promise.resolve();
          if (percurso.hidden || !legenda.hidden || !atualRemovida || !exemplo.removido) throw new Error('O estado ilustrativo permaneceu visível');
          if (contagem.textContent !== '2 aula(s) praticada(s)' || detalhe.textContent !== '3 aula(s) aberta(s) nesta conta.' || !barra.removido) throw new Error('Progresso incorreto');
          if (!continuar.href.endsWith('?aula=3')) throw new Error('Retomada não aponta à última aula aberta');
        }
        validar().catch(erro => {print(erro.stack);quit(1);});
        ''' .replace('SOURCE', json.dumps(script))
        resultado = subprocess.run([str(JSC), '-e', teste], capture_output=True, text=True, timeout=10)
        self.assertEqual(resultado.returncode, 0, resultado.stdout + resultado.stderr)


if __name__ == '__main__':
    unittest.main()
