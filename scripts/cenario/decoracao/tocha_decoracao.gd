@tool
class_name TochaDecoracao
extends RefCounted
## Tocha de parede (tools/arte/revisao_15_tochas.py) e as luzes da decoracao. A tocha fica presa
## na parede da torre: a origem e o ponto de fixacao (o meio da placa de ferro), a chama fica
## 9 px acima. Tocha, velas, candelabro e janela com grade acendem o escuro da torre (grupo
## "luz", luzes() lida por luz.gd).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const QUADROS := PecaDecoracao.QUADROS

## cenario/tocha_parede.png: 16 quadros de 8x16. A origem e o pixel (4, 13) do quadro; ferro e
## cabo ficam parados, so a chama muda.
const TOCHA_ARTE := "cenario/tocha_parede"
const TOCHA_APAGADA := "cenario/tocha_apagada"  # tools/arte/revisao_58_poco.py
const TOCHA_FIXACAO := Vector2(4.0, 13.0)
const FPS_TOCHA := 12.0  # chama da tocha
## Chama em relacao a origem (onde a luz nasce) e a luz dela, iguais as da tocha antiga.
const TOCHA_CHAMA := Vector2(0.0, -9.0)
const TOCHA_RAIO := 60.0
const TOCHA_PISCA := 3.0      # px a mais no raio quando a chama sobe
const TOCHA_PISCA_S := 0.17   # cada passo do piscar (s)
const LUZ_TOCHA := Color(1.0, 0.86, 0.6)
## Velas e candelabro tremem 2 px no raio; a janela nao treme.
const CHAMA_TREMOR := 2.0
## Luz das velas, do candelabro, da janela, do lampiao e dos vaga-lumes: [desvio da origem, raio, cor, forca].
const LUZ_TORRE := {
	TipoDecoracao.VELAS: [Vector2(-1.0, -12.0), 34.0, Color(1.0, 0.86, 0.6), 0.85],
	TipoDecoracao.CANDELABRO: [Vector2(0.0, -37.0), 48.0, Color(1.0, 0.86, 0.6), 0.9],
	TipoDecoracao.JANELA_GRADE: [Vector2(0.0, 16.0), 40.0, Color(0.7, 0.8, 1.0), 0.6],
	TipoDecoracao.LAMPIAO: [Vector2(2.0, -20.0), 64.0, Color(1.0, 0.86, 0.6), 1.0],
	TipoDecoracao.VAGALUMES: [Vector2(0.0, -10.0), 52.0, Color(1.0, 0.95, 0.6), 0.9],
}


## O tipo acende o escuro (entra no grupo "luz")?
static func ilumina(tipo: int) -> bool:
	return tipo == TipoDecoracao.TOCHA or LUZ_TORRE.has(tipo)


func desenhadores() -> Dictionary:
	return {TipoDecoracao.TOCHA: tocha}


func tocha(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	if not Sprites.has_art(TOCHA_ARTE):
		return
	if peca.apagada:
		Sprites.draw_art(canvas, TOCHA_APAGADA, -TOCHA_FIXACAO.x, -TOCHA_FIXACAO.y)
		return
	Sprites.draw_art(canvas, TOCHA_ARTE, -TOCHA_FIXACAO.x, -TOCHA_FIXACAO.y,
		peca.quadro_chama(FPS_TOCHA), QUADROS)


## Luzes da peca em 'origem' (mundo) para luz.gd: [posicao (mundo), raio, cor, forca, true]. O
## ultimo campo marca luz da parede (como as janelas do fundo): as pedras que caem
## nao se deixam clarear por ela (plataforma_cai.gd). Tipos que nao iluminam devolvem [].
static func luzes(tipo: int, origem: Vector2, tempo: float) -> Array:
	if LUZ_TORRE.has(tipo):
		return [_luz_da_torre(tipo, origem, tempo)]
	if tipo != TipoDecoracao.TOCHA:
		return []
	var p := origem + TOCHA_CHAMA
	var pisca := TOCHA_PISCA if _chama_alta(tempo, p.x) else 0.0
	return [[p, TOCHA_RAIO + pisca, LUZ_TOCHA, 1.0, true]]


static func _luz_da_torre(tipo: int, origem: Vector2, tempo: float) -> Array:
	var l: Array = LUZ_TORRE[tipo]
	var lp: Vector2 = origem + (l[0] as Vector2)
	var tremor := 0.0
	if tipo != TipoDecoracao.JANELA_GRADE and _chama_alta(tempo, lp.x):
		tremor = CHAMA_TREMOR
	return [lp, float(l[1]) + tremor, l[2], float(l[3]), true]


## A chama sobe 1 passo em cada 3 (passos de TOCHA_PISCA_S), defasada pelo x.
static func _chama_alta(tempo: float, x: float) -> bool:
	return int(tempo / TOCHA_PISCA_S + x) % 3 == 0
