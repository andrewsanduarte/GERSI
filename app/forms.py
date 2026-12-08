from django import forms
from .models import (
    Equipe, Projeto, EtapaGERSI, Usuario, ParticipacaoProjeto,
    Tarefa, Feedback, Artefato, Questionario, Resposta, MensagemEquipe, ComentarioProjeto
)

INPUT_CLASS = "w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-brand-600 focus:outline-none focus:ring-1 focus:ring-brand-600"
SELECT_CLASS = "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-800 focus:border-brand-600 focus:outline-none focus:ring-1 focus:ring-brand-600"
TEXTAREA_CLASS = "w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-brand-600 focus:outline-none focus:ring-1 focus:ring-brand-600"

STATUS_CHOICES = [
    ('Planejamento', 'Planejamento'),
    ('Em Andamento', 'Em Andamento'),
    ('Em Revisão', 'Em Revisão'),
    ('Concluído', 'Concluído'),
    ('Pausado', 'Pausado'),
]

PRIORIDADE_CHOICES = [
    ('Baixa', 'Baixa'),
    ('Normal', 'Normal'),
    ('Alta', 'Alta'),
    ('Urgente', 'Urgente'),
]

class AdicionarMembroEquipeForm(forms.Form):
    email = forms.EmailField(
        label="E-mail do Usuário",
        widget=forms.EmailInput(attrs={'class': INPUT_CLASS, 'placeholder': 'colega@email.com'})
    )


class MensagemEquipeForm(forms.ModelForm):
    class Meta:
        model = MensagemEquipe
        fields = ['texto']
        widgets = {
            'texto': forms.TextInput(attrs={
                'class': INPUT_CLASS,
                'placeholder': 'Escreva uma mensagem para a equipe...',
                'autocomplete': 'off'
            }),
        }


class ComentarioProjetoForm(forms.ModelForm):
    class Meta:
        model = ComentarioProjeto
        fields = ['texto']
        widgets = {
            'texto': forms.Textarea(attrs={
                'class': TEXTAREA_CLASS,
                'rows': 2,
                'placeholder': 'Comente sobre o andamento, dúvidas ou decisões deste projeto...'
            }),
        }

class EquipeForm(forms.ModelForm):
    class Meta:
        model = Equipe
        fields = ['nome']
        widgets = {
            'nome': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Ex: Equipe Alfa - Engenharia'}),
        }


class ProjetoForm(forms.ModelForm):
    status = forms.ChoiceField(choices=STATUS_CHOICES, widget=forms.Select(attrs={'class': SELECT_CLASS}))

    class Meta:
        model = Projeto
        fields = ['nome', 'descricao', 'data_inicio', 'data_fim', 'status', 'progresso', 'id_equipe']
        widgets = {
            'nome': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Nome do projeto'}),
            'descricao': forms.Textarea(attrs={'class': TEXTAREA_CLASS, 'rows': 3}),
            'data_inicio': forms.DateInput(attrs={'class': INPUT_CLASS, 'type': 'date'}),
            'data_fim': forms.DateInput(attrs={'class': INPUT_CLASS, 'type': 'date'}),
            'progresso': forms.NumberInput(attrs={'class': INPUT_CLASS, 'step': '0.01', 'min': '0', 'max': '100'}),
            'id_equipe': forms.Select(attrs={'class': SELECT_CLASS}),
        }


class EtapaGERSIForm(forms.ModelForm):
    status = forms.ChoiceField(choices=STATUS_CHOICES, widget=forms.Select(attrs={'class': SELECT_CLASS}))

    class Meta:
        model = EtapaGERSI
        fields = ['id_projeto', 'nome_etapa', 'descricao', 'ordem', 'status', 'progresso']
        widgets = {
            'id_projeto': forms.Select(attrs={'class': SELECT_CLASS}),
            'nome_etapa': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Ex: 1. Concepção e Escopo'}),
            'descricao': forms.Textarea(attrs={'class': TEXTAREA_CLASS, 'rows': 3}),
            'ordem': forms.NumberInput(attrs={'class': INPUT_CLASS, 'min': '1'}),
            'progresso': forms.NumberInput(attrs={'class': INPUT_CLASS, 'step': '0.01', 'min': '0', 'max': '100'}),
        }


class UsuarioForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ['nome', 'email', 'senha', 'tipo_usuario', 'id_equipe']
        widgets = {
            'nome': forms.TextInput(attrs={'class': INPUT_CLASS}),
            'email': forms.EmailInput(attrs={'class': INPUT_CLASS}),
            'senha': forms.PasswordInput(attrs={'class': INPUT_CLASS}, render_value=True),
            'tipo_usuario': forms.Select(
                choices=[('Membro', 'Membro'), ('Líder', 'Líder'), ('Gestor', 'Gestor'), ('Administrador', 'Administrador')],
                attrs={'class': SELECT_CLASS}
            ),
            'id_equipe': forms.Select(attrs={'class': SELECT_CLASS}),
        }


