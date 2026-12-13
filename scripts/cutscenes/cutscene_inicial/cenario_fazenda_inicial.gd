class_name CenarioFazendaCutscene
extends RefCounted
## Cenario da cutscene inicial: o fundo das fases de ceu aberto (parallax.gd: manha, torre do
## gaviao bem longe) e, na frente dele, o celeiro, a arvore, a cerca e o chao de grama.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const ParallaxScript := preload("res://scripts/cenario/parallax.gd")
const Roteiro := preload("res://scripts/cutscenes/cutscene_inicial/roteiro_inicial.gd")

const CELEIRO_X := 8.0
const ARVORE_X := 300.0
const CERCA_X := 200.0  # canto esquerdo da cerca (entre o casal parado e a arvore)
const CERCA_N := 6  # mouroes da cerca (quadros de 16 px da tira cenario/cerca)
const CERCA_QUADROS := 3  # ponta esquerda, meio, ponta direita

var _relogio: RelogioCutscene


func _init(relogio: RelogioCutscene) -> void:
	_relogio = relogio


## O fundo e um no proprio (desenha relativo a camera), atras de tudo.
static func criar_fundo() -> Node2D:
	var fundo := ParallaxScript.new()
	fundo.hora = 0
	fundo.mostrar_torre = true
	fundo.torre_distancia = 0
	fundo.mostrar_celeiro = false
	fundo.z_index = -10
	return fundo


## Celeiro, arvore e cerca da fazenda (atras do casal) e o chao.
func desenhar(ci: CanvasItem) -> void:
	var chao_y := Roteiro.FLOOR_Y
	Sprites.draw_art(ci, "cenario/celeiro", CELEIRO_X, chao_y - Sprites.art_size("cenario/celeiro").y)
	_desenhar_arvore(ci, chao_y)
	_desenhar_cerca(ci, chao_y)
	_desenhar_chao(ci, chao_y)


## Tronco e copa sao do mesmo tamanho e vao no mesmo ponto (como decoracao.gd); a copa balanca
## ao vento (tira de 16 quadros do tamanho do tronco, se existir).
func _desenhar_arvore(ci: CanvasItem, chao_y: float) -> void:
	var arv := Sprites.art_size("cenario/arvore_copa")
	Sprites.draw_art(ci, "cenario/arvore_tronco", ARVORE_X, chao_y - arv.y)
	var copa_n := maxi(1, int(arv.x / Sprites.art_size("cenario/arvore_tronco").x))
	Sprites.draw_art(ci, "cenario/arvore_copa", ARVORE_X, chao_y - arv.y,
		int(fposmod(_relogio.t * 8.0, float(copa_n))), copa_n)


## Cerca continua como a do tutorial (decoracao.gd): um mourao a cada 16 px (largura do quadro
## da tira), ponta esquerda, meios e ponta direita fechando as tabuas.
func _desenhar_cerca(ci: CanvasItem, chao_y: float) -> void:
	var cerca := Sprites.art_size("cenario/cerca", CERCA_QUADROS)
	for i in CERCA_N:
		Sprites.draw_art(ci, "cenario/cerca", CERCA_X + i * cerca.x, chao_y - cerca.y,
			_quadro_cerca(i), CERCA_QUADROS)


static func _quadro_cerca(i: int) -> int:
	if i == 0:
		return 0
	if i == CERCA_N - 1:
		return 2
	return 1


## Chao de grama do tileset (topo na linha 1, terra na 3).
func _desenhar_chao(ci: CanvasItem, chao_y: float) -> void:
	var tiles := Sprites.art("tileset_grama")
	if tiles == null:
		return
	for x in range(0, TelaJanela.TELA.x + 16, 16):
		ci.draw_texture_rect_region(tiles, Rect2(x, chao_y, 16, 16), Rect2(16, 16, 16, 16))
		for y in range(int(chao_y) + 16, TelaJanela.TELA.y + 16, 16):
			ci.draw_texture_rect_region(tiles, Rect2(x, y, 16, 16), Rect2(16, 48, 16, 16))
