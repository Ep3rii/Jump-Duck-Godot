class_name Revoada
extends RefCounted
## As aves soltas voando juntas para longe: so desenho. O viveiro (fase 10) a solta quando o teto abre e a
## cutscene final a mostra passando ao fundo (decisao do dono, 2026-12-22).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const QUADROS := 16
const FPS := 24.0
## Cada ave sai num ponto e num passo proprios, sempre os mesmos: a revoada nao pisca nem sorteia.
const ESPALHA := Vector2(37.0, 23.0)


## 'quantas' aves que sairam de 'area' ha 't' segundos com a velocidade media 'vel' (px/s).
static func desenhar(ci: CanvasItem, artes: Array[String], area: Rect2, quantas: int, vel: Vector2, t: float) -> void:
	for i in quantas:
		var saida := area.position + Vector2(fposmod(i * ESPALHA.x, area.size.x), fposmod(i * ESPALHA.y, area.size.y))
		var ritmo := 0.8 + 0.4 * float(i * 7 % quantas) / quantas
		var lugar := saida + vel * ritmo * t + Vector2(0.0, sin(t * 2.0 + i) * 5.0)
		Sprites.draw_art(ci, artes[i % artes.size()], roundf(lugar.x), roundf(lugar.y),
			posmod(int(t * FPS) + i * 5, QUADROS), QUADROS)
