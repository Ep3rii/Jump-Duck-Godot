@tool
class_name FrentePortaoTopo
extends Node2D
## Camada da FRENTE do portao do topo (portao_topo.gd, lote 35,
## tools/arte/revisao_35_portao_frente.py): no filho "Frente", com z absoluto Z_FRENTE, logo na
## frente do Jogador (-500). Desenha a ombreira + a folha do lado por onde o pato entra/sai
## (lado), uma sombra pontilhada na metade de dentro do vao e o MURO de pedra da ombreira ate a
## borda da sala; e a chave voando, por cima de tudo do portao, ate entrar na fechadura.
## Cada pixel da frente e copia do fundo: sem o pato nada muda; com ele, a frente o cobre.
## Nao vai para a cena salva (sem owner): o no do portao a cria tambem no editor.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

## O lado direito e o esquerdo (mesmos 16 quadros do fundo) e o muro (16x64).
const ARTE_FRENTE := "portao_topo_frente"
const ARTE_FRENTE_ESQ := "portao_topo_frente_esq"
const ARTE_MURO := "portao_topo_muro"
const MURO_W := 16.0
const MURO_MAX := 512.0
## z absoluto da frente: na frente do Jogador (-500), atras das placas (-450) e particulas (-440).
const Z_FRENTE := -490
## Sem largura da sala (no editor, fora de uma fase) o muro tem este tanto.
const MURO_EDITOR := 32.0

## Lado (1 direita, -1 esquerda) da ombreira na frente do pato (PortaoTopo.lado_frente()).
var lado: int = 1
## Muro em px a partir da ombreira: -1 = ate a borda da sala, 0 = sem muro.
var muro_frente: float = -1.0
var _quadro_arte: Callable  # () -> int: o quadro da arte do portao agora
var _largura_sala: Callable  # () -> float: largura da sala (0 = desconhecida)
var _desenhar_chave: Callable  # (frente: Node2D) -> void: a chave voando, se estiver


func _init(quadro_arte: Callable, largura_sala: Callable, desenhar_chave: Callable) -> void:
	_quadro_arte = quadro_arte
	_largura_sala = largura_sala
	_desenhar_chave = desenhar_chave
	name = "Frente"
	z_as_relative = false
	z_index = Z_FRENTE


## Largura (px) do muro da frente: muro_frente, ou (-1) ate a borda da sala no lado da frente.
func muro_largura() -> float:
	if muro_frente >= 0.0:
		return muro_frente
	var sala: float = _largura_sala.call()
	if sala <= 0.0:
		return MURO_EDITOR
	var x := roundf(global_position.x)
	var meia := FolhasPortaoTopo.LARGURA * 0.5
	var w := sala - (x + meia) if lado > 0 else x - meia
	return clampf(w, 0.0, MURO_MAX)


func _draw() -> void:
	var meia := FolhasPortaoTopo.LARGURA * 0.5
	var arte := ARTE_FRENTE if lado > 0 else ARTE_FRENTE_ESQ
	if Sprites.has_art(arte):
		Sprites.draw_art(self, arte, -meia, -FolhasPortaoTopo.ALTURA, _quadro_arte.call(),
			FolhasPortaoTopo.QUADROS)
	var w := muro_largura()
	if w > 0.0 and Sprites.has_art(ARTE_MURO):
		_desenha_muro(w, Sprites.art(ARTE_MURO))
	_desenhar_chave.call(self)


## O muro em blocos de MURO_W a partir da ombreira. Para a esquerda o pedaco cortado fica na
## ponta de fora (a emenda com a ombreira e sempre a do lado direito do bloco).
func _desenha_muro(w: float, textura: Texture2D) -> void:
	var feito := 0.0
	while feito < w:
		var pedaco := minf(MURO_W, w - feito)
		_desenha_bloco_de_muro(textura, feito, pedaco)
		feito += pedaco


func _desenha_bloco_de_muro(textura: Texture2D, feito: float, pedaco: float) -> void:
	var meia := FolhasPortaoTopo.LARGURA * 0.5
	var altura := FolhasPortaoTopo.ALTURA
	if lado > 0:
		draw_texture_rect_region(textura, Rect2(meia + feito, -altura, pedaco, altura),
			Rect2(0.0, 0.0, pedaco, altura))
		return
	draw_texture_rect_region(textura, Rect2(-meia - feito - pedaco, -altura, pedaco, altura),
		Rect2(MURO_W - pedaco, 0.0, pedaco, altura))
