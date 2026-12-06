# Prova local — acesso e progresso

Esta prova independente usa o catálogo da prévia e **apenas contas fictícias**. Não substitui a prova anterior do repositório `suzano-bot-2.0`, que ainda precisa ser recuperada e comparada. Não usa dados reais e não está pronta para alunos nem para publicação.

## Como experimentar

Com Python 3 instalado, no Terminal, a partir desta pasta:

```sh
python3 app.py
```

Abra http://127.0.0.1:8765 no mesmo computador e escolha uma conta fictícia. Ana e Bia têm acesso, Caio está vencido e Dani aguarda conferência. Abra aulas, registre práticas e volte para a última aula aberta. O progresso persiste no arquivo local `dados-ficticios.sqlite3`, individualizado por conta; ele não entra no Git. Para encerrar, volte ao Terminal e pressione Ctrl+C. Para recomeçar a demonstração, encerre o servidor e exclua esse arquivo.

Com uma conta ativa selecionada, use **Abrir a prévia visual com esta conta fictícia** para experimentar a interface existente com o progresso local: a página inicial mostra a última aula aberta e os pontos, e o botão **Pratiquei** na aula salva a prática. O aviso no alto da página permite trocar de conta. Os itens de coleção e conquistas ainda são demonstrações e não correspondem ao progresso salvo.

Execute os testes com:

```sh
python3 -m unittest -v
```

## O que foi implementado

- Acesso fictício com período de liberação, incluindo bloqueio antes da data inicial e a partir da data final. As datas das contas são exemplos criados no primeiro uso; não representam concessões reais de dois anos.
- Consulta do catálogo da prévia, abertura de aulas disponíveis e retomada da última aula aberta por conta.
- Registro voluntário de prática para itens elegíveis, uma vez por aula e conta, com 20 XP por prática única. Abrir uma aula não registra prática.
- Apostila e demais itens sem player aparecem em preparação e não podem ser registrados como abertos ou praticados.

## Limites

A seleção de conta não é autenticação: qualquer pessoa com acesso local pode escolher qualquer uma delas. Não há compra, conferência de identidade ou vínculo, renovação, suporte real, segurança de produção ou integração com o Nutror. As datas da demonstração não implementam a concessão individual de dois anos nem tratam fusos e horários de uma operação real. O vídeo usa a referência provisória da prévia; disponibilidade e direitos precisam de conferência. Não coloque dados reais aqui, não exponha o servidor na rede e não copie esta pasta para o cPanel. A integração é carregada apenas pelo servidor local; a prévia estática em `site/`, inclusive no cPanel, permanece independente e não salva progresso.
