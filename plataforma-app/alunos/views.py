from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
import mimetypes
from pathlib import Path

from django.http import FileResponse, Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST, require_http_methods
from django.views.decorators.cache import never_cache

from . import catalogo, email_ficticio
from .forms import ConferenciaFicticiaForm
from .models import Acesso, PedidoFicticio, Progresso

SITE = Path(__file__).resolve().parents[2] / 'site'


def conferir_acesso(user):
    acesso = Acesso.objects.filter(aluno=user).first()
    if not acesso or not acesso.vigente():
        raise PermissionDenied('Acesso fictício indisponível.')


def aula_disponivel(numero):
    item = catalogo.obter(numero)
    if not item or not item.get('player'):
        raise Http404('Aula indisponível.')
    return item


@login_required
@never_cache
def inicio(request):
    if request.user.is_staff:
        return redirect('conferencia')
    conferir_acesso(request.user)
    registros = Progresso.objects.filter(aluno=request.user)
    ultima = registros.order_by('-aberta_em', '-id').first()
    return render(request, 'alunos/inicio.html', {
        'aulas': catalogo.aulas(),
        'ultima': catalogo.obter(ultima.aula) if ultima else None,
        'xp': registros.filter(praticada_em__isnull=False).count() * 20,
    })


@login_required
@never_cache
def aula(request, numero):
    conferir_acesso(request.user)
    item = aula_disponivel(numero)
    progresso, _ = Progresso.objects.get_or_create(
        aluno=request.user, aula=numero, defaults={'aberta_em': timezone.now()})
    Progresso.objects.filter(pk=progresso.pk).update(aberta_em=timezone.now())
    return render(request, 'alunos/aula.html', {'aula': item, 'progresso': progresso})


@login_required
@require_POST
def praticar(request, numero):
    conferir_acesso(request.user)
    item = aula_disponivel(numero)
    if not item.get('praticavel'):
        raise PermissionDenied('A prática não está disponível nesta aula.')
    registro = Progresso.objects.filter(aluno=request.user, aula=numero)
    if not registro.exists():
        raise PermissionDenied('Abra a aula antes de registrar a prática.')
    registro.filter(praticada_em__isnull=True).update(praticada_em=timezone.now())
    return redirect('aula', numero=numero)


@login_required
@ensure_csrf_cookie
def previa(request, arquivo):
    conferir_acesso(request.user)
    raiz = SITE.resolve()
    caminho = (raiz / arquivo).resolve()
    if not caminho.is_relative_to(raiz) or not caminho.is_file():
        raise Http404
    tipo = mimetypes.guess_type(str(caminho))[0] or 'application/octet-stream'
    if caminho.suffix == '.html':
        conteudo = caminho.read_bytes().replace(b'</body>', b'<script src="/integracao-previa.js"></script></body>')
        resposta = HttpResponse(conteudo, content_type=tipo)
    else:
        resposta = FileResponse(caminho.open('rb'), content_type=tipo)
    resposta['Cache-Control'] = 'no-store'
    return resposta


@login_required
def integracao_previa(request):
    conferir_acesso(request.user)
    arquivo = Path(__file__).resolve().parent / 'integracao-previa.js'
    return FileResponse(arquivo.open('rb'), content_type='application/javascript; charset=utf-8')


@login_required
@require_http_methods(['GET', 'POST'])
def api_progresso(request):
    conferir_acesso(request.user)
    if request.method == 'POST':
        try:
            numero = int(request.POST.get('aula', ''))
        except ValueError:
            return JsonResponse({'erro': 'Aula inválida.'}, status=400)
        item = aula_disponivel(numero)
        acao = request.POST.get('acao')
        if acao == 'abrir':
            Progresso.objects.update_or_create(aluno=request.user, aula=numero,
                                              defaults={'aberta_em': timezone.now()})
        elif acao == 'praticar' and item.get('praticavel'):
            registros = Progresso.objects.filter(aluno=request.user, aula=numero)
            if not registros.exists():
                return JsonResponse({'erro': 'Abra a aula antes de praticar.'}, status=400)
            registros.filter(praticada_em__isnull=True).update(praticada_em=timezone.now())
        else:
            return JsonResponse({'erro': 'Ação inválida.'}, status=400)
    registros = Progresso.objects.filter(aluno=request.user)
    ultima = registros.order_by('-aberta_em', '-id').first()
    praticadas = list(registros.filter(praticada_em__isnull=False).values_list('aula', flat=True))
    resposta = JsonResponse({'nome': request.user.first_name or request.user.username,
                             'abertas': list(registros.values_list('aula', flat=True)),
                             'praticadas': praticadas, 'xp': len(praticadas) * 20,
                             'ultima_aula': catalogo.obter(ultima.aula) if ultima else None})
    resposta['Cache-Control'] = 'no-store'
    return resposta


