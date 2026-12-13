extends Control
## Menus e HUD, desenhados em codigo (equivale ao Draw_64 do obj_game_manager). A tela tem
## 384x216 pixels do jogo (TelaJanela.TELA): o HUD usa os cantos dela e os menus continuam numa grade
## de 320x180, centrada (TelaJanela.UI_OFS), sempre em pixels inteiros. A fonte e a de pixel_font.gd (assets/sprites/arte/fonte.png).
## O layout dos botoes vem de Game.layout_menus.atual(); aqui so se desenha.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

## Cores da UI, todas da paleta Endesga 32 (a mesma da arte; ver tools/arte/pixelkit.py).
const COL_DARK := Color("193c3e")  # fundo dos paineis e do HUD, sombra do texto
const COL_MID := Color("3e8948")  # botao, moldura dos paineis (o verde do cenario)
const COL_LIGHT := Color("63c74d")  # brilho do botao (a grama)
const COL_HI := Color("63c74d")  # borda de fora dos paineis
const COL_YELLOW := Color("fee761")
const COL_YELLOW_DARK := Color("733e39")
const COL_DIM := Color("8b9bb4")
const COL_HINT := Color("c0cbdc")
const COL_BUBBLE := Color("2ce8f5")  # bolha de folego (miolo)
const COL_BUBBLE_EDGE := Color("0099db")  # contorno da bolha cheia
const COL_BUBBLE_OFF := Color("5a6988")  # anel da bolha vazia

const PixelFont := preload("res://scripts/interface/pixel_font.gd")
const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")
## Caixa de texto das falas e legendas (moldura, fonte pequena, letra a letra).
const CaixaTexto := preload("res://scripts/interface/caixa_texto.gd")
## Canto de cima da caixa das legendas (abaixo do HUD; a aba do nome sobe 10 px) e largura minima
## da caixa das falas de personagem (as falas curtas nao ficam numa caixinha apertada).
const LEGENDA_Y := 28.0
## px a mais embaixo da caixa da fala que espera a tecla (lugar da setinha de avancar).
const SETA_FAIXA := 4.0
const LEGENDA_LARG_MIN := 160.0
## Escurecimento atras dos menus: quadriculado (dither ordenado, PixelFx.material_dither) no tom
## mais escuro da paleta, em degraus: 1/2 dos pixels na pausa, 1/4 nos menus fora da fase.
const COL_ESCURO := Color("181425")
const ESCURO_PAUSA := 0.5
const ESCURO_LEVE := 0.25
const Chave := preload("res://scripts/objetos/chave.gd")

## Arte da UI (tools/arte/revisao_10_ui.py), sempre 1:1. Sem a peca gravada, cada parte cai no
## desenho em codigo de antes (reserva).
const LOGO := "ui/logo"  # 16 quadros de 128x32
const LOGO_TAM := Vector2(128, 32)
const LOGO_FPS := 14.0
const KIT := "ui/kit_ui"  # pecas de 9-slice
## peca -> [x, y, largura, altura, margem esquerda, cima, direita, baixo] dentro de kit_ui.png
## (a tabela que tools/arte/revisao_10_ui.py imprime). Botao: a margem de baixo inclui a sombra.
const KIT_PECAS := {
	"painel": [0, 0, 24, 24, 8, 8, 8, 8],
	"botao": [24, 0, 24, 24, 3, 3, 3, 5],
	"botao_sel": [48, 0, 24, 24, 3, 3, 3, 5],
	"botao_peq": [72, 0, 16, 16, 2, 2, 2, 3],
	"botao_peq_sel": [96, 0, 16, 16, 2, 2, 2, 3],
	"placa": [120, 0, 24, 24, 5, 4, 5, 5],
	"trilho": [144, 0, 12, 12, 2, 2, 2, 2],
	"trilho_sel": [168, 0, 12, 12, 2, 2, 2, 2],
	"campo": [192, 0, 12, 12, 2, 2, 2, 2],
	"campo_sel": [216, 0, 12, 12, 2, 2, 2, 2],
	"seg_vazio": [240, 0, 6, 8, 0, 0, 0, 0],
	"seg_cheio": [264, 0, 6, 8, 0, 0, 0, 0],
}
## Bolha de folego (ui/bolha_ar.png, quadros de 8x8): linha 0 balancando (laco), linha 1 o
## estouro; o ultimo quadro do estouro e o anel apagado (bolha gasta).
const BOLHA := "ui/bolha_ar"
const BOLHA_FPS := 14.0
const BOLHA_ESTOURO_FPS := 24.0
## Coracoes do HUD (coracao_hud.png, do lote dos itens): 3 linhas de 16 quadros de 16x16:
## 0 ganhar, 1 perder, 2 pulsar (ultima vida). coracao.png (2 quadros) fica como estado parado.
const CORACAO_HUD := "coracao_hud"
const CORACAO_FPS := 24.0
## Estrela do resultado acendendo (estrela_ganha.png, 16 quadros sem laco), uma por vez.
const ESTRELA_GANHA := "estrela_ganha"
const ESTRELA_FPS := 24.0
const ESTRELA_ATRASO := 350  # ms entre uma estrela e a proxima (e antes da primeira)

const LEFT := PixelFont.LEFT
const CENTER := PixelFont.CENTER
const RIGHT := PixelFont.RIGHT


