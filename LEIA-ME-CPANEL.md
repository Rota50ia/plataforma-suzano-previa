# Prévia visual para cPanel — Suzano Express

A pasta `site/` contém uma prévia estática para revisão privada. **Não é a plataforma funcional e não deve ser aberta aos alunos.** Login individual de alunos, progresso real, SuzanoBot, suporte, compras e lembretes não estão implementados. O botão do assistente apenas informa que está em preparação. O vídeo de exemplo depende das permissões do Vimeo no domínio.

Para retomar o projeto, consulte o [handoff de 28/11](HANDOFF-PROXIMA-SESSAO-2026-11-28.md). A documentação de revisão em `DOCUMENTACAO/` não integra o site e não deve ser enviada à pasta pública.

## Proteção antes dos arquivos

1. No cPanel, crie uma pasta exclusiva para a prévia, por exemplo `public_html/previa-suzano`. Escolha uma pasta que não contenha outro site ou arquivos existentes.
2. Em **Privacidade de diretórios**, selecione essa pasta, habilite a proteção por senha, salve e crie um usuário autorizado. Use uma senha forte gerada pelo cPanel. Use um nome de usuário aceito pelo cPanel e uma senha forte gerada no painel. Essa conta protege a pasta, não é uma conta de aluno da plataforma.
3. Confirme primeiro pelo navegador, usando HTTPS e uma janela anônima, que o endereço da pasta solicita credenciais e não mostra arquivos sem elas. Se não houver proteção ou HTTPS, não envie os arquivos.
4. Copie **o conteúdo de `site/`** para dentro dessa pasta protegida, preservando as subpastas. Não copie esta documentação nem o pacote de código local para a pasta pública.
5. Em uma nova janela anônima, confirme que a página inicial, as subpastas e um arquivo CSS ou imagem solicitam autenticação antes de visualizar qualquer conteúdo. Depois acesse com as credenciais e confira as telas em computador e celular. Verifique se o Vimeo reproduz no domínio e se os links voltam para a prévia.

O arquivo `.htaccess` gerado pelo cPanel é específico da hospedagem; preserve-o. Não envie senha ou arquivo de senhas ao GitHub. Para versionar as telas, use repositório privado: o pacote contém referência a vídeo do curso e materiais da marca.

Guias: https://suporte.hostgator.com.br/hc/pt-br/articles/30819457482131-Como-proteger-o-site-com-senha e https://docs.cpanel.net/cpanel/files/directory-privacy/.
