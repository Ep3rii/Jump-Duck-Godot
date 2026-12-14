extends RefCounted
## Parede da torre, enorme, do lado direito (peca "torre_enorme"): chega mais perto conforme o
## pato chega na placa. Desenhada pelo filho do tema seguinte (fim do brejo -> torre), a parede
## entra pela direita junto com o quadriculado e, na placa (progresso 1), cobre a tela inteira: o
## fim da fase fica com a mesma parede de tijolos do comeco da fase seguinte, por dentro da
## torre. Com comeco_seguinte (a proxima fase comeca ao ar livre, ex.: fase3 -> fase4), na placa
## ela para onde o TemaAnterior da proxima fase a desenha no primeiro quadro: o fim e o comeco
## iguais.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")

## Fator da camada e onde fica a beira esquerda (fracao da tela) com o meio da tela na placa.
const TORRE_ENORME_FATOR := 1.0  # sem parallax (2026-12-13): a beira fica presa ao mundo
const TORRE_ENORME_BEIRA := 0.5
## A coluna da beira sobra 14 px a esquerda da parede.
const COLUNA_SOBRA := 14.0
const BLOCO := 64.0


## X no mundo da beira, com a placa (ou a fachada) a 'falta' px do meio da tela.
static func beira_pela_falta(v: Vista, falta: float) -> float:
	return Vista.grade(v.x + beira_na_tela(v.largura, falta))


## X no mundo da beira no filho do tema seguinte, com 'progresso' (0..1) da transicao. 'fim' =
## x na tela da fachada no comeco da proxima fase (< 0: a parede cobre a tela toda na placa).
static func beira_entrando(v: Vista, progresso: float, fim: float) -> float:
	if fim < 0.0:
		return Vista.grade(v.x + (v.largura + 30.0) * (1.0 - progresso) - 30.0)
	# para onde o TemaAnterior da proxima fase a desenha no primeiro quadro dela (falta =
	# fachada na tela - meio da tela); entra pela direita (a coluna sobra 14 px a esquerda)
	var de := v.largura + COLUNA_SOBRA
	var ate := beira_na_tela(v.largura, fim - v.largura * 0.5)
	return Vista.grade(v.x + de + (ate - de) * progresso)


## X na tela (px) da beira esquerda da parede, com a placa (ou a fachada) a 'falta' px do meio.
static func beira_na_tela(largura: float, falta: float) -> float:
	return largura * TORRE_ENORME_BEIRA + maxf(-largura * 0.3, falta * TORRE_ENORME_FATOR)


static func desenhar(v: Vista, beira: float, cor: Color) -> void:
	if beira >= v.x + v.largura:
		return
	var y := v.y - fposmod(v.y, BLOCO)  # tijolos presos ao mundo
	while y < v.y + v.altura:
		var x := beira
		while x < v.x + v.largura:
			Sprites.draw_art(v.canvas, "fundo/parede", x, y, 0, 1, cor)
			x += BLOCO
		Sprites.draw_art(v.canvas, "fundo/coluna", beira - COLUNA_SOBRA, y, 0, 1, cor)
		y += BLOCO
	_desenhar_janela_acesa(v, beira, cor)


## Janela acesa (a noite) no alto da parede.
static func _desenhar_janela_acesa(v: Vista, beira: float, cor: Color) -> void:
	var jx := beira + BLOCO
	if jx + 18.0 >= v.x + v.largura:
		return
	var jy := Vista.grade(v.y + v.altura * 0.32)
	v.canvas.draw_rect(Rect2(jx - 12.0, jy - 22.0, 24.0, 46.0), Vista.cor_hex(0xfeae34) * cor)
	v.canvas.draw_rect(Rect2(jx - 12.0, jy + 6.0, 24.0, 18.0), Vista.cor_hex(0xf77622) * cor)
	Sprites.draw_art(v.canvas, "fundo/janela", jx - 18.0, jy - 30.0, 0, 1, cor)