var _escuro := 0.0
var _escurecer: Control
var _estado_antes := ""
var _estado_ms := 0  # quando o game_state atual comecou (estrelas do resultado)
var _vidas_antes := -1
var _coracao_anim := {}  # coracao -> [linha de coracao_hud, inicio em ms]
var _ar_antes := 5
var _ar_estouro := {}  # bolha -> inicio do estouro em ms


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	# atras do desenho da UI (show_behind_parent): escurece o jogo, nao os menus
	_escurecer = Control.new()
	_escurecer.name = "Escurecer"
	_escurecer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_escurecer.show_behind_parent = true
	_escurecer.material = PixelFx.material_dither()
	_escurecer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_escurecer.draw.connect(func() -> void:
		if _escuro > 0.0:
			_escurecer.draw_rect(Rect2(Vector2.ZERO, Vector2(TelaJanela.TELA)), Color(COL_ESCURO, _escuro)))
	add_child(_escurecer)


func _process(_delta: float) -> void:
	queue_redraw()


# ---------------------------------------------------------------- primitivas
## draw_rectangle(x1, y1, x2, y2, false) do GameMaker: inclui x2/y2.
func _fill(x1: float, y1: float, x2: float, y2: float, col: Color) -> void:
	draw_rect(Rect2(x1, y1, x2 - x1 + 1.0, y2 - y1 + 1.0), col, true)


func _outline(x1: float, y1: float, x2: float, y2: float, col: Color) -> void:
	_fill(x1, y1, x2, y1, col)
	_fill(x1, y2, x2, y2, col)
	_fill(x1, y1, x1, y2, col)
	_fill(x2, y1, x2, y2, col)


## A peca do kit de UI esta gravada?
func _kit() -> bool:
	return Sprites.has_art(KIT)


## Desenha a peca 'peca' de kit_ui.png em 9-slice ocupando (x, y, w, h): cantos 1:1, bordas e
## miolo esticados (as faixas esticadas sao de cor lisa), sempre em pixels inteiros.
func _nine(peca: String, x: float, y: float, w: float, h: float) -> void:
	var p: Array = KIT_PECAS[peca]
	var tex := Sprites.art(KIT)
	x = floorf(x)
	y = floorf(y)
	w = floorf(w)
	h = floorf(h)
	var sx: float = p[0]
	var sy: float = p[1]
	var sw: float = p[2]
	var sh: float = p[3]
	var ml: float = minf(p[4], floorf(w / 2.0))
	var mt: float = minf(p[5], floorf(h / 2.0))
	var mr: float = minf(p[6], w - ml)
	var mb: float = minf(p[7], h - mt)
	var src_x := [sx, sx + ml, sx + sw - mr, sx + sw]
	var src_y := [sy, sy + mt, sy + sh - mb, sy + sh]
	var dst_x := [x, x + ml, x + w - mr, x + w]
	var dst_y := [y, y + mt, y + h - mb, y + h]
	for j in 3:
		for i in 3:
			var dw: float = dst_x[i + 1] - dst_x[i]
			var dh: float = dst_y[j + 1] - dst_y[j]
			if dw <= 0.0 or dh <= 0.0:
				continue
			draw_texture_rect_region(tex, Rect2(dst_x[i], dst_y[j], dw, dh),
				Rect2(src_x[i], src_y[j], src_x[i + 1] - src_x[i], src_y[j + 1] - src_y[j]))


## Peca do kit sem 9-slice (segmentos da barra de volume), 1:1 com o canto em (x, y).
func _kit_peca(peca: String, x: float, y: float) -> void:
	var p: Array = KIT_PECAS[peca]
	draw_texture_rect_region(Sprites.art(KIT), Rect2(floorf(x), floorf(y), p[2], p[3]),
		Rect2(p[0], p[1], p[2], p[3]))


## ui_text_plain: texto sem sombra. (x, y) = ponto de ancoragem, centrado na vertical.
func _text_plain(x: float, y: float, s: String, col: Color, halign: int, scale_: float = 1.0) -> void:
	PixelFont.draw_plain(self, x, y, s, col, halign, scale_)


## ui_text: texto com sombra escura deslocada em 'scale_' pixels.
func _text(x: float, y: float, s: String, col: Color, halign: int, scale_: float = 1.0) -> void:
	_text_plain(x + scale_, y + scale_, s, COL_DARK, halign, scale_)
	_text_plain(x, y, s, col, halign, scale_)


## Retangulo de cantos arredondados (em degraus de pixel), incluindo x2/y2.
func _round(x1: float, y1: float, x2: float, y2: float, col: Color, r: int = 2) -> void:
	if y2 - y1 < r * 2.0 or x2 - x1 < r * 2.0:
		_fill(x1, y1, x2, y2, col)
		return
	_fill(x1, y1 + r, x2, y2 - r, col)
	for i in r:
		var inset := float(r - i)
		_fill(x1 + inset, y1 + i, x2 - inset, y1 + i, col)
		_fill(x1 + inset, y2 - i, x2 - inset, y2 - i, col)


