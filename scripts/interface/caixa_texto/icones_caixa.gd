class_name IconesCaixa
extends RefCounted
## Icones animados das caixas de texto: a seta para CIMA piscando sobre a placa (16 quadros de
## 9x10) e a setinha para BAIXO no canto da fala que espera o jogador (16 quadros de 7x8).
## Arte de tools/arte/revisao_17_caixa.py; sem ela, um triangulo piscando (reserva).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const ICONE_LER := "ui/icone_ler"
const ICONE_LER_TAM := Vector2(9, 10)
const SETA_AVANCAR := "ui/seta_avancar"
const SETA_AVANCAR_TAM := Vector2(7, 8)
const ICONE_FPS := 12.0


## Icone animado (ICONE_LER ou SETA_AVANCAR) com o canto em (x, y); 't' = segundos.
static func desenha(ci: CanvasItem, nome: String, x: float, y: float, t: float,
		alfa := 1.0) -> void:
	var q := int(t * ICONE_FPS) % 16
	if Sprites.has_art(nome):
		Sprites.draw_art(ci, nome, floorf(x), floorf(y), q, 16, Color(1, 1, 1, alfa))
		return
	# reserva: triangulo piscando
	if q >= 12:
		return
	if nome == ICONE_LER:
		var cor := Color(TextoCaixa.COR_NOME, alfa)
		for i in 4:
			ci.draw_rect(Rect2(floorf(x) + 4 - i, floorf(y) + 1 + i, 1 + i * 2, 1), cor)
		ci.draw_rect(Rect2(floorf(x) + 3, floorf(y) + 5, 3, 3), cor)
		return
	for i in 3:
		ci.draw_rect(Rect2(floorf(x) + 1 + i, floorf(y) + 2 + i, 5 - i * 2, 1),
			Color(TextoCaixa.COR_TEXTO, alfa))
