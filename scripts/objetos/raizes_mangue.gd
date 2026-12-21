@tool
extends Node2D
## Raizes de mangue: obstaculo grande e organico do brejo que troca a coluna de pedra de nadar
## por baixo (fase 3, fase2.tscn). O mangue e SOLIDO da superficie da agua para cima (altura_tiles
## blocos) e ate fundo_px abaixo dela; mais para baixo fica o vao aberto, por onde o pato passa
## mergulhando. As pontas das raizes penduradas no vao sao so enfeite (nao colidem).
## Arte (tools/arte/revisao_22_brejo_mangue.py, assets/sprites/arte/cenario/): mangue_tronco
## (2 variacoes que emendam na vertical), mangue_base (raizes na linha d'agua, 16 quadros),
## mangue_raizes (emaranhado afogado) e mangue_pontas (16 quadros). As pecas tem 48 px de largura:
## o miolo solido sao os 32 px do meio (2 blocos) e 8 px de cada lado sao raizes finas de enfeite.
##
## ORIGEM: canto ESQUERDO do miolo solido NA SUPERFICIE da agua (o y da superficie do no Agua =
## posicao dele - 16 * tiles_h). Para o tronco ir ate o teto da sala: altura_tiles = y / 16.
## Solido = Rect2(x, y - 16 * altura_tiles, 32, 16 * altura_tiles + fundo_px).
## Exemplo (a coluna antiga da fase2.tscn, colunas 68-69, linhas 0-21, agua com a superficie em
## y = 304 e o fundo em 384): posicao (1088, 304), altura_tiles = 19, fundo_px = 48 (vao de 32 px).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const TRONCO := "cenario/mangue_tronco"
const BASE := "cenario/mangue_base"
const RAIZES := "cenario/mangue_raizes"
const PONTAS := "cenario/mangue_pontas"
const LARGURA := 32.0  # miolo solido (2 blocos)
const ARTE_W := 48.0
const MARGEM := 8.0  # raizes finas de cada lado do miolo
const BASE_AGUA := 16.0  # linha d'agua na mangue_base (32 px de altura)
const QUADROS := 16
const FPS := 8.0
## Na frente da agua (no Agua com z_index -480: as raizes afogadas aparecem por cima do corpo
## d'agua) e atras do pato (-500 fica atras; o pato nunca entra no miolo).
const Z := -470

## Blocos solidos acima da superficie (o primeiro e o das raizes; os outros sao tronco).
@export_range(1, 64) var altura_tiles: int = 4:
	set(v):
		altura_tiles = maxi(1, v)
		queue_redraw()
## Px solidos abaixo da superficie (o emaranhado afogado). Use multiplos de 16; minimo 16.
@export_range(16, 160, 16) var fundo_px: int = 48:
	set(v):
		fundo_px = maxi(16, v)
		queue_redraw()

var _time := 0.0
var _q := -1


func _ready() -> void:
	add_to_group("solid")
	add_to_group("raizes_mangue")
	z_as_relative = false
	z_index = Z
	texture_filter = Sprites.ART_FILTER


## Som do passo do pato em cima (contrato de PassosPato).
func som_do_chao() -> String:
	return "madeira"


func get_rect() -> Rect2:
	var topo := global_position.y - 16.0 * altura_tiles
	return Rect2(global_position.x, topo, LARGURA, 16.0 * altura_tiles + fundo_px)


func _process(delta: float) -> void:
	_time += delta
	var q := int(_time * FPS)
	if q != _q:
		_q = q
		queue_redraw()


func _draw() -> void:
	var x := -MARGEM
	if not Sprites.has_art(BASE):
		# reserva sem a arte: o retangulo solido em madeira escura
		draw_rect(Rect2(0, -16.0 * altura_tiles, LARGURA, 16.0 * altura_tiles + fundo_px), Color("733e39"))
		return
	var q := posmod(int(_time * FPS) + int(position.x / 16.0) * 5, QUADROS)
	# tronco: do topo do solido ate a base (a base cobre o ultimo bloco acima da agua)
	for j in range(1, altura_tiles):
		Sprites.draw_art(self, TRONCO, x, -BASE_AGUA - 16.0 * j, j % 2, 2)
	Sprites.draw_art(self, BASE, x, -BASE_AGUA, q, QUADROS)
	# emaranhado afogado ate fundo_px (a base ja cobre os 16 px de baixo da superficie)
	var y := BASE_AGUA
	var tex := Sprites.art(RAIZES)
	while y < float(fundo_px):
		var h := minf(16.0, float(fundo_px) - y)
		draw_texture_rect_region(tex, Rect2(x, y, ARTE_W, h), Rect2(0, 0, ARTE_W, h))
		y += 16.0
	Sprites.draw_art(self, PONTAS, x, float(fundo_px), posmod(q + 3, QUADROS), QUADROS)
	if Engine.is_editor_hint():
		draw_rect(Rect2(0, -16.0 * altura_tiles, LARGURA, 16.0 * altura_tiles + fundo_px),
			Color(1, 0.4, 0.2, 0.8), false, 1.0)