## Botao "almofadinha": arredondado, com sombra embaixo; o selecionado fica amarelo e ganha
## uma florzinha pulando ao lado.
func _button(r: Dictionary, selected: bool, now: int) -> void:
	var x1: float = r["x1"]
	var y1: float = r["y1"]
	var x2: float = r["x2"]
	var y2: float = r["y2"]
	var small := y2 - y1 < 13.0
	var rad := 1 if small else 2
	var drop := 1.0 if small else 2.0
	if _kit():
		# almofada do kit: contorno 181425, brilho em cima, sombra de 'drop' px embaixo
		var peca := "botao_peq" if small else "botao"
		if selected:
			peca += "_sel"
		_nine(peca, x1, y1, x2 - x1 + 1.0, y2 - y1 + 1.0 + drop)
	else:
		_round(x1, y1 + drop, x2, y2 + drop, COL_DARK, rad)  # sombra
		_round(x1, y1, x2, y2, COL_YELLOW_DARK if selected else COL_DARK, rad)  # borda
		_round(x1 + 1, y1 + 1, x2 - 1, y2 - 1, COL_YELLOW if selected else COL_MID, rad)
		_fill(x1 + 1 + rad, y1 + 1, x2 - 1 - rad, y1 + 1, Color.WHITE if selected else COL_LIGHT)
	if selected:
		# flor-cursor sempre 1:1 (16x16) e em pixels inteiros, a esquerda do botao
		var hop := floorf(absf(sin(now / 180.0)) * 3.0)
		Sprites.draw_frame(self, "flor", Rect2(floorf(x1 - 18.0),
			floorf((y1 + y2) / 2.0 - 7.0 - hop), 16.0, 16.0), (now / 50) % 16)


## Altura (centro vertical) do texto de escala 1 dentro do botao 'r': centrado, mas com as
## letras comecando no minimo 5 linhas abaixo da borda de cima (borda, brilho, 2 linhas do
## acento e 1 de folga), para o acento de "PRÓXIMA" ou "MÚSICA" nao invadir a borda. So vale
## para botoes de 14 px ou mais (cabem acento + letra + cedilha); os menores ficam centrados.
func _button_text_y(r: Dictionary) -> float:
	var ty: float = (r["y1"] + r["y2"]) / 2.0
	if r["y2"] - r["y1"] < 14:
		return ty
	return maxf(ty, r["y1"] + 8.5)  # topo das letras = floor(y - 3.5)


## Botao com o texto centralizado (fonte grande 1:1 nos botoes marcados com "big").
func _plain_button(r: Dictionary, on: bool, now: int) -> void:
	_button(r, on, now)
	var ty: float = (r["y1"] + r["y2"]) / 2.0
	if not r.get("big", false):
		ty = _button_text_y(r)
	var tx: float = (r["x1"] + r["x2"] + 1.0) / 2.0
	if r.get("big", false) and PixelFont.has_big():
		PixelFont.draw_big(self, tx, ty, r["label"],
			PixelFont.BIG_MARROM if on else PixelFont.BIG_BRANCO, CENTER)
		return
	var sc := 2.0 if r.get("big", false) else 1.0
	if on:
		_text_plain(tx, ty, r["label"], COL_YELLOW_DARK, CENTER, sc)
	else:
		_text(tx, ty, r["label"], Color.WHITE, CENTER, sc)


## Painel opaco (nada do cenario aparece atras do texto), so com cores da Endesga 32.
func _panel(x1: float, y1: float, x2: float, y2: float) -> void:
	if _kit():
		_nine("painel", x1, y1, x2 - x1 + 1.0, y2 - y1 + 1.0)
		return
	_round(x1, y1, x2, y2, COL_HI, 3)
	_round(x1 + 1, y1 + 1, x2 - 1, y2 - 1, COL_MID, 3)
	_round(x1 + 2, y1 + 2, x2 - 2, y2 - 2, COL_DARK, 2)


## Titulo da tela: plaquinha amarela arredondada.
func _title_banner(y: float, title: String) -> void:
	var half := PixelFont.width(title) / 2.0 + 12.0
	if _kit():
		# plaquinha do kit (19 px + 2 de sombra), de 160 - half a 160 + half
		var px1 := floorf(160 - half)
		_nine("placa", px1, y + 4, floorf(160 + half) - px1 + 1.0, 21.0)
		_text_plain(160, y + 13, title, COL_YELLOW_DARK, CENTER)
		return
	_round(160 - half, y + 6, 160 + half, y + 24, COL_DARK, 3)
	_round(160 - half, y + 4, 160 + half, y + 22, COL_YELLOW_DARK, 3)
	_round(160 - half + 1, y + 5, 160 + half - 1, y + 21, COL_YELLOW, 3)
	_fill(160 - half + 4, y + 5, 160 + half - 4, y + 5, Color.WHITE)
	_text_plain(160, y + 13, title, COL_YELLOW_DARK, CENTER)


