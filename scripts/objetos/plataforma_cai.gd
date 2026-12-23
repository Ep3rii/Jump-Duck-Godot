@tool
extends Node2D
## Plataforma que cai (pedra na torre, tabua podre nas palafitas do brejo): solida, com rachaduras.
## Pisou (o pato ou uma caixa), ela treme por meio segundo, despenca (deixa de ser solida) e volta para o lugar alguns
## segundos depois (so volta se nada estiver no caminho).
## Origem no canto INFERIOR esquerdo, 1 tile de altura, largura em tiles de 16 px.
## Some caindo e reaparece em pixel: o alfa do desenho vira quadriculado (PixelFx.material_dither,
## Bayer 4x4), cada pixel cheio ou vazio, em degraus de 1/16 -- nunca meio transparente.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")
const Solids := preload("res://scripts/nucleo/solids.gd")

@export var tiles_w: int = 2:
	set(v):
		tiles_w = v
		queue_redraw()
## De que e feita: muda o desenho e o som do passo.
@export_enum("pedra", "madeira") var material_da_peca := "pedra":
	set(v):
		material_da_peca = v
		queue_redraw()
## Frames tremendo antes de cair.
@export var tempo_tremendo := 30
## Frames ate voltar depois de cair.
@export var tempo_volta := 180

const Particulas := preload("res://scripts/cenario/particulas.gd")
const FALL_SHOW_PX := 120.0  # depois de cair isso, some (ate voltar)
const TREMOR_DA_BADALADA := 12  # quadros: o balanco do sino ja foi o aviso
const MARGEM_TELA := 32.0  # folga (px) em volta da tela para ainda redesenhar

const COL_LIGHT := Color("#ead4aa")  # poeira (Endesga 32)

## pedra_cai.png (tools/arte/revisao_06_mecanismos.py): 2 linhas de 16 quadros de 16x16. Linha 0:
## a rachadura cresce durante o tremor (quadro 0 = inteira, parada). Linha 1: o bloco se desfaz em
## lascas enquanto cai, e a mesma linha tocada ao contrario o refaz na volta. Arte antiga (1 linha,
## 2 quadros: inteira e rachada) continua funcionando.
const PEDRA_QUADROS := 16
## As duas tiras tem o mesmo arranjo (madeira: tools/arte/revisao_47_palafitas.py).
const ARTE_DO_MATERIAL := {"pedra": "pedra_cai", "madeira": "tabua_podre"}
## Grossura solida (px), a do desenho: por baixo da tabua o pato passa onde nao ha madeira.
const ALTURA_DO_MATERIAL: Dictionary[String, float] = {"pedra": 16.0, "madeira": 8.0}

var state := "parada"  # parada | tremendo | caindo | voltando
var _timer := 0
var _fall_y := 0.0
var _fall_v := 0.0
var _fade := 1.0
var _anim := 0.0


func _ready() -> void:
	material = PixelFx.material_dither()
	add_to_group("plataforma_cai")
	add_to_group("na_frente_da_parede")
	if not Engine.is_editor_hint():
		add_to_group("solid")


## Som do passo do pato em cima (contrato de PassosPato).
func som_do_chao() -> String:
	return material_da_peca


func _arte() -> String:
	return ARTE_DO_MATERIAL[material_da_peca]


func get_rect() -> Rect2:
	return Rect2(global_position.x, global_position.y - 16.0, 16.0 * tiles_w,
		ALTURA_DO_MATERIAL[material_da_peca])


## Parada, ela tampa a parede (LugaresTorre).
func caixa_na_frente() -> Rect2:
	return get_rect()


## A badalada do sino (sino.gd) derruba a pedra mesmo sem ninguem em cima.
func desabar() -> void:
	if state != "parada":
		return
	state = "tremendo"
	_timer = TREMOR_DA_BADALADA


## Algo com peso (pato, caixa) em pe em cima: o pe na altura do topo, encostando.
func _stepped_on() -> bool:
	var r := get_rect()
	for n in get_tree().get_nodes_in_group("weight"):
		if _pisando_em(n, r):
			return true
	return false


