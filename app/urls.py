from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),

    # Projetos e Etapas GERSI
    path('projetos/', views.projetos_lista, name='projetos_lista'),
    path('projetos/novo/', views.projeto_criar, name='projeto_criar'),
    path('projetos/<int:pk>/', views.projeto_detalhe, name='projeto_detalhe'),
    path('projetos/<int:pk>/editar/', views.projeto_editar, name='projeto_editar'),
    path('projetos/<int:pk>/excluir/', views.projeto_excluir, name='projeto_excluir'),

    path('etapas/nova/', views.etapa_criar, name='etapa_criar'),
    path('projetos/<int:projeto_pk>/etapas/nova/', views.etapa_criar, name='projeto_etapa_criar'),
    path('etapas/<int:pk>/editar/', views.etapa_editar, name='etapa_editar'),
    path('etapas/<int:pk>/excluir/', views.etapa_excluir, name='etapa_excluir'),

    path('projetos/<int:projeto_pk>/participacao/nova/', views.participacao_criar, name='participacao_criar'),
    path('participacao/<int:pk>/excluir/', views.participacao_excluir, name='participacao_excluir'),

    # Tarefas
    path('tarefas/', views.tarefas_lista, name='tarefas_lista'),
    path('tarefas/nova/', views.tarefa_criar, name='tarefa_criar'),
    path('tarefas/<int:pk>/editar/', views.tarefa_editar, name='tarefa_editar'),
    path('tarefas/<int:pk>/concluir/', views.tarefa_concluir, name='tarefa_concluir'),
    path('tarefas/<int:pk>/excluir/', views.tarefa_excluir, name='tarefa_excluir'),

    # Equipes e Usuários
    path('equipes-usuarios/', views.equipes_usuarios, name='equipes_usuarios'),
    path('equipes/nova/', views.equipe_criar, name='equipe_criar'),
    path('equipes/<int:pk>/editar/', views.equipe_editar, name='equipe_editar'),
    path('equipes/<int:pk>/excluir/', views.equipe_excluir, name='equipe_excluir'),

    path('usuarios/novo/', views.usuario_criar, name='usuario_criar'),
    path('usuarios/<int:pk>/editar/', views.usuario_editar, name='usuario_editar'),
    path('usuarios/<int:pk>/excluir/', views.usuario_excluir, name='usuario_excluir'),

    # Artefatos
    path('artefatos/', views.artefatos_lista, name='artefatos_lista'),
    path('artefatos/novo/', views.artefato_criar, name='artefato_criar'),
    path('artefatos/<int:pk>/editar/', views.artefato_editar, name='artefato_editar'),
    path('artefatos/<int:pk>/excluir/', views.artefato_excluir, name='artefato_excluir'),

    # Questionários e Respostas
    path('questionarios/', views.questionarios_lista, name='questionarios_lista'),
    path('questionarios/novo/', views.questionario_criar, name='questionario_criar'),
    path('questionarios/<int:pk>/', views.questionario_detalhe, name='questionario_detalhe'),
    path('questionarios/<int:pk>/editar/', views.questionario_editar, name='questionario_editar'),
    path('questionarios/<int:pk>/excluir/', views.questionario_excluir, name='questionario_excluir'),

    path('questionarios/<int:questionario_pk>/responder/', views.resposta_criar, name='resposta_criar'),
    path('respostas/<int:pk>/excluir/', views.resposta_excluir, name='resposta_excluir'),
    path('login/', views.login_view, name='login'),
    path('cadastro/', views.registro_view, name='registro'),
    path('logout/', views.logout_view, name='logout'),
    path('projetos/comentarios/<int:pk>/excluir/', views.comentario_projeto_excluir, name='comentario_projeto_excluir'),
    path('equipes/membros/<int:pk>/remover/', views.equipe_remover_membro, name='equipe_remover_membro'),
]