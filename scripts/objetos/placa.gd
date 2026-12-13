@tool
class_name PlacaPressao
extends Node2D
## Placa de pressao: afunda quando o pato ou uma caixa esta em cima e avisa os "alvos"
## (portas, plataformas moveis...) chamando set_active(true/false) neles.
## Origem no canto INFERIOR esquerdo (como o Block), largura em tiles de 16 px.
## Para ligar: no inspetor, em "alvos", aponte para os nos que devem reagir.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const AlvosAcionados := preload("res://scripts/nucleo/alvos_acionados.gd")

signal changed(pressed: bool)

@export var tiles_w: int = 1:
	set(v):
		tiles_w = v
		queue_redraw()
## Nos que recebem set_active(pressionada).
@export var alvos: Array[NodePath] = []


var pressed := false

## placa.png (tools/arte/revisao_06_mecanismos.py): 16 quadros de 16x16. 0 = solta, 1-7 o botao
## afunda com um quique (7 = apertada), 8-15 volta subindo. So o DESENHO anda quadro a quadro;
## 'pressed' e os alvos mudam na hora. Arte antiga (2 quadros: solta e apertada) continua valendo.
const PLACA_QUADROS := 16
const PLACA_APERTADA := 7.0
const PLACA_PASSO := 0.75  # quadros por quadro de fisica (~45 fps: ~0,15 s para afundar)
var _q := 0.0


func _ready() -> void:
	add_to_group("placa")


## Area que detecta peso: faixa de 4 px logo acima do chao.
func get_trigger() -> Rect2:
	return Rect2(roundf(global_position.x) + 1.0, roundf(global_position.y) - 4.0,
		16.0 * tiles_w - 2.0, 4.0)


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	var now := _algum_peso_em(get_trigger())
	if now != pressed:
		_muda_para(now)
	_anima()


## Algo com peso (grupo "weight": pato, caixa no chao; contrato get_mask()) na area? Caixa
## carregada nao conta.
func _algum_peso_em(area: Rect2) -> bool:
	for w in get_tree().get_nodes_in_group("weight"):
		if w.is_queued_for_deletion():
			continue
		if w is Caixa and w.corpo.state == "carried":
			continue
		if area.intersects(w.get_mask()):
			return true
	return false


func _muda_para(apertada: bool) -> void:
	pressed = apertada
	queue_redraw()
	Game.audio.play_sfx("plate")
	changed.emit(pressed)
	for path in AlvosAcionados.acionar(self, alvos, pressed):
		push_error("Placa: alvo '%s' nao encontrado (cena %s)" % [path, owner.scene_file_path if owner != null else "?"])


## Avanca o quadro visual: apertada vai ate PLACA_APERTADA; solta, volta pelos quadros 8-15 e
## para no 0. Mudando no meio, pula para o quadro equivalente da outra metade (p <-> 15 - p).
func _anima() -> void:
	var antes := _q
	if pressed:
		if _q > PLACA_APERTADA:
			_q = clampf(15.0 - _q, 0.0, PLACA_APERTADA)
		_q = move_toward(_q, PLACA_APERTADA, PLACA_PASSO)
	elif _q > 0.0:
		if _q <= PLACA_APERTADA:
			_q = 15.0 - _q
		_q += PLACA_PASSO
		if _q >= PLACA_QUADROS:
			_q = 0.0
	if _q != antes:
		queue_redraw()


func _quadro() -> int:
	if Sprites.art("placa").get_width() < 16 * PLACA_QUADROS:
		return 1 if pressed else 0
	if Engine.is_editor_hint():
		return 0
	return clampi(int(_q), 0, PLACA_QUADROS - 1)


func _draw() -> void:
	var q := _quadro()
	for i in tiles_w:
		Sprites.draw_frame(self, "placa", Rect2(i * 16.0, -16.0, 16, 16), q)
