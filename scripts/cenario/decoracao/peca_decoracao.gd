@tool
class_name PecaDecoracao
extends RefCounted
## O que os desenhadores da Decoracao (familias em scripts/cenario/decoracao/) leem da peca: os
## @export do no, a posicao e o relogio. Tambem desenha as pecas com o pe no meio da base, a
## forma mais comum.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

## A ultima linha da arte (contorno de baixo) fica inteira em cima da borda do chao, como o pe
## do pato (arte 1:1: 1 pixel do arquivo = 1 pixel do jogo, sem meio pixel).
const BASE := 0.0
## Quadros das tiras animadas de cenario.
const QUADROS := 16
## Defasagem do vento por x (cada peca balanca num tempo proprio).
const FASE_X := 0.13
## Defasagem das chamas por x (velas, candelabro, tocha).
const FASE_X_CHAMA := 0.37

var tipo: int = 0
var tiles_w: int = 3
var tiles_h: int = 4
var variacao: int = -1
var espelhado: bool = false
var posicao: Vector2 = Vector2.ZERO
var tempo: float = 0.0


## Quadro (0..15) de um loop de vento a 'fps', com fase diferente para cada objeto.
func quadro(fps: float) -> int:
	return int(fposmod(tempo * fps + posicao.x * FASE_X, float(QUADROS)))


## Quadro (0..15) de uma chama a 'fps' (mesmo ritmo da tocha antiga do parallax).
func quadro_chama(fps: float) -> int:
	return int(fposmod(tempo * fps + posicao.x * FASE_X_CHAMA, float(QUADROS)))


## Variacao fixa pela posicao (cogumelos, toco e as pecas da torre), ou a de 'variacao'.
func variacao_de(n: int) -> int:
	if variacao >= 0:
		return mini(variacao, n - 1)
	return posmod(int(posicao.x / 16.0) * 7 + int(posicao.y / 16.0) * 3, n)


## Peca com o pe no meio da base (origem no chao).
static func desenhar_pe_no_chao(canvas: CanvasItem, arte: String, n: int, q: int) -> void:
	if not Sprites.has_art(arte):
		return
	var tam := Sprites.art_size(arte, n)
	Sprites.draw_art(canvas, arte, -floorf(tam.x * 0.5), -tam.y + BASE, q, n)
