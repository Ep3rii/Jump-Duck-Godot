@tool
class_name Sino
extends Node2D
## Sino do campanario (Escadaria, fase 7). Com o pato no andar dele, balanca em silencio (o aviso) e
## toca: a badalada derruba as pedras soltas do andar e empurra o pato para longe do sino (decisao do
## dono, 2026-12-21). Nao tira coracao. Origem = ponto de pendura.
## Arte: sino.png (tools/arte/revisao_51_escadaria.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")

const AVISO := 80  # quadros balancando antes da badalada
const EMPURRA_QUADROS := 18
const EMPURRAO := 2.5  # px por quadro: mais que o passo do pato (2), 45 px no total
const QUADROS := 16
const QUADRO_PASSO := 0.4
const LARGURA := 40.0
const BOCA := Vector2(0.0, 26.0)

## Andar do sino, em px do mundo: ali ele escuta o pato, derruba as pedras e empurra.
@export var andar := Rect2()
## Quadros entre duas badaladas.
@export var intervalo := 360

var _quadros := 0
var _empurrando := 0
var _balanco := 0.0


func _ready() -> void:
	add_to_group("sino")
	add_to_group("na_frente_da_parede")


## O que ele tampa da parede, com a folga do balanco (LugaresTorre).
func caixa_na_frente() -> Rect2:
	return Rect2(global_position - Vector2(LARGURA * 0.6, 0.0), Vector2(LARGURA * 1.2, 36.0))


## Quadros ate a proxima badalada (so contam com o pato no andar).
func falta() -> int:
	return intervalo - _quadros


func avisando() -> bool:
	return falta() <= AVISO


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	var pato := get_tree().get_first_node_in_group("player") as Player
	if pato == null or not andar.has_point(pato.position):
		return
	_quadros += 1
	if _quadros >= intervalo:
		_quadros = 0
		_badala()
	_empurra(pato)
	_balanca()


func _badala() -> void:
	_empurrando = EMPURRA_QUADROS
	Game.audio.play_sfx("sino")
	Particulas.emit(get_tree(), "anel", global_position + BOCA, 12)
	for pedra in get_tree().get_nodes_in_group("plataforma_cai"):
		if andar.intersects(pedra.get_rect()):
			pedra.desabar()


func _empurra(pato: Player) -> void:
	if _empurrando <= 0:
		return
	_empurrando -= 1
	if pato.corpo.player_state != "alive":
		return
	var para_longe := 1.0 if pato.position.x >= global_position.x else -1.0
	pato.carry_by(Vector2(EMPURRAO * para_longe, 0.0), self)


func _balanca() -> void:
	if not avisando() and _empurrando == 0 and int(_balanco) == 0:
		return
	_balanco = fmod(_balanco + QUADRO_PASSO, QUADROS)
	queue_redraw()


func _draw() -> void:
	Sprites.draw_art(self, "sino", -LARGURA * 0.5, 0.0, int(_balanco), QUADROS)
