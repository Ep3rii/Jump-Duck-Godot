extends RefCounted
## Torre por dentro (cenario 1): parede de tijolos, friso dourado (sala do trono), janelas com o
## ceu da hora atras do vidro, estandartes e colunas na frente. As tochas sairam do fundo: agora
## sao decoracao do cenario (decoracao.gd, tipo "Tocha") e acendem o escuro sozinhas.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")
const HorasCeu := preload("res://scripts/cenario/parallax/horas_ceu.gd")
const JanelaVista := preload("res://scripts/cenario/parallax/janela_vista.gd")
const EnfeitesTorre := preload("res://scripts/cenario/parallax/enfeites_torre.gd")

## Pedido 2026-12-13: dentro da torre NAO ha parallax: a parede de tijolos e as colunas ficam
## presas ao mundo (fator 1), como um tileset de fundo; so a vista das janelas e do lado de fora.
const FUNDO_FATOR := 1.0
const COLUNA_FATOR := 1.0
const COLUNA_PASSO := 224.0
const BLOCO := 64.0
const PAREDE_COMUM := "fundo/parede"
## Estandarte da parede (fundo/bandeira.png): quadros de 20x44 lado a lado (1 = parado).
const BANDEIRA_ARTE := "fundo/bandeira"
const BANDEIRA_LARGURA := 20.0
const BANDEIRA_FPS := 8.0
## Estrelas da janela a noite: piscam alternando estas duas cores da paleta (sem alfa).
const ESTRELA_CORES: Array[Color] = [Color("#ffffff"), Color("#8b9bb4")]
const ESTRELA_PISCA_MS := 700.0
## Luz de cada janela para luz.gd: raio e forca.
const LUZ_JANELA_RAIO := 44.0
const LUZ_JANELA_FORCA := 0.75


## pontos = EnfeitesTorre.pontos_na_tela: [[centro das janelas], [canto dos estandartes]].
## parede = arte da parede do andar (arte_da_parede).
static func desenhar(v: Vista, hora: int, andar: int, parede: String, dourado: bool, pontos: Array) -> void:
	_desenhar_parede(v, parede)
	if dourado:
		_desenhar_friso_dourado(v)
	var ceu: Array = HorasCeu.HORAS[hora]["ceu"]
	for j: Vector2 in pontos[0]:
		_desenhar_janela(v, j, ceu, hora, andar)
	_desenhar_bandeiras(v, pontos[1])
	_desenhar_colunas(v)


## Parede do andar entre as pecas do tema ("parede_<nome>", tools/arte/
## revisao_44_torre_andares.py); sem ela, a parede comum da torre.
static func arte_da_parede(pecas: Array) -> String:
	for peca: String in pecas:
		if peca.begins_with("parede_") and Sprites.has_art("fundo/" + peca):
			return "fundo/" + peca
	return PAREDE_COMUM


## Luzes das janelas para luz.gd: [posicao, raio, cor, forca, true]. O ultimo campo marca "luz do
## fundo" (a tocha do cenario usa o mesmo campo): as pedras que caem nao se deixam clarear por ela.
static func luzes_das_janelas(janelas: Array, hora: int) -> Array:
	var luzes := []
	for j: Vector2 in janelas:
		luzes.append([j + Vector2(6.0, 14.0), LUZ_JANELA_RAIO, HorasCeu.LUZ_JANELA[hora],
			LUZ_JANELA_FORCA, true])
	return luzes


## Parede de tijolos (bloco de 64 px que emenda nos quatro lados).
static func _desenhar_parede(v: Vista, arte: String) -> void:
	var ox := fposmod(v.x * FUNDO_FATOR, BLOCO)
	var oy := fposmod(v.y * FUNDO_FATOR, BLOCO)
	var y := v.y - oy
	while y < v.y + v.altura:
		var x := v.x - ox
		while x < v.x + v.largura:
			Sprites.draw_art(v.canvas, arte, floorf(x), floorf(y))
			x += BLOCO
		y += BLOCO


