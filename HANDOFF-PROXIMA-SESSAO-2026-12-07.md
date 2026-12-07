# Retomada — plataforma Suzano Express 2.0

Registro: 7 de dezembro de 2026. Este documento complementa o [handoff geral de 6/12](HANDOFF-GERAL-RETOMADA-2026-12-06.md) e o [registro técnico de acesso e progresso](HANDOFF-PROXIMA-SESSAO-2026-12-06.md); não substitui suas decisões e limites.

## Direção do produto

Edilson definiu que a experiência inicial é para quem está começando no pandeiro. A palavra central é **clareza**: o aluno deve saber por onde começar, o que observar, como praticar e qual é o próximo passo. Desde o primeiro contato, a experiência deve ser acolhedora, valorizá-lo e ter qualidade visual e pedagógica elevada. A base inicial deve permitir que ele conheça os demais cursos da série quando fizer sentido.

O ensino de Marcos Suzano é a base. Estão previstas aulas complementares com Felipe Almeida, músico profissional e professor de música, para ajudar o iniciante a compreender e praticar. **Os vídeos de Felipe ainda serão gravados**, segundo o último registro disponível.

O **> SuzanoBot_** é concebido como uma IA exclusiva do Suzano Express e dedicada ao pandeiro, incluindo apoio aos estudos, manutenção, história, curiosidades e grandes nomes do instrumento. Edilson determinou a grafia visível `> SuzanoBot_` e a cor laranja característica `#FF9628`. As capacidades são objetivos planejados: o assistente real e suas integrações não foram demonstrados como funcionais nesta sessão.

## Prévia visual da plataforma

- A carinha laranja enviada por Edilson foi usada no topo e no cartão de ajuda das telas de [início](site/00-PLANEJAMENTO/prototipo-inicio/index.html), [curso](site/00-PLANEJAMENTO/prototipo-curso/index.html) e [aula](site/00-PLANEJAMENTO/prototipo-aula-01/index.html). O arquivo é [suzanobot-topo.png](site/00-PLANEJAMENTO/prototipo-inicio/suzanobot-topo.png).
- O nome do assistente no topo e no cartão é texto real, na grafia `> SuzanoBot_`, para não depender de uma máscara de imagem na abertura local. Os demais textos e rótulos históricos podem ainda usar grafias anteriores; revisar antes de considerar toda a interface padronizada.
- O estilo compartilhado está em [suzanobot-previa.css](site/00-PLANEJAMENTO/suzanobot-previa.css); ajustes específicos do cartão da tela inicial estão em [cartao-suzanobot.css](site/00-PLANEJAMENTO/prototipo-inicio/cartao-suzanobot.css).
- Foram conferidos no código os dois nomes e os caminhos dos dois ícones em cada uma das três telas. **A aparência depois do último ajuste ainda precisa de revisão visual em navegador**, inclusive no celular.
- A prévia segue estática e privada. Nome, aula, progresso, pontos e conquistas apresentados como exemplo não comprovam acesso real ou persistência. Não colocar alunos reais na prova fictícia.

## Acesso e progresso

A última prioridade registrada era a jornada de acesso e progresso. A [prova local](prova-acesso-progresso/README.md) usa contas fictícias e uma caixa fictícia; a confirmação real de e-mail e a comunicação autenticada entre aplicativo e n8n ainda não estão integradas. O envio manual para a própria caixa e as consultas pontuais à Eduzz foram testes separados, conforme os handoffs anteriores.

Antes de operar com alunos reais, definir onde o aplicativo funcional será hospedado e implementar e validar autenticação, isolamento de contas, persistência e um canal protegido de envio. Preservar revisão humana no primeiro grupo e a alternativa de acesso original pelo Nutror, conforme as decisões registradas. Não enviar mensagens a alunos, liberar acessos, publicar ou alterar configurações externas sem instrução apropriada.

Em 7/12, `python3 -m unittest -q` na pasta `prova-acesso-progresso/` executou **37 testes com sucesso**. Isso verifica a prova local, não as integrações reais ou segurança de produção.

## Site de vendas separado

A página de vendas tem repositório próprio: `https://github.com/Rota50ia/suzano2.0-pagina-de-venda-iniciante`. Edilson confirmou no Terminal o envio da branch `main` em 7/12. O código local está em `~/Desktop/CONSTRUTOR DE SITES/previa-suzano/`. Enviar ao GitHub não significa publicar o site. O link da página de vendas para abrir a prévia da plataforma ainda depende de um caminho local e deve ser adaptado antes de publicação; o endereço dos Termos de Uso também não foi informado.

## Continuidade

Confira `git status` e o estado remoto antes de editar ou enviar. A prioridade de 6/12 foi acesso e progresso; na retomada de 7/12 foi perguntado a Edilson qual frente deseja seguir, mas não houve resposta registrada antes deste handoff. Não presumir uma nova escolha. O repositório deve permanecer privado e a eventual prévia hospedada, protegida por senha e HTTPS conforme [LEIA-ME-CPANEL.md](LEIA-ME-CPANEL.md).
