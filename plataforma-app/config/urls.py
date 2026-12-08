from django.contrib.auth import views as auth_views
from django.urls import path
from alunos import views

urlpatterns = [
    path('entrar/', auth_views.LoginView.as_view(template_name='alunos/entrar.html'), name='login'),
    path('sair/', auth_views.LogoutView.as_view(), name='logout'),
    path('', views.inicio, name='inicio'),
    path('aula/<int:numero>/', views.aula, name='aula'),
    path('aula/<int:numero>/praticar/', views.praticar, name='praticar'),
    path('previa/<path:arquivo>', views.previa, name='previa'),
    path('integracao-previa.js', views.integracao_previa, name='integracao_previa'),
    path('api/progresso/', views.api_progresso, name='api_progresso'),
    path('conferencia/', views.conferencia, name='conferencia'),
    path('conferencia/<int:pedido_id>/', views.atualizar_conferencia, name='atualizar_conferencia'),
    path('conferencia/<int:pedido_id>/email/', views.confirmacao_email, name='confirmacao_email'),
    path('conferencia/<int:pedido_id>/caixa/', views.caixa_ficticia, name='caixa_ficticia'),
]