## Titulo do jogo: o logo 1:1 (ui/logo.png, letras balancando e brilho passando, 16 quadros)
## centrado em (cx, y). Sem o logo gravado, letras da fonte em onda (reserva).
func _game_title(cx: float, y: float, now: int) -> void:
	if Sprites.has_art(LOGO):
		var q := int(now / 1000.0 * LOGO_FPS) % 16
		draw_texture_rect_region(Sprites.art(LOGO),
			Rect2(floorf(cx - LOGO_TAM.x / 2.0), floorf(y - 14.0), LOGO_TAM.x, LOGO_TAM.y),
			Rect2(q * LOGO_TAM.x, 0.0, LOGO_TAM.x, LOGO_TAM.y))
		return
	var title := "JUMP DUCK"
	var sc := 3.0
	var x := cx - PixelFont.width(title, sc) / 2.0
	for i in title.length():
		var ch := title[i]
		if ch != " ":
			var wave := floorf(sin(now / 260.0 + i * 0.7) * 2.0)
			var col := Color.WHITE if i < 4 else COL_YELLOW
			# contorno escuro em volta (le bem em cima das nuvens) e sombra embaixo
			for o in [Vector2(-1, -1), Vector2(0, -1), Vector2(1, -1), Vector2(-1, 0), Vector2(1, 0),
					Vector2(-1, 1), Vector2(0, 1), Vector2(1, 1), Vector2(0, 2), Vector2(1, 2), Vector2(-1, 2),
					Vector2(0, 3)]:
				_text_plain(x + o.x, y + wave + o.y, ch, COL_DARK, LEFT, sc)
			_text_plain(x, y + wave, ch, col, LEFT, sc)
		x += (PixelFont.width(ch, sc) + PixelFont.SPACING * sc)


## Estrela pequena (9x9, estrela_mini) do menu de fases com o canto em (x, y), em pixels inteiros.
func _mini_star(x: float, y: float, cheia: bool) -> void:
	Sprites.draw_frame(self, "estrela_mini", Rect2(floorf(x), floorf(y), 9.0, 9.0), 0 if cheia else 1)


## Bolha de folego do HUD (ui/bolha_ar.png, 8x8) com o canto em (x, y): cheia balanca em laco;
## ao gastar, toca o estouro (16 quadros) a partir de _ar_estouro[i] e fica no anel apagado.
func _air_bubble_arte(x: float, y: float, i: int, cheia: bool, now: int) -> void:
	var linha := 0
	var q := 0
	if cheia:
		q = (int(now / 1000.0 * BOLHA_FPS) + i * 3) % 16
	else:
		linha = 1
		q = 15
		if _ar_estouro.has(i):
			q = mini(15, int((now - int(_ar_estouro[i])) / 1000.0 * BOLHA_ESTOURO_FPS))
	draw_texture_rect_region(Sprites.art(BOLHA), Rect2(floorf(x), floorf(y), 8.0, 8.0),
		Rect2(q * 8.0, linha * 8.0, 8.0, 8.0))


## Bolha de folego desenhada em codigo (reserva, 7x7) com o canto em (x, y).
func _air_bubble(x: float, y: float, cheia: bool) -> void:
	var edge := COL_BUBBLE_EDGE if cheia else COL_BUBBLE_OFF
	if cheia:
		_fill(x + 1, y + 2, x + 5, y + 4, COL_BUBBLE)
		_fill(x + 2, y + 1, x + 4, y + 5, COL_BUBBLE)
		_fill(x + 2, y + 2, x + 2, y + 2, Color.WHITE)  # brilho
	_fill(x + 2, y, x + 4, y, edge)  # topo
	_fill(x + 2, y + 6, x + 4, y + 6, edge)  # base
	_fill(x, y + 2, x, y + 4, edge)  # esquerda
	_fill(x + 6, y + 2, x + 6, y + 4, edge)  # direita
	for c in [Vector2(1, 1), Vector2(5, 1), Vector2(1, 5), Vector2(5, 5)]:  # cantos
		_fill(x + c.x, y + c.y, x + c.x, y + c.y, edge)


## Barra de volume: 10 segmentos, cheios amarelos e vazios escuros. Na linha selecionada
## (amarela) a barra ganha uma moldura marrom atras, para manter a mesma leitura das outras.
func _volume_bar(x: float, ty: float, level: int, on: bool) -> void:
	if _kit():
		# trilho rebaixado atras (marrom na linha selecionada) e 10 segmentos 6x8 do kit
		_nine("trilho_sel" if on else "trilho", x - 1, ty - 5, 80.0, 10.0)
		for b in 10:
			_kit_peca("seg_cheio" if b < level else "seg_vazio", x + b * 8, ty - 4)
		return
	if on:
		_fill(x - 1, ty - 5, x + 78, ty + 4, COL_YELLOW_DARK)
	for b in 10:
		var bar_col := COL_YELLOW if b < level else COL_DARK
		_fill(x + b * 8, ty - 4, x + b * 8 + 5, ty + 3, bar_col)


# --------------------------------------------------------------------- Draw_64
func _draw() -> void:
	var tela := Vector2(TelaJanela.TELA)
	var state: String = Game.estado.game_state
	var now := Time.get_ticks_msec()
	if state != _estado_antes:
		_estado_antes = state
		_estado_ms = now

	# ---------- HUD (nos cantos da tela inteira) ----------
	if Game.estado.in_level and (state == "playing" or state == "pause"
			or (state in ["settings", "controls", "credits"] and Game.estado.pause_origin == "pause")):
		_draw_hud(int(tela.x), int(tela.y))
	if Game.estado.in_level and state == "playing":
		_draw_legenda(tela)

	# ---------- Menus ----------
	var dim := ESCURO_PAUSA
	if state == "playing" or state == "cutscene" or state == "main":
		dim = 0.0
	elif state in ["settings", "controls", "levels", "credits"] and not Game.estado.in_level:
		dim = ESCURO_LEVE
	if dim != _escuro:
		_escuro = dim
		_escurecer.queue_redraw()
	if state == "playing" or state == "cutscene":
		return

	# os menus usam a grade de 320x180, centrada na tela
	draw_set_transform(TelaJanela.UI_OFS)
	_draw_menus(state, now)
	draw_set_transform(Vector2.ZERO)


