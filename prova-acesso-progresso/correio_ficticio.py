"""Caixa de teste mantida em memória; não se conecta ao Gmail ou ao n8n."""
import threading

from confirmacao_email_ficticia import email_da_conta


class CaixaFicticia:
    def __init__(self):
        self._mensagens = {}
        self._trava = threading.Lock()

    def entregar(self, aluno, destinatario, codigo):
        if destinatario != email_da_conta(aluno) or not isinstance(codigo, str) or not codigo:
            raise ValueError('A caixa aceita apenas destinatários e códigos fictícios.')
        with self._trava:
            self._mensagens[aluno] = codigo

    def consultar(self, aluno):
        email_da_conta(aluno)
        with self._trava:
            return self._mensagens.get(aluno)

    def remover(self, aluno):
        with self._trava:
            self._mensagens.pop(aluno, None)
