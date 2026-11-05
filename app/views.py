from django.shortcuts import render
from .models import *

def index(request):
    # 1. Contagens gerais para os cards
    total_projetos = Projeto.objects.count()
    total_tarefas = Tarefa.objects.count()
    total_equipes = Equipe.objects.count()
    total_usuarios = Usuario.objects.count()

    # 2. Busca de projetos trazendo os dados de Equipe
    projetos = Projeto.objects.select_related('id_equipe').all().order_by('-data_inicio')[:5]

    # 3. Busca segura de tarefas pendentes ignorando case-sensitive e evitando erros com 'prazo' nulo
    tarefas_pendentes = Tarefa.objects.select_related(
        'id_projeto', 
        'id_usuario_responsavel'
    ).exclude(
        status__iexact='Concluído'
    ).exclude(
        status__iexact='Concluido'
    ).order_by('prazo')[:5]

    # 4. Busca de etapas
    ultimas_etapas = EtapaGERSI.objects.select_related('id_projeto').all().order_by('ordem')[:5]

    context = {
        'total_projetos': total_projetos,
        'total_tarefas': total_tarefas,
        'total_equipes': total_equipes,
        'total_usuarios': total_usuarios,
        'projetos': projetos,
        'tarefas_pendentes': tarefas_pendentes,
        'ultimas_etapas': ultimas_etapas,
    }

    return render(request, 'index.html', context)