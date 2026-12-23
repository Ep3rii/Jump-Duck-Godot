@tool
class_name Veneziana
extends Node2D
## Janela com veneziana (ou respiro no piso) do Vento Forte (fase 8, proposta aprovada em 2026-12-21):
## aberta, deixa entrar o vento das areas ligadas a ela; fechada, corta. Quem manda e a alavanca.
## Cada chamada de set_active INVERTE a veneziana, seja qual for o valor: assim duas alavancas longe
## uma da outra servem a mesma janela e nunca deixam o pato preso.
## Origem = meio da base. Arte: tools/arte/revisao_57_vento.py.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const AlvosAcionados := preload("res://scripts/nucleo/alvos_acionados.gd")

const QUADROS := 16
const QUADRO_PASSO := 0.5
## Aparencia -> [arte, tamanho do quadro].
const PECAS := {"janela": ["veneziana", Vector2(32.0, 40.0)], "respiro": ["respiro", Vector2(64.0, 8.0)]}

@export_enum("janela", "respiro") var aparencia := "janela":
	set(v):
		aparencia = v
		queue_redraw()
@export var aberta := true:
	set(v):
		aberta = v
		queue_redraw()
## Areas de vento (vento.gd) que entram por ela.
@export var ventos: Array[NodePath] = []

var _quadro := 0.0


func _ready() -> void:
	_quadro = _quadro_final()
	add_to_group("na_frente_da_parede")
	if not Engine.is_editor_hint():
		_liga_ventos()


## O que ela tampa da parede (LugaresTorre).
func caixa_na_frente() -> Rect2:
	var tamanho: Vector2 = PECAS[aparencia][1]
	return Rect2(global_position - Vector2(tamanho.x * 0.5, tamanho.y), tamanho)


func set_active(_ligado: bool) -> void:
	aberta = not aberta
	_liga_ventos()


func _liga_ventos() -> void:
	for caminho in ventos:
		var vento := get_node_or_null(caminho) as AreaVento
		if vento == null:
			AlvosAcionados.avisar_ausentes(self, [caminho], "uma area de vento (vento.gd)")
			continue
		vento.ligado = aberta


func _quadro_final() -> float:
	return QUADROS - 1.0 if aberta else 0.0


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or _quadro == _quadro_final():
		return
	_quadro = move_toward(_quadro, _quadro_final(), QUADRO_PASSO)
	queue_redraw()


func _draw() -> void:
	var tamanho: Vector2 = PECAS[aparencia][1]
	var quadro := _quadro_final() if Engine.is_editor_hint() else _quadro
	Sprites.draw_art(self, PECAS[aparencia][0], -tamanho.x * 0.5, -tamanho.y, int(quadro), QUADROS)