func _draw_menus(state: String, now: int) -> void:
	var w := 320
	var cx := w * 0.5

	var layout: Array = Game.layout_menus.atual()
	var sel: int = Game.estado.ui_selection
	var generic_from := 0  # a partir de qual botao o laco generico do fim desenha

	match state:
		"main":
			# o cenario (chao, pato andando, moinho) e da cena do menu (menu.gd)
			_game_title(cx, 28, now)

		"levels":
			_panel(30, 2, 290, 178)
			_title_banner(2, "FASES")
			for i in layout.size() - 1:
				var r: Dictionary = layout[i]
				var on := sel == i
				var ty: float = (r["y1"] + r["y2"]) / 2.0
				if r.has("room"):  # laboratorio (so em debug)
					_button(r, on, now)
					_text_plain(r["x1"] + 10, ty + 1, r["label"] + " (TESTE)",
						COL_YELLOW_DARK if on else COL_HINT, LEFT)
					continue
				var unlocked: bool = Game.progresso.fase_liberada(r["level"])
				_button(r, on, now)
				var fg := COL_YELLOW_DARK if on else (Color.WHITE if unlocked else COL_DIM)
				_text_plain(r["x1"] + 10, ty + 1, "%d. %s" % [i + 1, r["label"]], fg, LEFT)
				var rec: Dictionary = Game.progresso.best.get(Game.fases.lista[r["level"]]["id"], {})
				if not rec.is_empty():
					_text_plain(r["x2"] - 40, ty + 1, str(rec["score"]), fg, RIGHT)
					# estrelas pequenas (9x9, estrela_mini) de 11 em 11 px (2 px de folga): cabem
					# dentro da linha de 11 px, entre a borda de cima e a de baixo do botao.
					# Na linha selecionada (amarela) elas ganham uma plaquinha escura atras: o
					# miolo da estrela cheia e do mesmo amarelo e sumiria no fundo.
					if on:
						_round(r["x2"] - 38.0, ty - 4.0, r["x2"] - 4.0, ty + 4.0, COL_DARK, 1)
					for s in 3:
						_mini_star(r["x2"] - 36.0 + s * 11.0, ty - 4.0, s < int(rec["stars"]))
			generic_from = layout.size() - 1

		"confirmar_novo":
			_panel(60, 48, 260, 156)
			_title_banner(52, "NOVO JOGO")
			_text(cx, 84, "COMEÇAR DO ZERO?", Color.WHITE, CENTER)
			_text(cx, 98, "O PROGRESSO SERÁ APAGADO", COL_YELLOW, CENTER)

		"credits":
			_panel(30, 6, 290, 176)
			_title_banner(10, "CRÉDITOS")
			if Sprites.has_art(LOGO):
				_game_title(cx, 46, now)
			else:
				_text(cx, 48, "JUMP DUCK", COL_YELLOW, CENTER, 2.0)
			_text(cx, 66, "UM PATO EM BUSCA DO SEU AMOR", Color.WHITE, CENTER)
			_text(cx, 86, "FEITO POR", COL_YELLOW, CENTER)
			_text(cx, 98, "EUZÉBIO P. DA SILVA FILHO", Color.WHITE, CENTER)
			_text(cx, 116, "MÚSICA: GRASSLANDS", Color.WHITE, CENTER)
			_text(cx, 128, "MOTOR: GODOT", Color.WHITE, CENTER)
			if Game.estado.credits_after_ending:
				_text(cx, 143, "FIM! OBRIGADO POR JOGAR!", COL_HI, CENTER)

		"controls":
			_panel(30, 6, 290, 176)
			_title_banner(10, "CONTROLES")
			_draw_teclas(layout, sel, now)
			generic_from = MapaTeclas.TECLAS_ACOES.size()
			var dica := "ENTER TROCA   < > COLUNA   ESC VOLTA"
			if not Game.espera_tecla.tecla_esperando.is_empty():
				dica = "APERTE A NOVA TECLA   ESC CANCELA"
			_text_plain(cx, 165, dica, COL_HINT, CENTER)

		"settings":
			_panel(30, 6, 290, 176)
			_title_banner(10, "OPÇÕES")
			_draw_settings_rows(layout, sel, now)
			generic_from = Configuracoes.SETTINGS_ADJUST_ROWS
			if sel == 1 and Game.config.screen_mode == "fullscreen":
				_text_plain(cx, 165, "O TAMANHO SÓ MUDA NO MODO JANELA", Color.WHITE, CENTER)
			else:
				_text_plain(cx, 165, "ESQUERDA E DIREITA MUDAM   ESC VOLTA", COL_HINT, CENTER)

		"pause":
			# 10 px mais largo de cada lado que os botoes + flor-cursor: a flor fica dentro do painel
			_panel(60, 22, 260, 156)
			_title_banner(28, "PAUSA")

		"complete":
			_panel(50, 8, 270, 176 if layout.size() > 2 else 170)
			_title_banner(12, "VOCÊ CONSEGUIU!")
			_draw_result(now)

		"gameover":
			# painel como nas outras telas: o cenario nao aparece atras do texto
			_panel(50, 14, 270, 164)
			if PixelFont.has_big():
				# fonte grande 1:1; cada letra sobe e desce 1 px inteiro, em onda
				PixelFont.draw_big(self, cx, 44, "QUACK!", PixelFont.BIG_AMARELO, CENTER,
					func(i: int) -> int: return roundi(sin(now / 160.0 - i * 0.9)))
			else:
				var wob := floorf(sin(now / 200.0) * 2.0)
				_text(cx, 46 + wob, "QUACK!", COL_YELLOW, CENTER, 4.0)
			if Sprites.has_art("pato_tonto"):
				# o pato cambaleando, tonto (16 quadros em laco), entre o titulo e o texto
				Sprites.draw_frame(self, "pato_tonto", Rect2(cx - 8.0, 58.0, 16.0, 16.0),
					int(now / 1000.0 * 16.0) % 16)
			_text(cx, 82, "NÃO FOI DESSA VEZ...", Color.WHITE, CENTER, 1.0)
			_text(cx, 98, "FLORES: %d DE %d" % [Game.partida.current_collectibles, Game.partida.total_collectibles],
				COL_YELLOW, CENTER)

	for i in range(generic_from, layout.size()):
		_plain_button(layout[i], sel == i, now)


