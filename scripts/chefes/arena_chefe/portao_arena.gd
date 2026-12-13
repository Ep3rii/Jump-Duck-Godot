class_name PortaoArena
extends Node2D
## Portao de 16x48 das arenas de chefe (arena_chefe.gd), com 16 quadros (0 = aberto, 15 =
## fechado). Solido de verdade (grupo "solid" com get_rect(), solids.gd) desde que comeca a
## fechar ate terminar de abrir. Arte: tools/arte/revisao_05_chefes.py.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

## px da barreira visiveis em cada quadro (igual a PORTAO_ALTURAS em tools/arte/objetos.py)
const ALTURAS: Array[int] = [2, 3, 5, 8, 12, 17, 23, 30, 38, 47, 48, 44, 48, 46, 48, 48]
const FECHADO := 15
const PASSO := 2  # quadros de fisica por quadro da animacao (16 quadros = ~0,53 s)
## Caixa solida = parte cheia do desenho FECHADO (portao_*.png, quadro 15): na fazenda os
## 4 px de cima sao so juncos (o pato nao pode ficar em cima deles flutuando); na torre a
## ultima linha e vazia (vao de 1 px entre a grade e o chao).
const CAIXA: Dictionary = {"fazenda": [4.0, 44.0], "torre": [0.0, 47.0]}  # [topo, altura] em px
## Quem esta dentro do portao o impede de comecar a fechar (nao prende ninguem).
const GRUPOS_QUE_SEGURAM: Array[String] = ["player", "enemy", "weight"]
const COR_TORRE_FUNDO := Color("262b44")
const COR_TORRE_GRADE := Color("8b9bb4")
const COR_FAZENDA_TERRA := Color("b86f50")
const COR_FAZENDA_GRAMA := Color("63c74d")

var tipo: String = "fazenda"
## Parede invisivel: nao desenha e o solido vai de 'topo_invisivel' ate o pe do portao.
var invisivel: bool = false
var topo_invisivel: float = 0.0
var quadro: int = 0
var alvo: int = 0
var _passo: int = 0


func _init(tipo_portao: String, canto: Vector2) -> void:
	tipo = tipo_portao
	top_level = true
	position = canto.round()
	z_as_relative = false
	z_index = -745  # na frente do terreno (-800/-900), atras de itens, bichos e pato
	texture_filter = Sprites.ART_FILTER
	name = "Portao"


func get_rect() -> Rect2:
	if invisivel:
		var topo := minf(topo_invisivel, position.y - Sprites.PORTAO_TAM.y)
		return Rect2(position.x, topo, Sprites.PORTAO_TAM.x, position.y - topo)
	var c: Array = CAIXA.get(tipo, [0.0, Sprites.PORTAO_TAM.y])
	return Rect2(position.x, position.y - Sprites.PORTAO_TAM.y + c[0], Sprites.PORTAO_TAM.x, c[1])


func fechado() -> bool:
	return quadro == FECHADO and alvo == FECHADO


func aberto() -> bool:
	return quadro == 0 and alvo == 0


func fechar(na_hora := false) -> void:
	alvo = FECHADO
	if na_hora:
		quadro = FECHADO
	if na_hora or not _bloqueado():
		add_to_group("solid")  # solido desde o primeiro quadro do fechamento
	queue_redraw()


func abrir(na_hora := false) -> void:
	alvo = 0
	if na_hora:
		quadro = 0
		_passo = 0
		if is_in_group("solid"):
			remove_from_group("solid")
	queue_redraw()


## Um passo de fisica (a arena chama todo quadro).
func passo() -> void:
	if quadro == alvo:
		return
	if alvo > quadro and not is_in_group("solid"):
		if _bloqueado():
			return
		add_to_group("solid")
	_passo += 1
	if _passo < PASSO:
		return
	_passo = 0
	quadro += 1 if alvo > quadro else -1
	if quadro == 0 and is_in_group("solid"):
		remove_from_group("solid")
	queue_redraw()


## Algo (pato, inimigo, caixa) dentro do portao: espera para nao prender ninguem. O contrato
## e get_mask(), que pato, inimigos e caixas tem (tipos diferentes no mesmo laco).
func _bloqueado() -> bool:
	var r := get_rect()
	for grupo in GRUPOS_QUE_SEGURAM:
		if _algum_do_grupo_em(grupo, r):
			return true
	return false


## Contrato dos grupos de GRUPOS_QUE_SEGURAM: get_mask() -> Rect2 (ver Solids.corpo_em).
func _algum_do_grupo_em(grupo: String, r: Rect2) -> bool:
	for n in get_tree().get_nodes_in_group(grupo):
		if n.is_queued_for_deletion() or not n.has_method("get_mask"):
			continue
		if r.intersects(n.get_mask()):
			return true
	return false


func _draw() -> void:
	if invisivel:
		return
	var nome: String = Sprites.PORTOES.get(tipo, "portao_fazenda")
	if Sprites.has_art(nome):
		Sprites.draw_art(self, nome, 0.0, -Sprites.PORTAO_TAM.y, quadro, Sprites.PORTAO_QUADROS)
		return
	_desenha_reserva()


## Reserva (arte ainda nao gravada): blocos lisos com a mesma altura da animacao.
func _desenha_reserva() -> void:
	var tam := Sprites.PORTAO_TAM
	var h := float(ALTURAS[quadro])
	if tipo == "torre":
		draw_rect(Rect2(0, -tam.y, tam.x, h), COR_TORRE_FUNDO)
		for x in [2.0, 7.0, 12.0]:
			draw_rect(Rect2(x, -tam.y, 2, h - 1.0), COR_TORRE_GRADE)
		return
	draw_rect(Rect2(1, -h, tam.x - 2.0, h), COR_FAZENDA_TERRA)
	draw_rect(Rect2(1, -h, tam.x - 2.0, minf(h, 5.0)), COR_FAZENDA_GRAMA)
