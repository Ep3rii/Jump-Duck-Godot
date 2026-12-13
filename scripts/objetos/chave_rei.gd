extends Node2D
## Chave dourada do Rei (assets/sprites/arte/chave_dourada.png, 16 quadros de 16x16 com 16 poses
## do giro, de tools/arte/revisao_03_itens.py; o quadro 0 e a pose de frente do HUD): o Rei
## Gaviao deixa cair na Sala do Trono depois do duelo (gaviao_chefe.gd, modo duelo). Cai ate o
## chao e espera o pato. Pegar grava Game.progresso.chave_rei no save: ela abre a porta grande do topo
## (porta_trono.gd), inclusive jogando o topo depois pelo menu FASES.
## Origem = ponto no chao embaixo da chave.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")
const Solids := preload("res://scripts/nucleo/solids.gd")

## Chao onde ela para de cair (px do mundo).
var chao := INF
var _vy := 0.0
var _time := 0.0


func _ready() -> void:
	add_to_group("item")
	add_to_group("chave_rei")
	add_to_group("sombra")
	add_to_group("luz")


func luzes() -> Array:
	return [[global_position + Vector2(0, -8), 30.0, Color(1.0, 0.95, 0.7), 0.95]]


func no_chao() -> bool:
	return position.y >= chao


func get_mask() -> Rect2:
	return Rect2(roundf(position.x) - 7.0, roundf(position.y) - 15.0, 14.0, 14.0)


func collect(_player: Node) -> void:
	if not no_chao():
		return
	Particulas.emit(get_tree(), "brilho", position + Vector2(0, -8), 16)
	Game.progresso.chave_rei = true
	Game.progresso.salvar()
	Game.audio.play_sfx("key")
	Game.legendas.legendar(["O PATO PEGOU A CHAVE DOURADA DO REI!",
		"A PASSAGEM SE ABRIU: SIGA EM FRENTE!"], 2.6, false)
	get_tree().call_group("arena_chefe", "chave_do_rei_pega")
	queue_free()


func _physics_process(_delta: float) -> void:
	if Game.estado.game_state != "playing" or no_chao():
		return
	_vy = minf(_vy + 0.15, 3.0)
	position.y = minf(position.y + _vy, chao)
	if no_chao():
		Particulas.emit(get_tree(), "brilho", position + Vector2(0, -4), 6)
		Game.audio.play_sfx("thud")


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


func _draw() -> void:
	if not Sprites.has_art("chave_dourada"):
		return
	var bob := floorf(sin(_time * 3.0) * 1.5) if no_chao() else 0.0
	Sprites.draw_art(self, "chave_dourada", -8.0, -16.0 + bob, int(_time * 12.0) % 16, 16)