func _draw_hud(w: int, h: int) -> void:
	# HUD limpo (pedido do dono): sem caixas nem tempo na tela; so os coracoes (vida) no canto
	# esquerdo e as flores coletadas no direito. O contorno escuro da arte e a sombra do texto
	# bastam para ler contra o cenario.
	if Game.partida.debug_invincible:
		_text(4, h - 8, "TESTE: INVENCÍVEL", COL_YELLOW, LEFT)

	# Sem barra de vida nem nome do chefe no HUD: o dano acumulado aparece so no proprio chefe.

	_atualiza_coracoes()
	var now := Time.get_ticks_msec()
	var hud_ok := _coracao_hud_ok()
	for heart in Game.partida.max_lives:
		var cheio := heart < Game.partida.player_lives
		var dst := Rect2(4 + heart * 17, 3, 16, 16)
		if hud_ok:
			# ganhar/perder tocam uma vez quando a vida muda; a ultima vida pulsa em laco
			var linha := -1
			var q := 0
			if _coracao_anim.has(heart):
				var a: Array = _coracao_anim[heart]
				q = int((now - int(a[1])) / 1000.0 * CORACAO_FPS)
				if q < 16:
					linha = a[0]
				else:
					_coracao_anim.erase(heart)
			if linha < 0 and cheio and Game.partida.player_lives == 1:
				linha = 2
				q = int(now / 1000.0 * CORACAO_FPS) % 16
			if linha >= 0:
				draw_texture_rect_region(Sprites.art(CORACAO_HUD), dst,
					Rect2(q * 16.0, linha * 16.0, 16.0, 16.0))
				continue
		Sprites.draw_frame(self, "coracao", dst, 0 if cheio else 1)

	# flores: a flor do jogo (parada no 1o quadro) e "coletadas/total"
	var txt := "%d/%d" % [Game.partida.current_collectibles, Game.partida.total_collectibles]
	var tw := PixelFont.width(txt)
	var tx := float(w) - 5.0 - tw
	Sprites.draw_frame(self, "flor", Rect2(floorf(tx - 17.0), 3, 16, 16), 0)
	_text(tx, 11, txt, COL_YELLOW if Game.partida.current_collectibles >= Game.partida.total_collectibles else Color.WHITE, LEFT)

	var row_y := 21.0  # proxima linha livre embaixo dos coracoes
	if Game.progresso.chave_rei and Game.estado.current_level_name == ListaFases.FASE_FINAL and Sprites.has_art("chave_dourada"):
		# a chave dourada do Rei, guardada desde a Sala do Trono
		Sprites.draw_frame(self, "chave_dourada", Rect2(4, row_y - 1.0, 16, 16), (now / 60) % 16)
		row_y += 15.0
	if Game.partida.keys > 0:
		# chaves no bolso: uma chave desenhada por unidade (cabem 4)
		for i in mini(Game.partida.keys, 4):
			Chave.draw_key(self, Vector2(10 + i * 13, row_y + 5.5))
		row_y += 13.0

	if Game.partida.show_air:
		# folego: 5 bolhas que somem conforme o ar acaba (piscam no fim)
		var left := ceili(Game.partida.air_ratio * 5.0 - 0.001)
		var blink := Game.partida.air_ratio < 0.25 and (Time.get_ticks_msec() / 150) % 2 == 0
		if left < _ar_antes:
			for i in range(left, _ar_antes):
				_ar_estouro[i] = now  # gastou: a bolha estoura
		elif left > _ar_antes:
			for i in range(_ar_antes, left):
				_ar_estouro.erase(i)
		_ar_antes = left
		var arte := Sprites.has_art(BOLHA)
		for i in 5:
			if arte:
				# piscando no fim do ar: as cheias alternam com o anel apagado
				_air_bubble_arte(5.0 + i * 10.0, row_y + 1.0, i, i < left and not blink, now)
			else:
				_air_bubble(6.0 + i * 10.0, row_y + 2.0, i < left and not blink)
	else:
		_ar_antes = 5
		_ar_estouro.clear()


