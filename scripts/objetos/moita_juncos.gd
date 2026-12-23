@tool
class_name MoitaJuncos
extends Node2D
## Moita de juncos no meio do lago (Jacare Gigante, fase 4): quem boia dentro dela nao e visto pela
## CacadaJacare. Os juncos da frente cobrem o pato e balancam mais com ele la dentro: e o sinal de que
## ele esta escondido, sem texto. Origem = linha d'agua, na borda esquerda. Arte: junco.png.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const BLOCO := 16.0
const Z_FRENTE := -470  # na frente do pato (-500), da agua (-480) e dos troncos (-475)
const ALTURA_DO_JUNCO := 28.0
const PE_NA_AGUA := 6.0
const QUADROS := 16
const PASSO := 10.0  # px entre um junco e o seguinte
const FPS_CALMO := 6.0
const FPS_COM_PATO := 16.0
const ACIMA := 40.0
const ABAIXO := 24.0

@export var tiles_w := 4:
	set(v):
		tiles_w = v
		queue_redraw()

var _tempo := 0.0


func _ready() -> void:
	add_to_group("moita_juncos")
	z_as_relative = false
	z_index = Z_FRENTE


## O pato esta dentro de alguma moita?
static func esconde(arvore: SceneTree, pato: Player) -> bool:
	for moita: MoitaJuncos in arvore.get_nodes_in_group("moita_juncos"):
		if moita.get_rect().has_point(pato.position):
			return true
	return false


func get_rect() -> Rect2:
	return Rect2(global_position.x, global_position.y - ACIMA, BLOCO * tiles_w, ACIMA + ABAIXO)


func _process(delta: float) -> void:
	if Engine.is_editor_hint():
		return
	var pato := get_tree().get_first_node_in_group("player") as Player
	var com_pato := pato != null and get_rect().has_point(pato.position)
	_tempo += delta * (FPS_COM_PATO if com_pato else FPS_CALMO)
	queue_redraw()


## x de cada junco: de PASSO em PASSO e mais um colado na borda direita, para a moita cobrir toda a
## largura em que o pato se esconde.
func lugares_dos_juncos() -> Array[float]:
	var ultimo := BLOCO * tiles_w - BLOCO
	var lugares: Array[float] = []
	var x := 0.0
	while x < ultimo:
		lugares.append(x)
		x += PASSO
	lugares.append(ultimo)
	return lugares


func _draw() -> void:
	var i := 0
	for x in lugares_dos_juncos():
		var quadro := posmod(int(_tempo) + i * 5, QUADROS)
		var fundo := 2.0 * (i % 3)
		Sprites.draw_art(self, "junco", x, PE_NA_AGUA + fundo - ALTURA_DO_JUNCO, quadro, QUADROS)
		i += 1