## O no do grupo "weight" (contrato: get_mask(), ver solids.gd corpo_em) tem o pe no topo de r?
## Pato morto nao conta.
func _pisando_em(n: Node, r: Rect2) -> bool:
	if n.is_queued_for_deletion() or not n.has_method("get_mask"):
		return false
	var m: Rect2 = n.get_mask()
	var feet := Rect2(m.position.x, m.end.y, m.size.x, 1.0)
	if absf(m.end.y - r.position.y) >= 0.6 or not feet.intersects(r):
		return false
	return not (n is Player and (n as Player).corpo.player_state == "dead")


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	_anim += 1.0
	match state:
		"parada":
			_passo_parada()
		"tremendo":
			_passo_tremendo()
		"caindo":
			_passo_caindo()
		"voltando":
			_passo_voltando()
	# fora da tela (com folga) nao redesenha: o proximo quadro na tela ja pega o estado atual
	if _na_tela():
		queue_redraw()


func _passo_parada() -> void:
	if not _stepped_on():
		return
	state = "tremendo"
	_timer = tempo_tremendo
	Game.audio.play_sfx("crack")


func _passo_tremendo() -> void:
	_timer -= 1
	if _timer > 0:
		return
	state = "caindo"
	_timer = tempo_volta
	_fall_y = 0.0
	_fall_v = 0.0
	remove_from_group("solid")
	Particulas.emit(get_tree(), "pedrinha", get_rect().get_center(), 6)
	Game.audio.play_sfx("fall")


## So volta a ser solida se nada (pato, caixa, inimigo) estiver no lugar dela.
func _passo_caindo() -> void:
	_timer -= 1
	_fall_v = minf(_fall_v + 0.3, 6.0)
	_fall_y += _fall_v
	if _timer > 0 or Solids.corpo_em(get_tree(), get_rect()):
		return
	state = "voltando"
	_fade = 0.0
	add_to_group("solid")


func _passo_voltando() -> void:
	_fade = minf(1.0, _fade + 0.05)
	if _fade >= 1.0:
		state = "parada"


## Area desenhada (a pedra, mais o tremor e a queda) cruza a tela com MARGEM_TELA de folga?
func _na_tela() -> bool:
	var r := get_rect().grow_individual(1.0, 0.0, 1.0, maxf(_fall_y, 0.0))
	return r.intersects(Rect2(Game.sala.cam_pos, Game.sala.view_size).grow(MARGEM_TELA))


func _draw() -> void:
	var w := 16.0 * tiles_w
	var o := Vector2.ZERO
	var a := 1.0
	if state == "tremendo":
		o.x = 1.0 if int(_anim / 2.0) % 2 == 0 else -1.0
	elif state == "caindo":
		if _fall_y > FALL_SHOW_PX:
			return
		o.y = floorf(_fall_y)
		a = clampf(1.0 - _fall_y / 120.0, 0.0, 1.0)
	elif state == "voltando":
		a = _fade
	var ql := _quadro()
	var q := ql.x
	var linha := ql.y
	var luz: PeliculaLuz = null
	if not Engine.is_editor_hint() and is_inside_tree():
		luz = get_tree().get_first_node_in_group("pelicula_luz") as PeliculaLuz
	var area := Rect2(global_position + Vector2(o.x, o.y - 16.0), Vector2(w, 16.0))
	if luz == null or not luz.fundo_ilumina(area):
		var tex := Sprites.art(_arte())
		var origem := Rect2(q * 16.0, linha * 16.0, 16.0, 16.0)
		for k in tiles_w:
			draw_texture_rect_region(tex, Rect2(o.x + k * 16.0, o.y - 16.0, 16, 16), origem, Color(1, 1, 1, a))
	else:
		_draw_sem_clareira(luz, o, q, a, linha)
	# poeira caindo enquanto treme
	if state == "tremendo":
		for i in 3:
			var px := fposmod(i * 11.0 + _anim * 0.7, w)
			var py := fposmod(_anim * 1.5 + i * 7.0, 14.0)
			draw_rect(Rect2(px, py + 1.0, 1, 1), COL_LIGHT)