## coracao_hud.png gravado com as 3 linhas (ganhar, perder, pulsar)?
func _coracao_hud_ok() -> bool:
	return Sprites.has_art(CORACAO_HUD) and Sprites.art(CORACAO_HUD).get_height() >= 48


## Compara a vida com a do quadro anterior e dispara ganhar/perder nos coracoes que mudaram.
func _atualiza_coracoes() -> void:
	var v: int = Game.partida.player_lives
	var now := Time.get_ticks_msec()
	if _vidas_antes < 0:
		_vidas_antes = v
	if v < _vidas_antes:
		for i in range(v, _vidas_antes):
			_coracao_anim[i] = [1, now]
	elif v > _vidas_antes:
		for i in range(_vidas_antes, v):
			_coracao_anim[i] = [0, now]
	_vidas_antes = v


## Legenda/fala da vez (Game.legendas.legendar) numa caixa de texto no alto da tela (caixa_texto.gd):
## moldura de madeira ou de pedra conforme a fase, aba com o nome de quem fala, texto letra a
## letra e, quando a fala inteira ja apareceu e espera o jogador, a setinha para baixo piscando.
func _draw_legenda(tela: Vector2) -> void:
	var l: Dictionary = Game.legendas.atual()
	if l.is_empty():
		return
	var tema := CaixaTexto.tema_da_cena(get_tree())
	var linhas := CaixaTexto.quebra(String(l.get("corpo", l["texto"])), FilaLegendas.LEGENDA_LARGURA)
	var fala: bool = l["fala"]
	var nome: String = l.get("nome", "")
	var tam := CaixaTexto.tamanho_caixa(linhas, LEGENDA_LARG_MIN if fala else 0.0)
	if not nome.is_empty():
		tam.x = maxf(tam.x, CaixaTexto.largura(nome) + 9.0 + 16.0)
	# fala que espera a tecla: uma faixa a mais embaixo para a setinha caber dentro da moldura
	var espera: bool = l.get("espera", false)
	if espera:
		tam.y += SETA_FAIXA
	var x0 := floorf(tela.x * 0.5 - tam.x * 0.5)
	var y0 := LEGENDA_Y
	CaixaTexto.desenha_caixa(self, Rect2(x0, y0, tam.x, tam.y), tema)
	if not nome.is_empty():
		CaixaTexto.desenha_aba(self, x0 + 6.0, y0 - 10.0, nome, tema)
	var letras := int(l.get("letras", -1.0))
	var total := CaixaTexto.total_letras(linhas)
	# falas comecam na esquerda (como um dialogo); avisos curtos ficam centrados
	if fala:
		CaixaTexto.desenha_linhas(self, x0 + CaixaTexto.PAD_X, y0 + CaixaTexto.PAD_Y, linhas, letras,
			CaixaTexto.COR_TEXTO)
	else:
		CaixaTexto.desenha_linhas(self, x0 + floorf(tam.x * 0.5), y0 + CaixaTexto.PAD_Y, linhas,
			letras, CaixaTexto.COR_TEXTO, CENTER)
	if espera and letras >= total:
		# canto de baixo/direita do miolo (a margem de baixo da moldura e de 7 px com a sombra)
		CaixaTexto.desenha_icone(self, CaixaTexto.SETA_AVANCAR, x0 + tam.x - 16.0,
			y0 + tam.y - 7.0 - CaixaTexto.SETA_AVANCAR_TAM.y,
			Time.get_ticks_msec() / 1000.0)


## CONTROLES: uma linha por acao com as 2 teclas dela (Game.mapa_teclas.teclas); a coluna escolhida fica
## destacada e, esperando a tecla nova, pisca "...".
func _draw_teclas(layout: Array, sel: int, now: int) -> void:
	for i in MapaTeclas.TECLAS_ACOES.size():
		var r: Dictionary = layout[i]
		var on := sel == i
		var ty: float = (r["y1"] + r["y2"]) / 2.0
		_button(r, on, now)
		_text_plain(r["x1"] + 7, ty + 1, r["label"], COL_YELLOW_DARK if on else Color.WHITE, LEFT)
		var acao: String = r["tecla"]
		for c in 2:
			var bx1 := 149.0 + c * 65.0
			var bx2 := bx1 + 61.0
			var escolhida := on and Game.espera_tecla.tecla_coluna == c
			var esperando := escolhida and Game.espera_tecla.tecla_esperando == acao
			if _kit():
				_nine("campo_sel" if escolhida else "campo", bx1, r["y1"] + 2,
					bx2 - bx1 + 1.0, r["y2"] - r["y1"] - 3.0)
			else:
				_fill(bx1, r["y1"] + 2, bx2, r["y2"] - 2, COL_DARK)
				if escolhida:
					_outline(bx1, r["y1"] + 2, bx2, r["y2"] - 2, Color.WHITE)
			var nome: String = MapaTeclas.nome_tecla(Game.mapa_teclas.teclas[acao][c])
			if esperando:
				nome = "..." if (now / 250) % 2 == 0 else ""
			var cor := COL_YELLOW if escolhida else COL_HINT
			_text_plain((bx1 + bx2) / 2.0, ty + 1, nome, cor, CENTER)


