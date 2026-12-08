from functools import wraps
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from django.db.models import Q
from .models import (
    Equipe, Projeto, EtapaGERSI, Usuario, ParticipacaoProjeto,
    Tarefa, Feedback, Artefato, Questionario, Resposta
)
from .forms import (
    EquipeForm, ProjetoForm, EtapaGERSIForm, UsuarioForm, ParticipacaoProjetoForm,
    TarefaForm, FeedbackForm, ArtefatoForm, QuestionarioForm, RespostaForm,
    LoginForm, RegistroForm, MensagemEquipe, ComentarioProjeto, AdicionarMembroEquipeForm,
    MensagemEquipeForm, ComentarioProjetoForm
)


# ==========================================
# DECORADOR DE AUTENTICAÇÃO E HELPERS
# ==========================================

def login_obrigatorio(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        usuario_id = request.session.get('usuario_id')
        if not usuario_id:
            messages.error(request, 'Faça login para acessar o sistema.')
            return redirect('login')
        usuario = Usuario.objects.filter(pk=usuario_id).select_related('id_equipe').first()
        if not usuario:
            request.session.flush()
            return redirect('login')
        request.usuario_logado = usuario
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def get_projetos_do_usuario(usuario):
    """Retorna projetos da equipe do usuário OU projetos onde ele participa diretamente."""
    filtro = Q(participacoes__id_usuario=usuario)
    if usuario.id_equipe:
        filtro |= Q(id_equipe=usuario.id_equipe)
    return Projeto.objects.filter(filtro).select_related('id_equipe').distinct()


# ==========================================
# AUTENTICAÇÃO (LOGIN, CADASTRO, LOGOUT)
# ==========================================

def login_view(request):
    if request.session.get('usuario_id'):
        return redirect('index')

    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        email = form.cleaned_data['email']
        senha = form.cleaned_data['senha']
        usuario = Usuario.objects.filter(email=email).first()

        if usuario and (check_password(senha, usuario.senha) or usuario.senha == senha):
            request.session['usuario_id'] = usuario.id_usuario
            request.session['usuario_nome'] = usuario.nome
            request.session['usuario_tipo'] = usuario.tipo_usuario or 'Membro'
            messages.success(request, f'Bem-vindo(a), {usuario.nome}!')
            return redirect('index')
        else:
            messages.error(request, 'E-mail ou senha inválidos.')

    return render(request, 'gersi/login.html', {'form': form})


def registro_view(request):
    if request.session.get('usuario_id'):
        return redirect('index')

    form = RegistroForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        usuario = form.save(commit=False)
        usuario.senha = make_password(form.cleaned_data['senha'])
        usuario.tipo_usuario = 'Membro'
        usuario.save()

        request.session['usuario_id'] = usuario.id_usuario
        request.session['usuario_nome'] = usuario.nome
        request.session['usuario_tipo'] = usuario.tipo_usuario
        messages.success(request, 'Cadastro realizado com sucesso!')
        return redirect('index')

    return render(request, 'gersi/registro.html', {'form': form})


def logout_view(request):
    request.session.flush()
    messages.success(request, 'Você saiu do sistema.')
    return redirect('login')


# ==========================================
# DASHBOARD
# ==========================================

@login_obrigatorio
def index(request):
    usuario = request.usuario_logado
    meus_projetos = get_projetos_do_usuario(usuario).order_by('-id_projeto')

    minhas_tarefas = Tarefa.objects.filter(
        Q(id_projeto__in=meus_projetos) | Q(id_usuario_responsavel=usuario)
    ).select_related('id_projeto', 'id_usuario_responsavel').distinct().order_by('-id_tarefa')

    projetos_recentes = meus_projetos[:5]
    for projeto in projetos_recentes:
        projeto.progresso_largura = int(projeto.progresso or 0)

    total_equipes = 1 if usuario.id_equipe else 0
    if usuario.id_equipe:
        total_usuarios = Usuario.objects.filter(id_equipe=usuario.id_equipe).count()
    else:
        total_usuarios = 1

    context = {
        'total_projetos': meus_projetos.count(),
        'total_tarefas': minhas_tarefas.exclude(status='Concluída').count(),
        'total_equipes': total_equipes,
        'total_usuarios': total_usuarios,
        'projetos': projetos_recentes,
        'tarefas': minhas_tarefas[:5],
    }
    return render(request, 'index.html', context)


# ==========================================
# PROJETOS, ETAPAS GERSI E PARTICIPAÇÕES
# ==========================================

@login_obrigatorio
def projetos_lista(request):
    usuario = request.usuario_logado
    status_filtro = request.GET.get('status', '')
    projetos = get_projetos_do_usuario(usuario).order_by('-id_projeto')

    if status_filtro:
        projetos = projetos.filter(status=status_filtro)

    for p in projetos:
        p.progresso_largura = int(p.progresso or 0)

    return render(request, 'gersi/projetos_lista.html', {
        'projetos': projetos,
        'status_filtro': status_filtro,
    })


@login_obrigatorio
def projeto_detalhe(request, pk):
    usuario = request.usuario_logado
    projetos_permitidos = get_projetos_do_usuario(usuario)
    projeto = get_object_or_404(projetos_permitidos, pk=pk)

    # Processa novo comentário no projeto
    comentario_form = ComentarioProjetoForm(request.POST or None)
    if request.method == 'POST' and comentario_form.is_valid():
        comentario = comentario_form.save(commit=False)
        comentario.id_projeto = projeto
        comentario.id_usuario = usuario
        comentario.save()
        messages.success(request, 'Comentário publicado no projeto!')
        return redirect('projeto_detalhe', pk=projeto.pk)

    projeto.progresso_largura = int(projeto.progresso or 0)
    etapas = projeto.etapas.all().order_by('ordem')
    for etapa in etapas:
        etapa.progresso_largura = int(etapa.progresso or 0)

    participacoes = projeto.participacoes.all().select_related('id_usuario')
    tarefas = projeto.tarefas.all().select_related('id_usuario_responsavel').order_by('-id_tarefa')
    artefatos = Artefato.objects.filter(id_etapa__id_projeto=projeto).select_related('id_etapa', 'id_usuario')
    comentarios = projeto.comentarios.all().select_related('id_usuario').order_by('-data_envio')

    return render(request, 'gersi/projeto_detalhe.html', {
        'projeto': projeto,
        'etapas': etapas,
        'participacoes': participacoes,
        'tarefas': tarefas,
        'artefatos': artefatos,
        'comentarios': comentarios,
        'comentario_form': comentario_form,
    })

@login_obrigatorio
def comentario_projeto_excluir(request, pk):
    usuario = request.usuario_logado
    comentario = get_object_or_404(ComentarioProjeto, pk=pk, id_usuario=usuario)
    projeto_pk = comentario.id_projeto.pk
    if request.method == 'POST':
        comentario.delete()
        messages.success(request, 'Comentário removido.')
        return redirect('projeto_detalhe', pk=projeto_pk)
    return render(request, 'gersi/confirmar_exclusao.html', {
        'objeto': comentario.texto[:50],
        'tipo': 'Comentário',
        'url_cancelar': 'projeto_detalhe',
        'pk_cancelar': projeto_pk,
    })


@login_obrigatorio
def projeto_criar(request):
    usuario = request.usuario_logado
    initial = {'id_equipe': usuario.id_equipe} if usuario.id_equipe else {}
    form = ProjetoForm(request.POST or None, initial=initial)

    # Limita o select de equipes à equipe do usuário (se ele tiver uma)
    if usuario.id_equipe:
        form.fields['id_equipe'].queryset = Equipe.objects.filter(pk=usuario.id_equipe.pk)
    else:
        form.fields['id_equipe'].queryset = Equipe.objects.none()

    if form.is_valid():
        projeto = form.save()
        # Garante que o criador participe do projeto mesmo que ainda não tenha equipe
        ParticipacaoProjeto.objects.get_or_create(
            id_usuario=usuario,
            id_projeto=projeto,
            defaults={'papel': 'Criador / Líder'}
        )
        messages.success(request, 'Projeto criado com sucesso!')
        return redirect('projeto_detalhe', pk=projeto.pk)
    return render(request, 'gersi/projeto_form.html', {'form': form, 'titulo': 'Novo Projeto'})


@login_obrigatorio
def projeto_editar(request, pk):
    usuario = request.usuario_logado
    projeto = get_object_or_404(get_projetos_do_usuario(usuario), pk=pk)
    form = ProjetoForm(request.POST or None, instance=projeto)
    if usuario.id_equipe:
        form.fields['id_equipe'].queryset = Equipe.objects.filter(pk=usuario.id_equipe.pk)

    if form.is_valid():
        form.save()
        messages.success(request, 'Projeto atualizado com sucesso!')
        return redirect('projeto_detalhe', pk=projeto.pk)
    return render(request, 'gersi/projeto_form.html', {'form': form, 'titulo': f'Editar Projeto: {projeto.nome}'})


@login_obrigatorio
def projeto_excluir(request, pk):
    usuario = request.usuario_logado
    projeto = get_object_or_404(get_projetos_do_usuario(usuario), pk=pk)
    if request.method == 'POST':
        projeto.delete()
        messages.success(request, 'Projeto excluído com sucesso!')
        return redirect('projetos_lista')
    return render(request, 'gersi/confirmar_exclusao.html', {
        'objeto': projeto.nome,
        'tipo': 'Projeto',
        'url_cancelar': 'projeto_detalhe',
        'pk_cancelar': projeto.pk,
    })


# --- Etapas GERSI ---

@login_obrigatorio
def etapa_criar(request, projeto_pk=None):
    usuario = request.usuario_logado
    projetos_permitidos = get_projetos_do_usuario(usuario)
    initial = {'id_projeto': projeto_pk} if projeto_pk else {}
    form = EtapaGERSIForm(request.POST or None, initial=initial)
    form.fields['id_projeto'].queryset = projetos_permitidos

    if form.is_valid():
        etapa = form.save()
        messages.success(request, 'Etapa GERSI adicionada com sucesso!')
        return redirect('projeto_detalhe', pk=etapa.id_projeto.pk)
    return render(request, 'gersi/etapa_form.html', {'form': form, 'titulo': 'Nova Etapa GERSI'})


@login_obrigatorio
def etapa_editar(request, pk):
    usuario = request.usuario_logado
    etapa = get_object_or_404(EtapaGERSI, pk=pk, id_projeto__in=get_projetos_do_usuario(usuario))
    form = EtapaGERSIForm(request.POST or None, instance=etapa)
    form.fields['id_projeto'].queryset = get_projetos_do_usuario(usuario)

    if form.is_valid():
        etapa = form.save()
        messages.success(request, 'Etapa GERSI atualizada!')
        return redirect('projeto_detalhe', pk=etapa.id_projeto.pk)
    return render(request, 'gersi/etapa_form.html', {'form': form, 'titulo': f'Editar Etapa: {etapa.nome_etapa}'})


@login_obrigatorio
def etapa_excluir(request, pk):
    usuario = request.usuario_logado
    etapa = get_object_or_404(EtapaGERSI, pk=pk, id_projeto__in=get_projetos_do_usuario(usuario))
    projeto_pk = etapa.id_projeto.pk
    if request.method == 'POST':
        etapa.delete()
        messages.success(request, 'Etapa excluída!')
        return redirect('projeto_detalhe', pk=projeto_pk)
    return render(request, 'gersi/confirmar_exclusao.html', {
        'objeto': etapa.nome_etapa,
        'tipo': 'Etapa GERSI',
        'url_cancelar': 'projeto_detalhe',
        'pk_cancelar': projeto_pk,
    })


# --- Participação no Projeto ---

@login_obrigatorio
def participacao_criar(request, projeto_pk):
    usuario = request.usuario_logado
    projeto = get_object_or_404(get_projetos_do_usuario(usuario), pk=projeto_pk)
    form = ParticipacaoProjetoForm(request.POST or None, initial={'id_projeto': projeto})
    form.fields['id_projeto'].queryset = Projeto.objects.filter(pk=projeto.pk)

    if usuario.id_equipe:
        form.fields['id_usuario'].queryset = Usuario.objects.filter(id_equipe=usuario.id_equipe)
    else:
        form.fields['id_usuario'].queryset = Usuario.objects.filter(pk=usuario.pk)

    if form.is_valid():
        form.save()
        messages.success(request, 'Membro alocado ao projeto!')
        return redirect('projeto_detalhe', pk=projeto.pk)
    return render(request, 'gersi/participacao_form.html', {'form': form, 'projeto': projeto})


@login_obrigatorio
def participacao_excluir(request, pk):
    usuario = request.usuario_logado
    participacao = get_object_or_404(ParticipacaoProjeto, pk=pk, id_projeto__in=get_projetos_do_usuario(usuario))
    projeto_pk = participacao.id_projeto.pk
    if request.method == 'POST':
        participacao.delete()
        messages.success(request, 'Participação removida do projeto.')
        return redirect('projeto_detalhe', pk=projeto_pk)
    return render(request, 'gersi/confirmar_exclusao.html', {
        'objeto': f"{participacao.id_usuario.nome} ({participacao.papel or 'Membro'})",
        'tipo': 'Participação no Projeto',
        'url_cancelar': 'projeto_detalhe',
        'pk_cancelar': projeto_pk,
    })


# ==========================================
# TAREFAS
# ==========================================

@login_obrigatorio
def tarefas_lista(request):
    usuario = request.usuario_logado
    meus_projetos = get_projetos_do_usuario(usuario)
    status_filtro = request.GET.get('status', '')
    prioridade_filtro = request.GET.get('prioridade', '')

    tarefas = Tarefa.objects.filter(
        Q(id_projeto__in=meus_projetos) | Q(id_usuario_responsavel=usuario)
    ).select_related('id_projeto', 'id_usuario_responsavel').distinct().order_by('-id_tarefa')

    if status_filtro:
        tarefas = tarefas.filter(status=status_filtro)
    if prioridade_filtro:
        tarefas = tarefas.filter(prioridade=prioridade_filtro)

    return render(request, 'gersi/tarefas_lista.html', {
        'tarefas': tarefas,
        'status_filtro': status_filtro,
        'prioridade_filtro': prioridade_filtro,
    })


@login_obrigatorio
def tarefa_criar(request):
    usuario = request.usuario_logado
    meus_projetos = get_projetos_do_usuario(usuario)
    projeto_pk = request.GET.get('projeto')
    initial = {'id_projeto': projeto_pk, 'id_usuario_responsavel': usuario} if projeto_pk else {'id_usuario_responsavel': usuario}

    form = TarefaForm(request.POST or None, initial=initial)
    form.fields['id_projeto'].queryset = meus_projetos
    if usuario.id_equipe:
        form.fields['id_usuario_responsavel'].queryset = Usuario.objects.filter(id_equipe=usuario.id_equipe)
    else:
        form.fields['id_usuario_responsavel'].queryset = Usuario.objects.filter(pk=usuario.pk)

    if form.is_valid():
        form.save()
        messages.success(request, 'Tarefa cadastrada com sucesso!')
        return redirect('tarefas_lista')
    return render(request, 'gersi/tarefa_form.html', {'form': form, 'titulo': 'Nova Tarefa'})


@login_obrigatorio
def tarefa_editar(request, pk):
    usuario = request.usuario_logado
    meus_projetos = get_projetos_do_usuario(usuario)
    tarefa = get_object_or_404(
        Tarefa.objects.filter(Q(id_projeto__in=meus_projetos) | Q(id_usuario_responsavel=usuario)).distinct(),
        pk=pk
    )
    form = TarefaForm(request.POST or None, instance=tarefa)
    form.fields['id_projeto'].queryset = meus_projetos
    if usuario.id_equipe:
        form.fields['id_usuario_responsavel'].queryset = Usuario.objects.filter(id_equipe=usuario.id_equipe)
    else:
        form.fields['id_usuario_responsavel'].queryset = Usuario.objects.filter(pk=usuario.pk)

    if form.is_valid():
        form.save()
        messages.success(request, 'Tarefa atualizada!')
        return redirect('tarefas_lista')
    return render(request, 'gersi/tarefa_form.html', {'form': form, 'titulo': f'Editar Tarefa: {tarefa.titulo}'})


@login_obrigatorio
def tarefa_concluir(request, pk):
    usuario = request.usuario_logado
    meus_projetos = get_projetos_do_usuario(usuario)
    tarefa = get_object_or_404(
        Tarefa.objects.filter(Q(id_projeto__in=meus_projetos) | Q(id_usuario_responsavel=usuario)).distinct(),
        pk=pk
    )
    tarefa.status = 'Concluída' if tarefa.status != 'Concluída' else 'Em Andamento'
    tarefa.save()
    messages.success(request, f'Status da tarefa alterado para "{tarefa.status}".')
    return redirect(request.META.get('HTTP_REFERER', 'tarefas_lista'))


@login_obrigatorio
def tarefa_excluir(request, pk):
    usuario = request.usuario_logado
    meus_projetos = get_projetos_do_usuario(usuario)
    tarefa = get_object_or_404(
        Tarefa.objects.filter(Q(id_projeto__in=meus_projetos) | Q(id_usuario_responsavel=usuario)).distinct(),
        pk=pk
    )
    if request.method == 'POST':
        tarefa.delete()
        messages.success(request, 'Tarefa excluída!')
        return redirect('tarefas_lista')
    return render(request, 'gersi/confirmar_exclusao.html', {
        'objeto': tarefa.titulo,
        'tipo': 'Tarefa',
        'url_cancelar': 'tarefas_lista',
    })


# ==========================================
# EQUIPES, USUÁRIOS E FEEDBACKS
# ==========================================

@login_obrigatorio
def equipes_usuarios(request):
    usuario = request.usuario_logado
    membro_form = AdicionarMembroEquipeForm()
    mensagem_form = MensagemEquipeForm()
    feedback_form = FeedbackForm(initial={'id_usuario': usuario})
    feedback_form.fields['id_usuario'].queryset = Usuario.objects.filter(pk=usuario.pk)

    if request.method == 'POST':
        acao = request.POST.get('acao')

        if acao == 'enviar_mensagem' and usuario.id_equipe:
            mensagem_form = MensagemEquipeForm(request.POST)
            if mensagem_form.is_valid():
                msg = mensagem_form.save(commit=False)
                msg.id_equipe = usuario.id_equipe
                msg.id_usuario = usuario
                msg.save()
                return redirect('equipes_usuarios')

        elif acao == 'adicionar_membro' and usuario.id_equipe:
            membro_form = AdicionarMembroEquipeForm(request.POST)
            if membro_form.is_valid():
                email_alvo = membro_form.cleaned_data['email']
                colega = Usuario.objects.filter(email=email_alvo).first()
                if not colega:
                    messages.error(request, 'Nenhum usuário cadastrado com este e-mail.')
                elif colega.id_equipe == usuario.id_equipe:
                    messages.error(request, 'Este usuário já faz parte da sua equipe.')
                else:
                    colega.id_equipe = usuario.id_equipe
                    colega.save()
                    messages.success(request, f'{colega.nome} foi adicionado(a) à equipe {usuario.id_equipe.nome}!')
                return redirect('equipes_usuarios')

        elif acao == 'enviar_feedback':
            feedback_form = FeedbackForm(request.POST)
            if feedback_form.is_valid():
                fb = feedback_form.save(commit=False)
                fb.id_usuario = usuario
                fb.save()
                messages.success(request, 'Feedback registrado com sucesso!')
                return redirect('equipes_usuarios')

    if usuario.id_equipe:
        equipes = Equipe.objects.filter(pk=usuario.id_equipe.pk).prefetch_related('usuarios', 'projetos')
        usuarios = Usuario.objects.filter(id_equipe=usuario.id_equipe).select_related('id_equipe').order_by('nome')
        feedbacks = Feedback.objects.filter(id_usuario__id_equipe=usuario.id_equipe).select_related('id_usuario').order_by('-data_envio', '-id_feedback')[:10]
        mensagens_chat = MensagemEquipe.objects.filter(id_equipe=usuario.id_equipe).select_related('id_usuario').order_by('data_envio')[:50]
    else:
        equipes = Equipe.objects.none()
        usuarios = Usuario.objects.filter(pk=usuario.pk).select_related('id_equipe')
        feedbacks = Feedback.objects.filter(id_usuario=usuario).select_related('id_usuario').order_by('-data_envio', '-id_feedback')[:10]
        mensagens_chat = []

    return render(request, 'gersi/equipes_usuarios.html', {
        'equipes': equipes,
        'usuarios': usuarios,
        'feedbacks': feedbacks,
        'feedback_form': feedback_form,
        'membro_form': membro_form,
        'mensagem_form': mensagem_form,
        'mensagens_chat': mensagens_chat,
    })


@login_obrigatorio
def equipe_remover_membro(request, pk):
    usuario_logado = request.usuario_logado
    if not usuario_logado.id_equipe:
        return redirect('equipes_usuarios')

    colega = get_object_or_404(Usuario, pk=pk, id_equipe=usuario_logado.id_equipe)
    if request.method == 'POST':
        colega.id_equipe = None
        colega.save()
        messages.success(request, f'{colega.nome} foi removido(a) da equipe.')
        return redirect('equipes_usuarios')
    return render(request, 'gersi/confirmar_exclusao.html', {
        'objeto': f"{colega.nome} da equipe {usuario_logado.id_equipe.nome}",
        'tipo': 'Vínculo de Equipe',
        'url_cancelar': 'equipes_usuarios',
    })

@login_obrigatorio
def equipe_criar(request):
    usuario = request.usuario_logado
    form = EquipeForm(request.POST or None)
    if form.is_valid():
        nova_equipe = form.save()
        # Vincula automaticamente o usuário criador à nova equipe caso ele esteja sem equipe
        if not usuario.id_equipe:
            usuario.id_equipe = nova_equipe
            usuario.save()
        messages.success(request, 'Equipe criada e vinculada ao seu perfil!')
        return redirect('equipes_usuarios')
    return render(request, 'gersi/equipe_form.html', {'form': form, 'titulo': 'Nova Equipe'})


@login_obrigatorio
def equipe_editar(request, pk):
    usuario = request.usuario_logado
    if not usuario.id_equipe or usuario.id_equipe.pk != pk:
        messages.error(request, 'Você só pode editar a sua própria equipe.')
        return redirect('equipes_usuarios')

    equipe = get_object_or_404(Equipe, pk=pk)
    form = EquipeForm(request.POST or None, instance=equipe)
    if form.is_valid():
        form.save()
        messages.success(request, 'Equipe atualizada!')
        return redirect('equipes_usuarios')
    return render(request, 'gersi/equipe_form.html', {'form': form, 'titulo': f'Editar Equipe: {equipe.nome}'})


@login_obrigatorio
def equipe_excluir(request, pk):
    usuario = request.usuario_logado
    if not usuario.id_equipe or usuario.id_equipe.pk != pk:
        messages.error(request, 'Você só pode excluir a sua própria equipe.')
        return redirect('equipes_usuarios')

    equipe = get_object_or_404(Equipe, pk=pk)
    if request.method == 'POST':
        equipe.delete()
        messages.success(request, 'Equipe excluída!')
        return redirect('equipes_usuarios')
    return render(request, 'gersi/confirmar_exclusao.html', {
        'objeto': equipe.nome,
        'tipo': 'Equipe',
        'url_cancelar': 'equipes_usuarios',
    })


@login_obrigatorio
def usuario_criar(request):
    usuario_logado = request.usuario_logado
    form = UsuarioForm(request.POST or None, initial={'id_equipe': usuario_logado.id_equipe})
    if usuario_logado.id_equipe:
        form.fields['id_equipe'].queryset = Equipe.objects.filter(pk=usuario_logado.id_equipe.pk)

    if form.is_valid():
        novo_usuario = form.save(commit=False)
        novo_usuario.senha = make_password(form.cleaned_data['senha'])
        novo_usuario.save()
        messages.success(request, 'Usuário cadastrado!')
        return redirect('equipes_usuarios')
    return render(request, 'gersi/usuario_form.html', {'form': form, 'titulo': 'Novo Usuário'})


@login_obrigatorio
def usuario_editar(request, pk):
    usuario_logado = request.usuario_logado
    if usuario_logado.id_equipe:
        alvo = get_object_or_404(Usuario, pk=pk, id_equipe=usuario_logado.id_equipe)
    else:
        if pk != usuario_logado.pk:
            messages.error(request, 'Você não tem permissão para alterar este usuário.')
            return redirect('equipes_usuarios')
        alvo = usuario_logadosenha_antiga = alvo.senha
    form = UsuarioForm(request.POST or None, instance=alvo)
    if form.is_valid():
        u = form.save(commit=False)
        if form.cleaned_data['senha'] != senha_antiga:
            u.senha = make_password(form.cleaned_data['senha'])
        u.save()
        messages.success(request, 'Usuário atualizado!')
        return redirect('equipes_usuarios')
    return render(request, 'gersi/usuario_form.html', {'form': form, 'titulo': f'Editar Usuário: {alvo.nome}'})


@login_obrigatorio
def usuario_excluir(request, pk):
    usuario_logado = request.usuario_logado
    if usuario_logado.id_equipe:
        alvo = get_object_or_404(Usuario, pk=pk, id_equipe=usuario_logado.id_equipe)
    else:
        if pk != usuario_logado.pk:
            messages.error(request, 'Você não tem permissão para excluir este usuário.')
            return redirect('equipes_usuarios')
        alvo = usuario_logado

    if request.method == 'POST':
        alvo.delete()
        if alvo.pk == usuario_logado.pk:
            request.session.flush()
            return redirect('login')
        messages.success(request, 'Usuário excluído!')
        return redirect('equipes_usuarios')
    return render(request, 'gersi/confirmar_exclusao.html', {
        'objeto': alvo.nome,
        'tipo': 'Usuário',
        'url_cancelar': 'equipes_usuarios',
    })


# ==========================================
# ARTEFATOS
# ==========================================

@login_obrigatorio
def artefatos_lista(request):
    usuario = request.usuario_logado
    meus_projetos = get_projetos_do_usuario(usuario)

    artefatos = Artefato.objects.filter(
        Q(id_etapa__id_projeto__in=meus_projetos) | Q(id_usuario=usuario)
    ).select_related('id_etapa', 'id_etapa__id_projeto', 'id_usuario').distinct().order_by('-data_upload', '-id_artefato')

    return render(request, 'gersi/artefatos_lista.html', {'artefatos': artefatos})


@login_obrigatorio
def artefato_criar(request):
    usuario = request.usuario_logado
    meus_projetos = get_projetos_do_usuario(usuario)
    etapa_pk = request.GET.get('etapa')
    initial = {'id_etapa': etapa_pk, 'id_usuario': usuario} if etapa_pk else {'id_usuario': usuario}

    form = ArtefatoForm(request.POST or None, initial=initial)
    form.fields['id_etapa'].queryset = EtapaGERSI.objects.filter(id_projeto__in=meus_projetos)
    form.fields['id_usuario'].queryset = Usuario.objects.filter(pk=usuario.pk)

    if form.is_valid():
        artefato = form.save(commit=False)
        artefato.id_usuario = usuario
        artefato.save()
        messages.success(request, 'Artefato registrado com sucesso!')
        return redirect('artefatos_lista')
    return render(request, 'gersi/artefato_form.html', {'form': form, 'titulo': 'Novo Artefato'})


@login_obrigatorio
def artefato_editar(request, pk):
    usuario = request.usuario_logado
    meus_projetos = get_projetos_do_usuario(usuario)
    artefato = get_object_or_404(
        Artefato.objects.filter(Q(id_etapa__id_projeto__in=meus_projetos) | Q(id_usuario=usuario)).distinct(),
        pk=pk
    )
    form = ArtefatoForm(request.POST or None, instance=artefato)
    form.fields['id_etapa'].queryset = EtapaGERSI.objects.filter(id_projeto__in=meus_projetos)
    form.fields['id_usuario'].queryset = Usuario.objects.filter(pk=artefato.id_usuario.pk)

    if form.is_valid():
        form.save()
        messages.success(request, 'Artefato atualizado!')
        return redirect('artefatos_lista')
    return render(request, 'gersi/artefato_form.html', {'form': form, 'titulo': f'Editar Artefato: {artefato.nome}'})


@login_obrigatorio
def artefato_excluir(request, pk):
    usuario = request.usuario_logado
    meus_projetos = get_projetos_do_usuario(usuario)
    artefato = get_object_or_404(
        Artefato.objects.filter(Q(id_etapa__id_projeto__in=meus_projetos) | Q(id_usuario=usuario)).distinct(),
        pk=pk
    )
    if request.method == 'POST':
        artefato.delete()
        messages.success(request, 'Artefato removido!')
        return redirect('artefatos_lista')
    return render(request, 'gersi/confirmar_exclusao.html', {
        'objeto': artefato.nome,
        'tipo': 'Artefato',
        'url_cancelar': 'artefatos_lista',
    })


# ==========================================
# QUESTIONÁRIOS E RESPOSTAS
# ==========================================

@login_obrigatorio
def questionarios_lista(request):
    questionarios = Questionario.objects.all().prefetch_related('respostas').order_by('-id_questionario')
    return render(request, 'gersi/questionarios_lista.html', {'questionarios': questionarios})


@login_obrigatorio
def questionario_detalhe(request, pk):
    usuario = request.usuario_logado
    questionario = get_object_or_404(Questionario, pk=pk)

    # Usuário comum vê apenas as suas próprias respostas; Gestor/Admin vê todas da equipe ou gerais
    if usuario.tipo_usuario in ['Gestor', 'Administrador']:
        if usuario.id_equipe:
            respostas = questionario.respostas.filter(id_usuario__id_equipe=usuario.id_equipe).select_related('id_usuario').order_by('-id_resposta')
        else:
            respostas = questionario.respostas.filter(id_usuario=usuario).select_related('id_usuario').order_by('-id_resposta')
    else:
        respostas = questionario.respostas.filter(id_usuario=usuario).select_related('id_usuario').order_by('-id_resposta')

    return render(request, 'gersi/questionario_detalhe.html', {
        'questionario': questionario,
        'respostas': respostas,
    })


@login_obrigatorio
def questionario_criar(request):
    form = QuestionarioForm(request.POST or None)
    if form.is_valid():
        q = form.save()
        messages.success(request, 'Questionário criado!')
        return redirect('questionario_detalhe', pk=q.pk)
    return render(request, 'gersi/questionario_form.html', {'form': form, 'titulo': 'Novo Questionário'})


@login_obrigatorio
def questionario_editar(request, pk):
    questionario = get_object_or_404(Questionario, pk=pk)
    form = QuestionarioForm(request.POST or None, instance=questionario)
    if form.is_valid():
        form.save()
        messages.success(request, 'Questionário atualizado!')
        return redirect('questionario_detalhe', pk=questionario.pk)
    return render(request, 'gersi/questionario_form.html', {'form': form, 'titulo': f'Editar Questionário: {questionario.tipo}'})


@login_obrigatorio
def questionario_excluir(request, pk):
    questionario = get_object_or_404(Questionario, pk=pk)
    if request.method == 'POST':
        questionario.delete()
        messages.success(request, 'Questionário excluído!')
        return redirect('questionarios_lista')
    return render(request, 'gersi/confirmar_exclusao.html', {
        'objeto': questionario.tipo,
        'tipo': 'Questionário',
        'url_cancelar': 'questionarios_lista',
    })


@login_obrigatorio
def resposta_criar(request, questionario_pk):
    usuario = request.usuario_logado
    questionario = get_object_or_404(Questionario, pk=questionario_pk)
    form = RespostaForm(request.POST or None, initial={'id_questionario': questionario, 'id_usuario': usuario})
    form.fields['id_questionario'].queryset = Questionario.objects.filter(pk=questionario.pk)
    form.fields['id_usuario'].queryset = Usuario.objects.filter(pk=usuario.pk)

    if form.is_valid():
        resp = form.save(commit=False)
        resp.id_usuario = usuario
        resp.save()
        messages.success(request, 'Resposta registrada!')
        return redirect('questionario_detalhe', pk=questionario.pk)
    return render(request, 'gersi/resposta_form.html', {'form': form, 'questionario': questionario})


@login_obrigatorio
def resposta_excluir(request, pk):
    usuario = request.usuario_logado
    resposta = get_object_or_404(Resposta, pk=pk, id_usuario=usuario)
    q_pk = resposta.id_questionario.pk
    if request.method == 'POST':
        resposta.delete()
        messages.success(request, 'Resposta removida!')
        return redirect('questionario_detalhe', pk=q_pk)
    return render(request, 'gersi/confirmar_exclusao.html', {
        'objeto': resposta.pergunta[:60],
        'tipo': 'Resposta',
        'url_cancelar': 'questionario_detalhe',
        'pk_cancelar': q_pk,
    })