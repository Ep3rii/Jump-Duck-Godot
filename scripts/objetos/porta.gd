@tool
extends Node2D
## Porta de madeira reforcada: solida quando fechada. Abre com set_active(true) vindo de uma
## placa de pressao (ou de qualquer script). Com "abre_com_sinal" desligado faz o contrario
## (fica aberta e o sinal fecha). So fecha quando nada esta no caminho.
## Com "trancada" ela ignora sinais: abre (para sempre) quando o pato encosta tendo uma chave
## (chave.gd), gastando a chave: o cadeado gira, estala (a porta destranca) e cai.
## abrir_de_vez() abre e passa a ignorar os sinais (a alavanca que fica atras da porta da placa).
## Origem no canto INFERIOR esquerdo (como o Block), tamanho em tiles de 16 px.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Solids := preload("res://scripts/nucleo/solids.gd")

@export var tiles_w: int = 1:
	set(v):
		tiles_w = v
		queue_redraw()
@export var tiles_h: int = 3:
	set(v):
		tiles_h = v
		queue_redraw()
## Ligado: o sinal abre. Desligado: comeca aberta e o sinal fecha.
@export var abre_com_sinal := true
## Porta com fechadura: so abre encostando com uma chave.
@export var trancada := false:
	set(v):
		trancada = v
		queue_redraw()
## Trancada: legenda quando o pato encosta sem chave (vazio = so o som de negado).
@export var aviso_trancada := ""

## Porteira de fazenda em vez da porta de madeira: a cerca afunda no chao ao abrir (16 quadros,
## tools/arte/fazenda.py: cerca_portao_alta de 16x96 para portas de 6 blocos, senao cerca_portao
## de 16x48 empilhada). 0 = fechada, 15 = aberta (vazio).
@export var estilo_cerca := false:
	set(v):
		estilo_cerca = v
		queue_redraw()
const CERCA_QUADROS := 16
const CERCA_PASSO := 0.75  # quadros da animacao por quadro de fisica (~0,35 s para abrir)

## Grade levadica de ferro (Corredor do Rei) em vez da porta de madeira: sobe para abrir
## (grade_levadica.png, 16 quadros de 16x48, tools/arte/revisao_49_corredor.py).
@export var estilo_grade := false:
	set(v):
		estilo_grade = v
		queue_redraw()
## Quadros que ela ainda fica aberta depois que o sinal solta (0 = fecha na hora). Decisao do dono
## (2026-12-21): a grade do Salao dos Lustres segura 4 s; nesse tempo ela vai descendo aos poucos.
@export var fecha_depois := 0

## Porta de madeira animada (tools/arte/revisao_06_mecanismos.py): porta_abrir.png, 16 quadros de
## 16x48 (0 fechada .. 15 aberta, so o batente); a faixa de 16 px de cima e o topo, a do meio o
## meio (repete nas portas altas) e a de baixo a base. Sem a peca, volta para porta.png.
const PORTA_ARTE := "porta_abrir"
## Cadeado da porta trancada: fechadura_abrir.png, 16 quadros de 16x16 (0-3 chave girando,
## 4 estalo, 5-8 arco abrindo, 9-11 o cadeado assenta 2 px, 12-15 encolhe e vira brilho, sempre
## dentro do quadro). A porta destranca no estalo (FECHADURA_ABRE) e o resto do cadeado some por
## cima da porta abrindo.
const FECHADURA_ARTE := "fechadura_abrir"
const FECHADURA_QUADROS := 16
const FECHADURA_ABRE := 4.0
const FECHADURA_PASSO := 0.75  # ~48 fps: ~6 quadros de fisica (0,1 s) ate o estalo

const Particulas := preload("res://scripts/cenario/particulas.gd")

var is_open := false
var _want_open := false
var _touching := false  # pato encostado sem chave (para o "negado" tocar uma vez so)
var _cerca_q := 0.0  # quadro atual da porta/porteira (0 fechada .. 15 aberta), todos os estilos
var _tranca_q := -1.0  # quadro do cadeado abrindo (-1 = parado)
var _aberta_de_vez := false
var _fechando := 0  # quadros que faltam para fechar depois que o sinal soltou (fecha_depois)


func _ready() -> void:
	add_to_group("porta")
	_want_open = not abre_com_sinal and not trancada
	_apply(_want_open, true)
	_cerca_q = CERCA_QUADROS - 1.0 if is_open else 0.0


func get_rect() -> Rect2:
	return Rect2(global_position.x, global_position.y - 16.0 * tiles_h,
		16.0 * tiles_w, 16.0 * tiles_h)


func set_active(on: bool) -> void:
	if trancada or _aberta_de_vez:
		return
	var quer_aberta := on if abre_com_sinal else not on
	if not quer_aberta and fecha_depois > 0 and _want_open:
		if _fechando == 0:
			_fechando = fecha_depois
		return
	_fechando = 0
	_want_open = quer_aberta


func abrir_de_vez() -> void:
	_aberta_de_vez = true
	_fechando = 0
	_want_open = true


## Trancada: o pato encostado de lado (1 px) com uma chave abre a porta.
func _try_unlock() -> void:
	var p := get_tree().get_first_node_in_group("player") as Player
	if p == null or p.corpo.player_state == "dead":
		_touching = false
		return
	var touching: bool = p.get_mask().grow_individual(1, 0, 1, 0).intersects(get_rect())
	if touching and Game.partida.keys > 0:
		Game.partida.keys -= 1
		Game.audio.play_sfx("unlock")
		if Sprites.has_art(FECHADURA_ARTE):
			_tranca_q = 0.0  # o cadeado gira e estala; a porta destranca no estalo
		else:
			_destranca()
	elif touching and not _touching:
		Game.audio.play_sfx("denied")
		if aviso_trancada != "":
			Game.legendas.legendar([aviso_trancada], 3.0, false)
	_touching = touching