def exigir_equipe(user):
    if not user.is_staff:
        raise PermissionDenied('Somente a equipe de teste pode acessar esta página.')


@login_required
@never_cache
def conferencia(request):
    exigir_equipe(request.user)
    pedidos = PedidoFicticio.objects.select_related('aluno').order_by('aluno__username')
    return render(request, 'alunos/conferencia.html', {'pedidos': pedidos})


@login_required
@require_http_methods(['GET', 'POST'])
@never_cache
def atualizar_conferencia(request, pedido_id):
    exigir_equipe(request.user)
    with transaction.atomic():
        pedido = get_object_or_404(PedidoFicticio.objects.select_for_update().select_related('aluno'), pk=pedido_id)
        if pedido.liberado_em:
            return render(request, 'alunos/pedido_liberado.html', {'pedido': pedido})
        if request.method == 'POST':
            acao = request.POST.get('acao')
            if acao not in ('salvar', 'liberar'):
                raise PermissionDenied('Ação inválida.')
            form = ConferenciaFicticiaForm(request.POST, instance=pedido)
            if form.is_valid():
                if acao == 'liberar':
                    if Acesso.objects.filter(aluno=pedido.aluno).exists():
                        form.add_error(None, 'Esta conta já possui um acesso registrado; não será renovado automaticamente.')
                    else:
                        inicio = timezone.localdate()
                        try:
                            fim = inicio.replace(year=inicio.year + 2)
                        except ValueError:
                            fim = inicio.replace(year=inicio.year + 2, day=28)
                        Acesso.objects.create(aluno=pedido.aluno, inicio=inicio, fim_exclusivo=fim)
                        pedido.liberado_em = timezone.now()
                if not form.errors:
                    form.save()
                    return redirect('conferencia')
        else:
            form = ConferenciaFicticiaForm(instance=pedido)
        return render(request, 'alunos/pedido.html', {'pedido': pedido, 'form': form})


@login_required
@require_http_methods(['GET', 'POST'])
def confirmacao_email(request, pedido_id):
    exigir_equipe(request.user)
    pedido = get_object_or_404(PedidoFicticio.objects.select_related('aluno'), pk=pedido_id)
    try:
        endereco = email_ficticio.endereco(pedido)
    except ValueError:
        raise Http404 from None
    mensagem = ''
    if request.method == 'POST':
        acao = request.POST.get('acao')
        if acao == 'emitir':
            try:
                email_ficticio.emitir(pedido)
                mensagem = 'Código criado na caixa fictícia. Nenhum e-mail foi enviado.'
            except ValueError as erro:
                mensagem = str(erro)
        elif acao == 'confirmar':
            codigo = request.POST.get('codigo', '')
            mensagem = ('Código fictício confirmado. Volte ao pedido para concluir a conferência.'
                        if email_ficticio.confirmar(pedido, codigo)
                        else 'Código inválido, vencido ou já utilizado.')
        else:
            raise PermissionDenied('Ação inválida.')
    resposta = render(request, 'alunos/confirmacao_email.html', {
        'pedido': pedido, 'endereco': endereco, 'confirmado': email_ficticio.confirmado(pedido), 'mensagem': mensagem,
    })
    resposta['Cache-Control'] = 'no-store'
    return resposta


@login_required
def caixa_ficticia(request, pedido_id):
    exigir_equipe(request.user)
    pedido = get_object_or_404(PedidoFicticio.objects.select_related('aluno'), pk=pedido_id)
    try:
        endereco = email_ficticio.endereco(pedido)
        codigo = email_ficticio.ler_caixa(pedido)
    except ValueError:
        raise Http404 from None
    resposta = render(request, 'alunos/caixa_ficticia.html', {'pedido': pedido, 'endereco': endereco, 'codigo': codigo})
    resposta['Cache-Control'] = 'no-store'
    return resposta
