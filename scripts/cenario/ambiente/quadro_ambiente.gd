class_name QuadroAmbiente
extends RefCounted
## Quadros das tiras do Ambiente (assets/sprites/arte/ambiente/, tools/arte/revisao_12_ambiente.py):
## celulas de 8x8, 16 por linha, desenhadas 1:1.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const CELULA := Vector2(8, 8)
const QUADROS := 16


## Desenha no 'canvas' o quadro q da linha 'linha' da tira 'nome' com o canto em pos.
## espelha = vira na horizontal dentro da propria celula.
static func desenhar(canvas: CanvasItem, nome: String, linha: int, q: int, pos: Vector2,
		espelha := false) -> void:
	var src := Rect2(posmod(q, QUADROS) * CELULA.x, linha * CELULA.y, CELULA.x, CELULA.y)
	if not espelha:
		canvas.draw_texture_rect_region(Sprites.art(nome), Rect2(pos, CELULA), src)
		return
	canvas.draw_set_transform(pos + Vector2(CELULA.x, 0), 0.0, Vector2(-1, 1))
	canvas.draw_texture_rect_region(Sprites.art(nome), Rect2(Vector2.ZERO, CELULA), src)
	canvas.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