func _destranca() -> void:
	trancada = false
	_want_open = true
	Particulas.emit(get_tree(), "brilho", get_rect().get_center(), 14)


func _apply(open: bool, silent := false) -> void:
	is_open = open
	if open:
		if is_in_group("solid"):
			remove_from_group("solid")
	else:
		add_to_group("solid")
	if not silent and not Engine.is_editor_hint():
		Game.audio.play_sfx("door")
	queue_redraw()


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	if _tranca_q >= 0.0:
		var antes := _tranca_q
		_tranca_q += FECHADURA_PASSO
		if antes < FECHADURA_ABRE and _tranca_q >= FECHADURA_ABRE and trancada:
			_destranca()
		if _tranca_q >= FECHADURA_QUADROS:
			_tranca_q = -1.0
		queue_redraw()
	elif trancada and not is_open:
		_try_unlock()
	_conta_para_fechar()
	if _want_open and not is_open:
		_apply(true)
	elif not _want_open and is_open and not Solids.corpo_em(get_tree(), get_rect()):
		_apply(false)
	# quadro da animacao de abrir/fechar (porteira ou porta de madeira); a logica (solida ou nao)
	# continua instantanea
	var alvo := CERCA_QUADROS - 1.0 if is_open else 0.0
	if is_open and _fechando > 0:
		alvo = (CERCA_QUADROS - 1.0) * float(_fechando) / fecha_depois
	if _cerca_q != alvo:
		_cerca_q = move_toward(_cerca_q, alvo, CERCA_PASSO)
		queue_redraw()


## Sinal solto com fecha_depois: conta os quadros e fecha no fim (se nada estiver no caminho).
func _conta_para_fechar() -> void:
	if _fechando <= 0:
		return
	_fechando -= 1
	if _fechando == 0:
		_want_open = false


func _draw_cerca() -> void:
	var alta := tiles_h >= 6 and Sprites.has_art("cerca_portao_alta")
	_draw_tiras("cerca_portao_alta" if alta else "cerca_portao", 96.0 if alta else 48.0)


## Porteira e grade: tiras de 'seg' px de altura empilhadas de baixo para cima, no quadro atual.
func _draw_tiras(arte: String, seg: float) -> void:
	var q := int(_cerca_q) if not Engine.is_editor_hint() else 0
	var h := 16.0 * tiles_h
	var tex := Sprites.art(arte)
	if tex == null:
		return
	for i in tiles_w:
		var y := 0.0  # de baixo para cima; o pedaco de cima e cortado pela altura da porta
		while y < h:
			var vis := minf(seg, h - y)
			draw_texture_rect_region(tex, Rect2(i * 16.0, -y - vis, 16.0, vis), Rect2(q * 16.0, seg - vis, 16.0, vis))
			y += seg


## Porta de madeira pelos quadros de porta_abrir.png, tile a tile (topo, meio repetido, base).
func _draw_porta_anim() -> void:
	var q := int(_cerca_q) if not Engine.is_editor_hint() else 0
	var tex := Sprites.art(PORTA_ARTE)
	var h := 16.0 * tiles_h
	for j in tiles_h:
		var banda := 1
		if j == 0:
			banda = 0
		elif j == tiles_h - 1:
			banda = 2
		var origem := Rect2(q * 16.0, banda * 16.0, 16.0, 16.0)
		for i in tiles_w:
			draw_texture_rect_region(tex, Rect2(i * 16.0, -h + j * 16.0, 16.0, 16.0), origem)


func _draw_fechadura() -> void:
	var w := 16.0 * tiles_w
	var h := 16.0 * tiles_h
	if Sprites.has_art(FECHADURA_ARTE):
		var q := clampi(int(_tranca_q), 0, FECHADURA_QUADROS - 1) if _tranca_q >= 0.0 else 0
		Sprites.draw_frame(self, FECHADURA_ARTE, Rect2(w * 0.5 - 8.0, -h * 0.5 - 8.0, 16, 16), q)
	elif trancada:
		Sprites.draw_frame(self, "porta", Rect2(w * 0.5 - 8.0, -h * 0.5 - 8.0, 16, 16), 3)


func _draw() -> void:
	if estilo_cerca:
		_draw_cerca()
		return
	if estilo_grade and Sprites.has_art("grade_levadica"):
		_draw_tiras("grade_levadica", 48.0)
		return
	if Sprites.has_art(PORTA_ARTE):
		_draw_porta_anim()
		if trancada or _tranca_q >= 0.0:
			_draw_fechadura()
		return
	# arte: assets/sprites/arte/porta.png (topo, meio, base, fechadura, batente aberto)
	var w := 16.0 * tiles_w
	var h := 16.0 * tiles_h
	if is_open and not Engine.is_editor_hint():
		for i in tiles_w:
			Sprites.draw_frame(self, "porta", Rect2(i * 16.0, -h, 16, 16), 4)
		return
	for j in tiles_h:
		var peca := 1
		if j == 0:
			peca = 0
		elif j == tiles_h - 1:
			peca = 2
		for i in tiles_w:
			Sprites.draw_frame(self, "porta", Rect2(i * 16.0, -h + j * 16.0, 16, 16), peca)
	if trancada:
		Sprites.draw_frame(self, "porta", Rect2(w * 0.5 - 8.0, -h * 0.5 - 8.0, 16, 16), 3)
