class_name SombraJacare
extends Node2D
## A sombra do jacare gigante debaixo d'agua, antes da luta (fase 4): so aparece, nunca machuca. Mostra
## a quem o brejo pertence. Dois jeitos:
## - "passagem": quando o pato chega a 'gatilho', atravessa o lago uma vez, do fim ao comeco da faixa;
## - "ronda": segue devagar, por baixo, o x do pato, sem sair da faixa.
## Origem na linha d'agua. A arte e a silhueta do nado do chefe (tools/arte/revisao_48_territorio.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const ARTE := "sombra_jacare"
const QUADROS := 16
const FPS := 12.0
const PIVO := Vector2(44, 30)  # meio da barriga
const FUNDURA := 44.0  # px da linha d'agua ate a barriga
const Z := -478  # na frente da agua (-480), atras dos troncos (-475)
const VEL_PASSAGEM := 1.4
const VEL_RONDA := 0.8
const FOLGA_DA_RONDA := 24.0  # perto assim do x do pato ela para de virar

@export_enum("passagem", "ronda") var modo := "passagem"
## Faixa de x (px do mundo) em que ela nada.
@export var faixa := Vector2.ZERO
## x do pato que solta a passagem.
@export var gatilho := 0.0

var _dir := -1
var _solta := false
var _tempo := 0.0


func _ready() -> void:
	add_to_group("sombra_jacare")
	z_as_relative = false
	z_index = Z
	visible = modo == "ronda"
	if modo == "passagem":
		position.x = faixa.y


func _physics_process(delta: float) -> void:
	if Game.estado.game_state != "playing":
		return
	var pato := get_tree().get_first_node_in_group("player") as Player
	if pato == null:
		return
	_tempo += delta
	if modo == "ronda":
		_rondar(pato.position.x)
	else:
		_passar(pato.position.x)
	queue_redraw()


func passando() -> bool:
	return _solta and visible


func _passar(x_do_pato: float) -> void:
	if not _solta and x_do_pato >= gatilho:
		_solta = true
		visible = true
		Game.audio.play_sfx("jacare_bolhas")
	if not passando():
		return
	position.x -= VEL_PASSAGEM
	visible = position.x > faixa.x


func _rondar(x_do_pato: float) -> void:
	var distancia := clampf(x_do_pato, faixa.x, faixa.y) - position.x
	if absf(distancia) > FOLGA_DA_RONDA:
		_dir = 1 if distancia > 0.0 else -1
	position.x = clampf(position.x + _dir * VEL_RONDA, faixa.x, faixa.y)


func _draw() -> void:
	desenhar(self, Vector2.ZERO, _dir, _tempo)


## A silhueta no canvas 'ci', com a linha d'agua em 'origem' (a emboscada usa a mesma).
static func desenhar(ci: CanvasItem, origem: Vector2, dir: int, tempo: float) -> void:
	Sprites.draw_bicho(ci, ARTE, int(tempo * FPS) % QUADROS, QUADROS, PIVO, dir < 0, Color.WHITE,
		(origem + Vector2(0.0, FUNDURA)).round())
