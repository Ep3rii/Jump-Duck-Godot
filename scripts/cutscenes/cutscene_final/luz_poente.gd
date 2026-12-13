class_name LuzPoente
extends RefCounted
## Luz do por do sol da cutscene final, em degraus (PASSOS_LUZ tons), nao num degrade continuo.
## Arte de tools/arte/revisao_08_cutscene.py: cada camada e cada tira tem uma versao pintada para
## cada degrau ('<nome>_poente', os degraus empilhados na vertical), nada de tingir por codigo;
## sem ela, a arte original nas proprias cores.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PASSOS_LUZ := 6
const SUFIXO := "_poente"


## O tom da luz em degraus (0, 1/5 .. 1): o cenario escurece de tom em tom.
static func luz_degrau(k: float) -> float:
	return floorf(k * (PASSOS_LUZ - 1) + 0.5) / float(PASSOS_LUZ - 1)


## Indice do degrau (0 = tarde .. PASSOS_LUZ - 1 = noite) de um tom ja em degraus.
static func degrau(k: float) -> int:
	return clampi(int(roundf(k * (PASSOS_LUZ - 1))), 0, PASSOS_LUZ - 1)


## Versao do degrau 'd' de uma camada pre-pintada com o canto de cima/esquerda em (x, y).
static func desenhar_camada(ci: CanvasItem, nome: String, x: float, y: float, d: int) -> void:
	var poente := nome + SUFIXO
	if Sprites.has_art(poente):
		var tex := Sprites.art(poente)
		var h := tex.get_height() / float(PASSOS_LUZ)
		ci.draw_texture_rect_region(tex, Rect2(x, y, tex.get_width(), h), Rect2(0, d * h, tex.get_width(), h))
	elif Sprites.has_art(nome):
		Sprites.draw_art(ci, nome, x, y)


## Tira '<nome>_poente' valida: PASSOS_LUZ degraus empilhados da tira atual (mesma largura). Se a
## tira original mudar de tamanho (outro lote refez a arte) a versao do poente e ignorada.
static func tem_poente(nome: String) -> bool:
	var poente := nome + SUFIXO
	if not Sprites.has_art(poente) or not Sprites.has_art(nome):
		return false
	var original := Sprites.art(nome)
	var pintada := Sprites.art(poente)
	return original.get_width() == pintada.get_width() \
		and original.get_height() * PASSOS_LUZ == pintada.get_height()


## Quadro q (de n) de uma tira com o pivo em 'pos' (como Sprites.draw_bicho), na linha do degrau
## d da tira '<nome>_poente'; sem ela, a tira original nas proprias cores.
static func desenhar_tira(ci: CanvasItem, nome: String, q: int, n: int, pivo: Vector2, esquerda: bool,
		pos: Vector2, d: int) -> void:
	if not tem_poente(nome):
		Sprites.draw_bicho(ci, nome, q, n, pivo, esquerda, Color.WHITE, pos)
		return
	var tex := Sprites.art(nome + SUFIXO)
	var fw := tex.get_width() / float(n)
	var fh := tex.get_height() / float(PASSOS_LUZ)
	ci.draw_set_transform(pos, 0.0, Vector2(-1, 1) if esquerda else Vector2.ONE)
	ci.draw_texture_rect_region(tex, Rect2(-pivo, Vector2(fw, fh)), Rect2(posmod(q, n) * fw, d * fh, fw, fh))
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
