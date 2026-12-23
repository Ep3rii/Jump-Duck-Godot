class_name SecaoSaida
extends RefCounted
## Fechar o jogo (menu SAIR ou o X da janela): o som para antes, senao o Godot fecha com a musica
## ainda em uso e registra um recurso vazado.

const ESPERA_MAXIMA_QUADROS := 60

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var _passos: Array[String] = []


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos


func rodar() -> void:
	await _silencio()
	await _ordem_do_fechamento()
	verifica.check(not arvore.auto_accept_quit, "o X da janela passa pelo mesmo fechamento do menu SAIR")


func _silencio() -> void:
	print("-- saida: o som para")
	Game.audio.tocar_musica("torre")
	Game.audio.tocar_ambiente("vento")
	Game.audio.play_sfx("complete")
	verifica.check(_tocando() > 0, "ha som tocando antes de sair (%d)" % _tocando())
	Game.audio.silenciar()
	# a troca de trilha em andamento nao pode religar a musica
	await comandos.frames(int(AudioJogo.MUSICA_FADE_S * 60.0) + 10)
	verifica.check(_tocando() == 0, "silenciar para tudo, ate a trilha que ia entrar (%d)" % _tocando())
	Game.audio.tocar_musica("menu")
	await comandos.frames(int(AudioJogo.MUSICA_FADE_S * 60.0) + 10)
	verifica.check(Game.audio.musica_atual == "menu" and _tocando() > 0, "depois de silenciar a musica volta a tocar se pedida")


func _ordem_do_fechamento() -> void:
	print("-- saida: ordem do fechamento")
	var saida := SaidaJogo.new(func() -> SceneTree: return arvore,
		func() -> void: _passos.append("silencio"), func() -> void: _passos.append("fecha"))
	saida.sair()
	saida.sair()  # aperto duplo
	verifica.check(_passos == ["silencio"], "primeiro o som para, sem fechar ainda (%s)" % [_passos])
	for i in ESPERA_MAXIMA_QUADROS:
		if _passos.has("fecha"):
			break
		await comandos.frames(1)
	await comandos.frames(5)
	verifica.check(_passos == ["silencio", "fecha"], "depois fecha, uma vez so (%s)" % [_passos])


func _tocando() -> int:
	return Game.audio.get_children().filter(func(no: Node) -> bool: return no is AudioStreamPlayer and no.playing).size()