## Quadro (x) e linha (y) de pedra_cai.png para o estado atual.
func _quadro() -> Vector2i:
	if Sprites.art(_arte()).get_height() < 32:
		# arte antiga: pedra inteira parada; rachada tremendo, caindo e voltando
		return Vector2i(0 if state == "parada" else 1, 0)
	var ultimo := PEDRA_QUADROS - 1
	match state:
		"tremendo":
			var t := 1.0 - float(_timer) / maxf(1.0, float(tempo_tremendo))
			return Vector2i(clampi(int(t * PEDRA_QUADROS), 0, ultimo), 0)
		"caindo":
			return Vector2i(clampi(int(_fall_y / FALL_SHOW_PX * PEDRA_QUADROS), 0, ultimo), 1)
		"voltando":
			return Vector2i(clampi(int((1.0 - _fade) * PEDRA_QUADROS), 0, ultimo), 1)
	return Vector2i.ZERO


## Perto de uma tocha a pelicula de luz (luz.gd) clareia so parte das pedras e o mesmo
## objeto aparece em duas cores na tela. Aqui cada pixel desconta a luz que as tochas e
## janelas da parede vao somar nele: a pedra fica no tom da luz ambiente (ou do brilho do
## pato, que continua valendo), igual em qualquer lugar.
## A conta e feita em blocos de 2x2 px (as faixas de luz sao largas) e pixels vizinhos de
## mesma luz vao num desenho so (uma faixa por linha).
func _draw_sem_clareira(luz: PeliculaLuz, o: Vector2, q: int, a: float, linha := 0) -> void:
	var canto := global_position + o + Vector2(0.0, -16.0)
	var lista: Array = luz.perto(Rect2(canto, Vector2(16 * tiles_w, 16.0)))
	for y in range(0, 16, 2):
		_linha_sem_clareira(luz, lista, o, q, a, linha, y)


## Linhas y e y + 1 das pedras, em faixas de pixels vizinhos com a mesma luz descontada.
func _linha_sem_clareira(luz: PeliculaLuz, lista: Array, o: Vector2, q: int, a: float, linha: int,
		y: int) -> void:
	var tex := Sprites.art(_arte())
	var s := float(Sprites.QUADRO_DE.get(_arte(), Sprites.QUADRO)) / 16.0
	var w := 16 * tiles_w
	var base := global_position + o + Vector2(1.0, -15.0)  # centro de cada bloco de 2x2
	var x0 := 0
	var cor0 := Color.WHITE
	var x := 0
	while x <= w:
		var cor := Color.WHITE if x >= w else _cor_sem_clareira(luz, lista, base + Vector2(x, y), a)
		if x == w or (x > x0 and not cor.is_equal_approx(cor0)):
			_faixa(tex, o, q, s, x0, x, y, cor0, linha)
			x0 = x
		if x == x0:
			cor0 = cor
		x += 2


## Cor que desconta no ponto pp a luz das tochas e janelas da parede.
func _cor_sem_clareira(luz: PeliculaLuz, lista: Array, pp: Vector2, a: float) -> Color:
	var l: Color = luz.luz_em(pp, false, lista)
	var sem: Color = luz.luz_em(pp, true, lista)
	return Color(sem.r / l.r, sem.g / l.g, sem.b / l.b, a)


## Faixa de pixels [x0, x1) das linhas y e y + 1 das pedras, cortada nos limites de cada tile.
func _faixa(tex: Texture2D, o: Vector2, q: int, s: float, x0: int, x1: int, y: int, cor: Color,
		linha := 0) -> void:
	var x := x0
	while x < x1:
		var fim := mini(x1, (floori(x / 16.0) + 1) * 16)
		var u := float(x % 16)
		var n := float(fim - x)
		draw_texture_rect_region(tex, Rect2(o.x + x, o.y - 16.0 + y, n, 2.0),
			Rect2(q * 16.0 * s + u * s, (linha * 16.0 + y) * s, n * s, 2.0 * s), cor)
		x = fim
