"""Trabalhadores separados, usados somente pelos testes de concorrência."""


def emitir(inicio, iniciou_envio, outra_terminou, liberar, resultados):
    import django
    django.setup()
    from django.db import close_old_connections
    from alunos.confirmacao_real_teste import emitir as emitir_teste
    from alunos.transporte_email_teste import ConfiguracaoTeste

    config = ConfiguracaoTeste(url='https://example.test/receber', host_autorizado='example.test',
                               destinatario='aluno@example.test', chave='segredo-' * 6, habilitado=True)

    def transporte(*args):
        iniciou_envio.set()
        if not liberar.wait(20):
            raise RuntimeError('Ensaio expirou.')

    try:
        inicio.wait(20)
        emitir_teste(config, b'k' * 32, transporte)
        resultados.put('aceito')
    except ValueError:
        resultados.put('bloqueado')
        outra_terminou.set()
    except Exception as erro:
        resultados.put('erro:' + type(erro).__name__)
        outra_terminou.set()
    finally:
        close_old_connections()


def confirmar(inicio, identificador, codigo, resultados):
    import django
    django.setup()
    from django.db import close_old_connections
    from alunos.confirmacao_real_teste import confirmar as confirmar_teste

    try:
        inicio.wait(20)
        resultados.put(confirmar_teste(identificador, codigo, b'k' * 32))
    except Exception as erro:
        resultados.put('erro:' + type(erro).__name__)
    finally:
        close_old_connections()
