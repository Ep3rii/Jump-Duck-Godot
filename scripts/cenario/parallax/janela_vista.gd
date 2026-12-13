extends RefCounted
## O que se ve pela janela da torre conforme o andar: colinas cada vez mais baixas, depois nuvens.
## Vista pintada (fundo/janela_vista.png, tools/arte/revisao_11_fundos.py): 5 quadros de 24x46, um
## por andar, com o ceu transparente. As linhas [y0, y1) de JANELA_FAIXA emendam na horizontal
## (so nuvem, com linha vazia em cima e embaixo) e rolam 1 px a cada JANELA_ROLA_MS. Sem a peca,
## o lado de fora volta a ser desenhado com retangulos (_desenhar_reserva).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")

const JANELA_VISTA := "fundo/janela_vista"
const JANELA_VISTA_TAM := Vector2(24.0, 46.0)
const JANELA_FAIXA := [[5.0, 10.0], [9.0, 14.0], [13.0, 19.0], [9.0, 12.0], [11.0, 13.0]]
const JANELA_ROLA_MS := 400.0
## Reserva sem a arte, por andar: onde comeca o verde la embaixo (px a partir do topo do vidro,
## que tem 46 px; 99 = sem chao) e onde fica a faixa de nuvens (-1 = nenhuma).
const JANELA_CHAO: Array[float] = [28.0, 36.0, 43.0, 99.0, 99.0]
const JANELA_NUVEM: Array[float] = [-1.0, -1.0, 16.0, 30.0, 36.0]
const ANDAR_MAIS_ALTO := 4
## A partir deste andar a janela fica acima das nuvens (mar de nuvens embaixo).
const ANDAR_ACIMA_DAS_NUVENS := 3


## Lado de fora da janela de centro j. Com a arte, o quadro do andar e desenhado 1:1 em tres
## fatias: acima da faixa que rola, a faixa (deslocada 1 px a cada JANELA_ROLA_MS, dando a
## volta em 24 px) e abaixo.
static func desenhar(v: Vista, j: Vector2, andar: int) -> void:
	var a := clampi(andar, 0, ANDAR_MAIS_ALTO)
	if not Sprites.has_art(JANELA_VISTA):
		_desenhar_reserva(v, j, a)
		return
	var tex := Sprites.art(JANELA_VISTA)
	var w := JANELA_VISTA_TAM.x
	var h := JANELA_VISTA_TAM.y
	var x0 := j.x - 12.0
	var y0 := j.y - 22.0
	var sx := a * w
	var f0: float = JANELA_FAIXA[a][0]
	var f1: float = JANELA_FAIXA[a][1]
	v.canvas.draw_texture_rect_region(tex, Rect2(x0, y0, w, f0), Rect2(sx, 0.0, w, f0))
	v.canvas.draw_texture_rect_region(tex, Rect2(x0, y0 + f1, w, h - f1), Rect2(sx, f1, w, h - f1))
	var s := float(posmod(int(v.tempo_ms / JANELA_ROLA_MS), int(w)))
	var fh := f1 - f0
	v.canvas.draw_texture_rect_region(tex, Rect2(x0, y0 + f0, w - s, fh), Rect2(sx + s, f0, w - s, fh))
	if s > 0.0:
		v.canvas.draw_texture_rect_region(tex, Rect2(x0 + w - s, y0 + f0, s, fh), Rect2(sx, f0, s, fh))


## Lado de fora desenhado com retangulos (reserva, quando a arte da vista nao existe).
static func _desenhar_reserva(v: Vista, j: Vector2, a: int) -> void:
	var topo := j.y - 22.0
	var chao: float = JANELA_CHAO[a]
	if chao < 46.0:
		v.canvas.draw_rect(Rect2(j.x - 12.0, topo + chao, 24.0, 46.0 - chao), Vista.cor_hex(0x3e8948))
		v.canvas.draw_rect(Rect2(j.x - 12.0, topo + chao, 24.0, 1.0), Vista.cor_hex(0x63c74d))
	if chao < 46.0 and a == 0:  # colina e arvorezinha bem perto
		v.canvas.draw_rect(Rect2(j.x - 12.0, topo + chao - 3.0, 9.0, 3.0), Vista.cor_hex(0x3e8948))
		v.canvas.draw_rect(Rect2(j.x + 5.0, topo + chao - 5.0, 3.0, 5.0), Vista.cor_hex(0x265c42))
	var nuvem: float = JANELA_NUVEM[a]
	if nuvem < 0.0:
		return
	if a >= ANDAR_ACIMA_DAS_NUVENS:
		_desenhar_mar_de_nuvens(v, j, topo, nuvem)
		return
	# uma nuvem passando na altura da janela
	var branco := Vista.cor_hex(0xffffff)
	v.canvas.draw_rect(Rect2(j.x - 7.0, topo + nuvem, 10.0, 3.0), branco)
	v.canvas.draw_rect(Rect2(j.x - 5.0, topo + nuvem - 2.0, 5.0, 2.0), branco)
	v.canvas.draw_rect(Rect2(j.x - 7.0, topo + nuvem + 3.0, 10.0, 1.0), Vista.cor_hex(0xc0cbdc))


## Acima das nuvens: um mar de nuvens embaixo, a 'nuvem' px do topo do vidro.
static func _desenhar_mar_de_nuvens(v: Vista, j: Vector2, topo: float, nuvem: float) -> void:
	v.canvas.draw_rect(Rect2(j.x - 12.0, topo + nuvem + 2.0, 24.0, 46.0 - nuvem - 2.0),
		Vista.cor_hex(0xc0cbdc))
	for i in 4:
		v.canvas.draw_rect(Rect2(j.x - 12.0 + i * 6.0, topo + nuvem + float(i % 2), 5.0, 3.0),
			Vista.cor_hex(0xffffff))
