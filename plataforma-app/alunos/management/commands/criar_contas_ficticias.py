from datetime import timedelta
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone
from alunos.models import Acesso, PedidoFicticio


class Command(BaseCommand):
    help = 'Cria contas exclusivamente fictícias para demonstração local.'

    def handle(self, *args, **options):
        User = get_user_model()
        hoje = timezone.localdate()
        for nome in ('ana_teste', 'bia_teste'):
            user, criado = User.objects.get_or_create(username=nome, defaults={'first_name': nome.split('_')[0].title()})
            if criado:
                user.set_password('somente-teste-2026')
                user.save(update_fields=['password'])
                Acesso.objects.create(aluno=user, inicio=hoje-timedelta(days=1), fim_exclusivo=hoje+timedelta(days=365))
                self.stdout.write(f'Conta fictícia {nome} criada.')
            else:
                self.stdout.write(f'Conta {nome} já existe; nada foi alterado.')
        for nome, primeiro_nome, equipe in (('equipe_teste', 'Equipe', True), ('dani_teste', 'Dani', False), ('eli_teste', 'Eli', False)):
            user, criado = User.objects.get_or_create(username=nome, defaults={'first_name': primeiro_nome, 'is_staff': equipe})
            if criado:
                user.set_password('somente-teste-2026')
                user.save(update_fields=['password'])
                if not equipe:
                    PedidoFicticio.objects.create(aluno=user)
                self.stdout.write(f'Conta fictícia {nome} criada.')
            else:
                self.stdout.write(f'Conta {nome} já existe; nada foi alterado.')