## O ceu da hora da fase atras do vidro, as estrelas (a noite), o lado de fora e a janela de
## pedra por cima.
static func _desenhar_janela(v: Vista, j: Vector2, ceu: Array, hora: int, andar: int) -> void:
	v.canvas.draw_rect(Rect2(j.x - 12.0, j.y - 22.0, 24.0, 22.0), Vista.cor_hex(ceu[1]))
	v.canvas.draw_rect(Rect2(j.x - 12.0, j.y, 24.0, 24.0), Vista.cor_hex(ceu[3]))
	if hora == HorasCeu.HORA_NOITE:
		_desenhar_estrelas_da_janela(v, j)
	JanelaVista.desenhar(v, j, andar)
	Sprites.draw_art(v.canvas, "fundo/janela", j.x - 18.0, j.y - 30.0)


static func _desenhar_estrelas_da_janela(v: Vista, j: Vector2) -> void:
	for i in 4:
		var pisca := posmod(int(v.tempo_ms / ESTRELA_PISCA_MS) + i, 2)
		v.canvas.draw_rect(Rect2(j.x - 9.0 + i * 5.0, j.y - 16.0 + (i * 7) % 26, 1, 1),
			ESTRELA_CORES[pisca])


static func _desenhar_bandeiras(v: Vista, cantos: Array) -> void:
	var quadros := maxi(1, int(Sprites.art_size(BANDEIRA_ARTE).x / BANDEIRA_LARGURA))
	for b: Vector2 in cantos:
		var quadro := 0
		if quadros > 1:
			quadro = int(fposmod(v.tempo_ms * BANDEIRA_FPS / 1000.0 + b.x * 0.13, float(quadros)))
		Sprites.draw_art(v.canvas, BANDEIRA_ARTE, b.x - 10.0, b.y, quadro, quadros)


## Colunas na frente da parede (presas ao mundo, de COLUNA_PASSO em COLUNA_PASSO px).
static func _desenhar_colunas(v: Vista) -> void:
	var cx := v.x - fposmod(v.x * COLUNA_FATOR, COLUNA_PASSO) - COLUNA_PASSO + 100.0
	var coy := fposmod(v.y * COLUNA_FATOR, BLOCO)
	while cx < v.x + v.largura:
		var cy := v.y - coy
		while cy < v.y + v.altura:
			Sprites.draw_art(v.canvas, "fundo/coluna", floorf(cx), floorf(cy))
			cy += BLOCO
		cx += COLUNA_PASSO


## Friso dourado na parede (corredor -> trono): uma faixa por linha da grade das janelas, presa
## ao mundo como as janelas (so cores da paleta: contorno, luz, ouro e sombra).
static func _desenhar_friso_dourado(v: Vista) -> void:
	var celula_y := EnfeitesTorre.CELULA.y
	var r0 := floori(v.y / celula_y) - 1
	for r in range(r0, r0 + int(v.altura / celula_y) + 3):
		var y := r * celula_y + 10.0
		if y + 5.0 < v.y or y > v.y + v.altura:
			continue
		_desenhar_faixa_dourada(v, y)


static func _desenhar_faixa_dourada(v: Vista, y: float) -> void:
	var contorno := Vista.cor_hex(0x3e2731)
	var luz := Vista.cor_hex(0xfee761)
	v.canvas.draw_rect(Rect2(v.x, y, v.largura, 1.0), contorno)
	v.canvas.draw_rect(Rect2(v.x, y + 1.0, v.largura, 1.0), luz)
	v.canvas.draw_rect(Rect2(v.x, y + 2.0, v.largura, 2.0), Vista.cor_hex(0xfeae34))
	v.canvas.draw_rect(Rect2(v.x, y + 4.0, v.largura, 1.0), Vista.cor_hex(0xf77622))
	v.canvas.draw_rect(Rect2(v.x, y + 5.0, v.largura, 1.0), contorno)
	# rebites de ouro claro a cada 16 px (presos ao mundo)
	var x := floorf(v.x / 16.0) * 16.0
	while x < v.x + v.largura:
		v.canvas.draw_rect(Rect2(x + 7.0, y + 2.0, 2.0, 2.0), luz)
		x += 16.0