class ParticipacaoProjetoForm(forms.ModelForm):
    class Meta:
        model = ParticipacaoProjeto
        fields = ['id_usuario', 'id_projeto', 'papel', 'data_entrada']
        widgets = {
            'id_usuario': forms.Select(attrs={'class': SELECT_CLASS}),
            'id_projeto': forms.Select(attrs={'class': SELECT_CLASS}),
            'papel': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Ex: Analista de Requisitos, Desenvolvedor'}),
            'data_entrada': forms.DateInput(attrs={'class': INPUT_CLASS, 'type': 'date'}),
        }


class TarefaForm(forms.ModelForm):
    prioridade = forms.ChoiceField(choices=PRIORIDADE_CHOICES, widget=forms.Select(attrs={'class': SELECT_CLASS}))
    status = forms.ChoiceField(
        choices=[('Pendente', 'Pendente'), ('Em Andamento', 'Em Andamento'), ('Concluída', 'Concluída')],
        widget=forms.Select(attrs={'class': SELECT_CLASS})
    )

    class Meta:
        model = Tarefa
        fields = ['id_projeto', 'id_usuario_responsavel', 'titulo', 'descricao', 'prioridade', 'status', 'prazo']
        widgets = {
            'id_projeto': forms.Select(attrs={'class': SELECT_CLASS}),
            'id_usuario_responsavel': forms.Select(attrs={'class': SELECT_CLASS}),
            'titulo': forms.TextInput(attrs={'class': INPUT_CLASS}),
            'descricao': forms.Textarea(attrs={'class': TEXTAREA_CLASS, 'rows': 3}),
            'prazo': forms.DateInput(attrs={'class': INPUT_CLASS, 'type': 'date'}),
        }


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['id_usuario', 'comentario']
        widgets = {
            'id_usuario': forms.Select(attrs={'class': SELECT_CLASS}),
            'comentario': forms.Textarea(attrs={'class': TEXTAREA_CLASS, 'rows': 3, 'placeholder': 'Registre uma observação ou feedback sobre o andamento...'}),
        }


class ArtefatoForm(forms.ModelForm):
    class Meta:
        model = Artefato
        fields = ['id_etapa', 'id_usuario', 'nome', 'tipo', 'caminho_arquivo']
        widgets = {
            'id_etapa': forms.Select(attrs={'class': SELECT_CLASS}),
            'id_usuario': forms.Select(attrs={'class': SELECT_CLASS}),
            'nome': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Ex: Documento de Arquitetura v1.0'}),
            'tipo': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Ex: PDF, Diagrama, Repositório, Planilha'}),
            'caminho_arquivo': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'URL do Drive, GitHub ou caminho do arquivo'}),
        }


class QuestionarioForm(forms.ModelForm):
    class Meta:
        model = Questionario
        fields = ['tipo', 'descricao', 'data_aplicacao']
        widgets = {
            'tipo': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Ex: Avaliação de Maturidade GERSI'}),
            'descricao': forms.Textarea(attrs={'class': TEXTAREA_CLASS, 'rows': 3}),
            'data_aplicacao': forms.DateInput(attrs={'class': INPUT_CLASS, 'type': 'date'}),
        }


class RespostaForm(forms.ModelForm):
    class Meta:
        model = Resposta
        fields = ['id_questionario', 'id_usuario', 'pergunta', 'valor_resposta', 'comentario']
        widgets = {
            'id_questionario': forms.Select(attrs={'class': SELECT_CLASS}),
            'id_usuario': forms.Select(attrs={'class': SELECT_CLASS}),
            'pergunta': forms.Textarea(attrs={'class': TEXTAREA_CLASS, 'rows': 2}),
            'valor_resposta': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Ex: Concordo Totalmente, Nota 5, Sim'}),
            'comentario': forms.Textarea(attrs={'class': TEXTAREA_CLASS, 'rows': 2}),
        }

class LoginForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': INPUT_CLASS, 'placeholder': 'seu@email.com'}))
    senha = forms.CharField(widget=forms.PasswordInput(attrs={'class': INPUT_CLASS, 'placeholder': '••••••••'}))


class RegistroForm(forms.ModelForm):
    confirmar_senha = forms.CharField(
        label="Confirmar Senha",
        widget=forms.PasswordInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Repita a senha'})
    )

    class Meta:
        model = Usuario
        fields = ['nome', 'email', 'senha']
        widgets = {
            'nome': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Seu nome completo'}),
            'email': forms.EmailInput(attrs={'class': INPUT_CLASS, 'placeholder': 'seu@email.com'}),
            'senha': forms.PasswordInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Crie uma senha'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        senha = cleaned_data.get("senha")
        confirmar = cleaned_data.get("confirmar_senha")
        if senha and confirmar and senha != confirmar:
            raise forms.ValidationError("As senhas não coincidem.")
        return cleaned_data