## Linhas ajustaveis das configuracoes: TELA, JANELA (texto) e MUSICA, EFEITOS (barras).
func _draw_settings_rows(layout: Array, sel: int, now: int) -> void:
	var mode_text := "JANELA"
	if Game.config.screen_mode == "fullscreen":
		mode_text = "TELA CHEIA"
	if Game.config.screen_mode == "borderless":
		mode_text = "SEM BORDAS"
	var resolution_text := "1920X1080"
	if Game.config.resolution_index == 0:
		resolution_text = "1280X720"
	if Game.config.resolution_index == 1:
		resolution_text = "1600X900"
	var values := [mode_text, resolution_text]
	var volumes := [Game.config.music_volume, Game.config.sfx_volume]
	for i in Configuracoes.SETTINGS_ADJUST_ROWS:
		var r: Dictionary = layout[i]
		var on := sel == i
		var ty := _button_text_y(r)
		var fg := COL_YELLOW_DARK if on else Color.WHITE
		if i == 1 and Game.config.screen_mode == "fullscreen":
			fg = COL_YELLOW_DARK if on else COL_DIM
		_button(r, on, now)
		_text_plain(r["x1"] + 10, ty, r["label"], fg, LEFT)
		_text_plain(r["x1"] + 76, ty, "<", fg, LEFT)
		_text_plain(r["x2"] - 18, ty, ">", fg, LEFT)
		var mid: float = (r["x1"] + 84 + r["x2"] - 18) / 2.0
		if i < 2:
			_text_plain(mid, ty, values[i], fg, CENTER)
		else:
			# a barra (8 linhas) fica no meio da area livre do botao, nao do texto
			_volume_bar(mid - 39.0, floorf((r["y1"] + r["y2"]) / 2.0) + 1.0, volumes[i - 2], on)


## Tela de fase concluida: recorde, estrelas, tempo, flores e pontos.
func _draw_result(now: int) -> void:
	var cx := 160.0
	var result := {}
	if Game.partida.level_history.size() > 0:
		result = Game.partida.level_history[Game.partida.level_history.size() - 1]
	if result.is_empty():
		return
	# sem "NOVO RECORDE!" o resto sobe 6 px: nao sobra vao embaixo do titulo e os pontos
	# ficam com folga acima dos botoes (que comecam em y = 120)
	var oy := 0.0
	if Game.partida.last_result_is_record:
		var blink := (now / 300) % 2 == 0
		_text(cx, 45, "NOVO RECORDE!", COL_YELLOW if blink else Color.WHITE, CENTER)
	else:
		oy = -6.0
	var stars := Pontuacao.stars_for(result["score"])
	var ganha := Sprites.has_art(ESTRELA_GANHA)
	for s in 3:
		# 1:1 (16x16), de 24 em 24 px, centradas em cx, em pixels inteiros (sem pulo por seno):
		# as ganhas acendem uma por vez (estrela_ganha) e assentam no ultimo quadro
		var dst := Rect2(floorf(cx - 24.0 + s * 24.0 - 8.0), floorf(66.0 + oy - 8.0), 16.0, 16.0)
		if s < stars and ganha:
			var t := now - _estado_ms - ESTRELA_ATRASO * (s + 1)
			if t >= 0:
				Sprites.draw_frame(self, ESTRELA_GANHA, dst, mini(15, int(t / 1000.0 * ESTRELA_FPS)))
			else:
				Sprites.draw_frame(self, "estrela", dst, 1)
			continue
		Sprites.draw_frame(self, "estrela", dst, 0 if s < stars else 1)
	if Sprites.has_art("pato_comemora"):
		# o pato comemorando dos dois lados das estrelas (o da direita espelhado no proprio eixo)
		var q := int(now / 1000.0 * 16.0) % 16
		var py := floorf(66.0 + oy - 8.0)
		Sprites.draw_frame(self, "pato_comemora", Rect2(cx - 64.0, py, 16.0, 16.0), q)
		draw_set_transform(TelaJanela.UI_OFS + Vector2(cx + 64.0, 0.0), 0.0, Vector2(-1, 1))
		Sprites.draw_frame(self, "pato_comemora", Rect2(0.0, py, 16.0, 16.0), q)
		draw_set_transform(TelaJanela.UI_OFS)
	_text(cx, 86 + oy, "TEMPO: %.1f S   +%d" % [result["time_seconds"], result["time_points"]],
		Color.WHITE, CENTER)
	_text(cx, 97 + oy, "FLORES: %d DE %d   +%d" % [result["collectibles"],
		result["collectible_total"], result["collectible_points"]], Color.WHITE, CENTER)
	# Pontos da fase (0..100); com mais de uma fase jogada, mostra tambem o total do jogo.
	if Game.partida.level_history.size() > 1:
		_text(cx, 108 + oy, "PONTOS: %d DE 100   TOTAL: %d" % [result["score"], Game.partida.total_score],
			COL_YELLOW, CENTER)
	else:
		_text(cx, 108 + oy, "PONTOS: %d DE 100" % result["score"], COL_YELLOW, CENTER)
