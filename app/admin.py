from django.contrib import admin
from .models import *


@admin.register(Equipe)
class EquipeAdmin(admin.ModelAdmin):
    list_display = ('id_equipe', 'nome')
    search_fields = ('nome',)


@admin.register(Projeto)
class ProjetoAdmin(admin.ModelAdmin):
    list_display = (
        'id_projeto',
        'nome',
        'status',
        'progresso',
        'data_inicio',
        'data_fim',
        'id_equipe',
    )
    list_filter = ('status', 'id_equipe', 'data_inicio')
    search_fields = ('nome', 'descricao')


@admin.register(EtapaGERSI)
class EtapaGERSIAdmin(admin.ModelAdmin):
    list_display = (
        'id_etapa',
        'nome_etapa',
        'id_projeto',
        'ordem',
        'status',
        'progresso',
    )
    list_filter = ('status', 'id_projeto')
    search_fields = ('nome_etapa', 'descricao')


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = (
        'id_usuario',
        'nome',
        'email',
        'tipo_usuario',
        'id_equipe',
        'data_cadastro',
    )
    list_filter = ('tipo_usuario', 'id_equipe')
    search_fields = ('nome', 'email')


@admin.register(ParticipacaoProjeto)
class ParticipacaoProjetoAdmin(admin.ModelAdmin):
    list_display = (
        'id_participacao',
        'id_usuario',
        'id_projeto',
        'papel',
        'data_entrada',
    )
    list_filter = ('papel', 'id_projeto')
    search_fields = ('id_usuario__nome', 'id_projeto__nome', 'papel')


@admin.register(Tarefa)
class TarefaAdmin(admin.ModelAdmin):
    list_display = (
        'id_tarefa',
        'titulo',
        'id_projeto',
        'id_usuario_responsavel',
        'prioridade',
        'status',
        'prazo',
    )
    list_filter = ('status', 'prioridade', 'id_projeto')
    search_fields = ('titulo', 'descricao')


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('id_feedback', 'id_usuario', 'data_envio')
    list_filter = ('data_envio',)
    search_fields = ('comentario', 'id_usuario__nome')


@admin.register(Artefato)
class ArtefatoAdmin(admin.ModelAdmin):
    list_display = (
        'id_artefato',
        'nome',
        'tipo',
        'id_etapa',
        'id_usuario',
        'data_upload',
    )
    list_filter = ('tipo', 'data_upload', 'id_etapa')
    search_fields = ('nome', 'caminho_arquivo')


@admin.register(Questionario)
class QuestionarioAdmin(admin.ModelAdmin):
    list_display = ('id_questionario', 'tipo', 'data_aplicacao')
    list_filter = ('tipo', 'data_aplicacao')
    search_fields = ('tipo', 'descricao')


@admin.register(Resposta)
class RespostaAdmin(admin.ModelAdmin):
    list_display = (
        'id_resposta',
        'id_questionario',
        'id_usuario',
        'valor_resposta',
    )
    list_filter = ('id_questionario',)
    search_fields = ('pergunta', 'valor_resposta', 'comentario')