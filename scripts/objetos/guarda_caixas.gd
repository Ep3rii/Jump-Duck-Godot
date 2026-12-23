@tool
extends Node2D
## Guarda de caixas de um desafio de "subir com a caixa" (fase 2: paredao e muro).
## A caixa voa mais alto do que o pato sobe com ela (arremessada no pulo duplo, o fundo dela
## passa ~13 px acima do ponto mais alto que o pato alcanca de cima dela). Entao todo degrau
## que so se sobe com a caixa tambem deixa a caixa ir parar la em cima, onde o pato nao chega,
## e a fase travaria (caixa.gd so devolve a caixa que cai para fora do mapa).
## Este no vigia as caixas listadas: se uma delas fica PARADA fora de 'alcance' (onde o pato
## consegue usa-la) por ESPERA quadros e o pato esta em 'lado' (do lado que precisa dela), ela
## volta para onde comecou, com uma nuvem de poeira nos dois lugares.
## Retangulos em px do mundo; 'alcance' testa a origem da caixa (centro da base) e 'lado' a
## origem do pato (centro dos pes).

const AlvosAcionados := preload("res://scripts/nucleo/alvos_acionados.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")

const ESPERA := 60  # quadros parada fora do alcance antes de voltar (~1 s)

@export var caixas: Array[NodePath] = []
## Onde a caixa serve (o pato chega nela a partir de 'lado').
@export var alcance := Rect2():
	set(v):
		alcance = v
		queue_redraw()
## Pedaco do alcance em que ela NAO serve (o comodo atras da porta que so ela abre); vazio = nenhum.
@export var fora_do_alcance := Rect2():
	set(v):
		fora_do_alcance = v
		queue_redraw()
## Onde o pato precisa da caixa.
@export var lado := Rect2():
	set(v):
		lado = v
		queue_redraw()

var _parada: Dictionary = {}  # caixa (Caixa) -> quadros parada fora do alcance


func _ready() -> void:
	add_to_group("guarda_caixas")
	if Engine.is_editor_hint():
		return
	var ausentes: Array[NodePath] = caixas.filter(func(caminho: NodePath) -> bool: return not get_node_or_null(caminho) is Caixa)
	AlvosAcionados.avisar_ausentes(self, ausentes, "uma Caixa")


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	var p := get_tree().get_first_node_in_group("player") as Node2D
	for caminho in caixas:
		var box := get_node_or_null(caminho) as Caixa
		if box == null:
			continue
		if not caixa_perdida(box):
			_parada.erase(box)
			continue
		var q: int = int(_parada.get(box, 0)) + 1
		_parada[box] = q
		if q >= ESPERA and p != null and lado.has_point(p.position) and _pode_voltar(box, p):
			_parada.erase(box)
			Particulas.emit(get_tree(), "poeira", box.position + Vector2(0, -8), 8)
			box.reset_to_start()
			Particulas.emit(get_tree(), "poeira", box.position + Vector2(0, -8), 8)
			Game.audio.play_sfx("pickup")


## Parada fora do alcance (carregada ou voando nao conta).
func caixa_perdida(box: Caixa) -> bool:
	var serve := alcance.has_point(box.position) and not fora_do_alcance.has_point(box.position)
	return box.corpo.state == "idle" and not serve


## So volta se o lugar de partida esta livre (sem solido, outra caixa ou o pato em cima).
func _pode_voltar(box: Caixa, p: Node2D) -> bool:
	var inicio := box.corpo.inicio
	if not box.is_free_at(inicio):
		return false
	var r := CorpoCaixa.retangulo_em(inicio)
	return not r.intersects(p.get_mask())


func _draw() -> void:
	if not Engine.is_editor_hint():
		return
	# no editor: o alcance da caixa em verde (o que nao serve dele em vermelho) e o lado do
	# pato em amarelo (posicoes do mundo)
	draw_set_transform(-global_position)
	draw_rect(alcance, Color(0.2, 1, 0.3, 0.9), false, 1.0)
	draw_rect(fora_do_alcance, Color(1, 0.3, 0.3, 0.9), false, 1.0)
	draw_rect(lado, Color(1, 0.85, 0.2, 0.9), false, 1.0)
