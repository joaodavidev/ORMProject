from django.db import models


class Projeto(models.Model):
	id_projeto = models.AutoField(primary_key=True, db_column='id_projeto')
	nome = models.CharField(max_length=200)
	descricao = models.TextField(blank=True)
	data_inicio = models.DateField(null=True, blank=True)
	data_fim_prevista = models.DateField(null=True, blank=True)
	status = models.CharField(max_length=50, default='ativo')
	id_equipe = models.ForeignKey(
		'Equipe', null=True, blank=True, on_delete=models.SET_NULL, related_name='projetos', db_column='id_equipe'
	)

	def __str__(self):
		return f"{self.nome} ({self.id_projeto})"


class Usuario(models.Model):
	id_usuario = models.AutoField(primary_key=True, db_column='id_usuario')
	nome = models.CharField(max_length=200)
	email = models.EmailField(unique=True)
	senha_hash = models.CharField(max_length=255)
	papel = models.CharField(max_length=100, blank=True)

	def __str__(self):
		return f"{self.nome} <{self.email}>"


class Equipe(models.Model):
	id_equipe = models.AutoField(primary_key=True, db_column='id_equipe')
	nome = models.CharField(max_length=200)
	id_projeto = models.ForeignKey(
		Projeto, null=True, blank=True, on_delete=models.SET_NULL, related_name='equipes', db_column='id_projeto'
	)

	def __str__(self):
		return f"{self.nome} ({self.id_equipe})"


class MembroEquipe(models.Model):
	id_membro_equipe = models.AutoField(primary_key=True, db_column='id_membro_equipe')
	id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='membros_equipes', db_column='id_usuario')
	id_equipe = models.ForeignKey(Equipe, on_delete=models.CASCADE, related_name='membros', db_column='id_equipe')
	papel_na_equipe = models.CharField(max_length=100, blank=True)

	def __str__(self):
		return f"{self.id_usuario.nome} in {self.id_equipe.nome} ({self.papel_na_equipe})"


class ColunaKanban(models.Model):
	id_coluna_kanban = models.AutoField(primary_key=True, db_column='id_coluna_kanban')
	id_projeto = models.ForeignKey(Projeto, on_delete=models.CASCADE, related_name='colunas_kanban', db_column='id_projeto')
	nome_coluna = models.CharField(max_length=100)
	ordem = models.IntegerField(default=0)

	class Meta:
		ordering = ['ordem']

	def __str__(self):
		return f"{self.nome_coluna} (ordem {self.ordem})"


class Tarefa(models.Model):
	id_tarefa = models.AutoField(primary_key=True, db_column='id_tarefa')
	titulo = models.CharField(max_length=200)
	descricao = models.TextField(blank=True)
	status = models.CharField(max_length=50, default='pendente')
	prioridade = models.IntegerField(default=0)
	data_fim_prevista = models.DateField(null=True, blank=True)
	id_responsavel = models.ForeignKey(Usuario, null=True, blank=True, on_delete=models.SET_NULL, related_name='tarefas_responsavel', db_column='id_responsavel')
	id_projeto = models.ForeignKey(Projeto, null=True, blank=True, on_delete=models.CASCADE, related_name='tarefas', db_column='id_projeto')
	id_coluna_kanban = models.ForeignKey(ColunaKanban, null=True, blank=True, on_delete=models.SET_NULL, related_name='tarefas', db_column='id_coluna_kanban')

	def __str__(self):
		return f"{self.titulo} ({self.id_tarefa})"


class TarefaEvento(models.Model):
	id_evento = models.AutoField(primary_key=True, db_column='id_evento')
	id_tarefa = models.ForeignKey(Tarefa, on_delete=models.CASCADE, related_name='eventos', db_column='id_tarefa')
	tipo_evento = models.CharField(max_length=100)
	data_evento = models.DateTimeField(auto_now_add=True)
	id_usuario_autor = models.ForeignKey(Usuario, null=True, blank=True, on_delete=models.SET_NULL, related_name='eventos_autor', db_column='id_usuario_autor')

	def __str__(self):
		return f"Evento {self.tipo_evento} em {self.id_tarefa_id}"


class HistoricoTarefa(models.Model):
	id_historico = models.AutoField(primary_key=True, db_column='id_historico')
	id_tarefa = models.ForeignKey(Tarefa, on_delete=models.CASCADE, related_name='historico', db_column='id_tarefa')
	descricao = models.TextField()
	data_registro = models.DateTimeField(auto_now_add=True)
	id_usuario = models.ForeignKey(Usuario, null=True, blank=True, on_delete=models.SET_NULL, related_name='historicos', db_column='id_usuario')

	def __str__(self):
		return f"Historico {self.id_historico} - Tarefa {self.id_tarefa_id}"


class NotificacaoTarefa(models.Model):
	id_notificacao = models.AutoField(primary_key=True, db_column='id_notificacao')
	id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='notificacoes', db_column='id_usuario')
	id_tarefa = models.ForeignKey(Tarefa, null=True, blank=True, on_delete=models.CASCADE, related_name='notificacoes', db_column='id_tarefa')
	tipo = models.CharField(max_length=100)
	mensagem = models.TextField(blank=True)
	lida = models.BooleanField(default=False)

	def __str__(self):
		return f"Notificação {self.id_notificacao} para {self.id_usuario_id}"


class Dashboard(models.Model):
	# Representação simples como tabela para armazenar os totais por usuário
	id_usuario = models.OneToOneField(Usuario, primary_key=True, on_delete=models.CASCADE, db_column='id_usuario')
	total_projetos_ativos = models.IntegerField(default=0)
	total_tarefas_pendentes = models.IntegerField(default=0)
	total_tarefas_atrasadas = models.IntegerField(default=0)
	total_tarefas_concluidas = models.IntegerField(default=0)

	def __str__(self):
		return f"Dashboard do {self.id_usuario.nome}"

