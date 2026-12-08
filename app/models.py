from django.db import models


class Equipe(models.Model):
    id_equipe = models.AutoField(primary_key=True)
    nome = models.CharField(max_length=255)

    def __str__(self):
        return self.nome


class Projeto(models.Model):
    id_projeto = models.AutoField(primary_key=True)
    nome = models.CharField(max_length=255)
    descricao = models.TextField(blank=True, null=True)
    data_inicio = models.DateField(blank=True, null=True)
    data_fim = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=50, blank=True, null=True)
    progresso = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    id_equipe = models.ForeignKey(Equipe, on_delete=models.SET_NULL, null=True, blank=True, related_name='projetos')

    def __str__(self):
        return self.nome


class EtapaGERSI(models.Model):
    id_etapa = models.AutoField(primary_key=True)
    id_projeto = models.ForeignKey(Projeto, on_delete=models.CASCADE, related_name='etapas')
    nome_etapa = models.CharField(max_length=255)
    descricao = models.TextField(blank=True, null=True)
    ordem = models.IntegerField()
    status = models.CharField(max_length=50, blank=True, null=True)
    progresso = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)

    def __str__(self):
        return f"{self.nome_etapa} ({self.id_projeto.nome})"


class Usuario(models.Model):
    id_usuario = models.AutoField(primary_key=True)
    nome = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    senha = models.CharField(max_length=255)
    tipo_usuario = models.CharField(max_length=50, blank=True, null=True)
    data_cadastro = models.DateField(auto_now_add=True)
    id_equipe = models.ForeignKey(Equipe, on_delete=models.SET_NULL, null=True, blank=True, related_name='usuarios')

    def __str__(self):
        return self.nome


class ParticipacaoProjeto(models.Model):
    id_participacao = models.AutoField(primary_key=True)
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='participacoes')
    id_projeto = models.ForeignKey(Projeto, on_delete=models.CASCADE, related_name='participacoes')
    papel = models.CharField(max_length=100, blank=True, null=True)
    data_entrada = models.DateField(blank=True, null=True)


class Tarefa(models.Model):
    id_tarefa = models.AutoField(primary_key=True)
    id_projeto = models.ForeignKey(Projeto, on_delete=models.CASCADE, related_name='tarefas')
    id_usuario_responsavel = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name='tarefas_responsaveis')
    titulo = models.CharField(max_length=255)
    descricao = models.TextField(blank=True, null=True)
    prioridade = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(max_length=50, blank=True, null=True)
    prazo = models.DateField(blank=True, null=True)

    class Meta:
        verbose_name = 'Tarefa'            # Nome no singular
        verbose_name_plural = 'Tarefas'
        
    def __str__(self):
        return self.titulo


class Feedback(models.Model):
    id_feedback = models.AutoField(primary_key=True)
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='feedbacks')
    comentario = models.TextField()
    data_envio = models.DateField(auto_now_add=True)


class Artefato(models.Model):
    id_artefato = models.AutoField(primary_key=True)
    id_etapa = models.ForeignKey(EtapaGERSI, on_delete=models.CASCADE, related_name='artefatos')
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='artefatos')
    nome = models.CharField(max_length=255)
    tipo = models.CharField(max_length=50, blank=True, null=True)
    caminho_arquivo = models.CharField(max_length=500, blank=True, null=True)
    data_upload = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.nome


class Questionario(models.Model):
    id_questionario = models.AutoField(primary_key=True)
    tipo = models.CharField(max_length=100)
    descricao = models.TextField(blank=True, null=True)
    data_aplicacao = models.DateField(blank=True, null=True)

    def __str__(self):
        return f"{self.tipo} - {self.id_questionario}"


class Resposta(models.Model):
    id_resposta = models.AutoField(primary_key=True)
    id_questionario = models.ForeignKey(Questionario, on_delete=models.CASCADE, related_name='respostas')
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='respostas')
    pergunta = models.TextField()
    valor_resposta = models.CharField(max_length=255)
    comentario = models.TextField(blank=True, null=True)

class MensagemEquipe(models.Model):
    id_mensagem = models.AutoField(primary_key=True)
    id_equipe = models.ForeignKey(Equipe, on_delete=models.CASCADE, related_name='mensagens')
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='mensagens_enviadas')
    texto = models.TextField()
    data_envio = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.id_usuario.nome} ({self.id_equipe.nome}): {self.texto[:30]}"


class ComentarioProjeto(models.Model):
    id_comentario = models.AutoField(primary_key=True)
    id_projeto = models.ForeignKey(Projeto, on_delete=models.CASCADE, related_name='comentarios')
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='comentarios_projetos')
    texto = models.TextField()
    data_envio = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.id_usuario.nome} em {self.id_projeto.nome}"