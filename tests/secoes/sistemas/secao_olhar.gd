class_name SecaoOlhar
extends RefCounted
## Olhar para cima e para baixo (camera desce/sobe com o pato parado).

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar() -> void:
	await _olhar_cima_e_baixo()


func _olhar_cima_e_baixo() -> void:
	print("-- olhar para cima e para baixo")
	Game.estado.game_state = "playing"
	Game.room_goto("tutorial")
	await mundo.wait_level()
	for e in arvore.get_nodes_in_group("enemy"):
		e.set_physics_process(false)
		e.position = Vector2(-500, -500)
	mundo.reset_player(Vector2(200, 304))
	await comandos.frames(40)
	var p := mundo.player()
	var y0 := Game.sala.cam_pos.y
	var pos0 := p.position
	Input.action_press("up")
	await comandos.frames(6)
	verifica.check(p.arte.sprite.animation == "look_up" and Game.sala.camera_olhar == 0.0, "segurar CIMA parado: o pato olha para cima")
	await comandos.frames(60)
	verifica.check(Game.sala.camera_olhar < 0.0 and Game.sala.cam_pos.y < y0 - 20.0,
		"segurando um pouco, a camera sobe (%.0f -> %.0f)" % [y0, Game.sala.cam_pos.y])
	verifica.check(p.position == pos0, "olhar nao mexe o pato (%s -> %s)" % [pos0, p.position])
	Input.action_release("up")
	await comandos.frames(60)
	verifica.check(Game.sala.camera_olhar == 0.0 and absf(Game.sala.cam_pos.y - y0) < 2.0, "soltar: a camera volta")
	Input.action_press("down")
	await comandos.frames(70)
	# no fundo da sala a camera ja esta no limite de baixo: ela desce so ate onde a sala deixa
	var limite_baixo := float(Game.sala.room_height) - Game.sala.view_size.y
	verifica.check(p.arte.sprite.animation == "look_down" and Game.sala.camera_olhar > 0.0
		and (Game.sala.cam_pos.y > y0 or absf(Game.sala.cam_pos.y - limite_baixo) <= 1.0) and p.position == pos0,
		"segurar BAIXO: olha para baixo e a camera desce (%s, %.0f, %.0f -> %.0f, %s)"
		% [p.arte.sprite.animation, Game.sala.camera_olhar, y0, Game.sala.cam_pos.y, p.position])
	Input.action_press("right")
	await comandos.frames(3)
	verifica.check(Game.sala.camera_olhar == 0.0 and p.arte.sprite.animation != "look_down", "andando nao olha")
	Input.action_release("right")
	Input.action_release("down")
	await comandos.frames(30)
	verifica.check(p.arte.sprite.sprite_frames.get_frame_count("look_up") == 16
		and p.arte.sprite.sprite_frames.get_frame_count("look_down") == 16, "olhar: 16 quadros cada")
