extends RefCounted
## Caixa de texto do jogo: moldura em pixel art (madeira na fazenda/brejo, pedra na torre), fonte
## pequena (pixel_font.gd draw_peq), texto letra a letra e o "blip" das letras.
## Usada pelas falas e legendas (ui.gd, Game.legendas.legendar), pelos baloes das placas (dica.gd) e dos
## bichos (animal.gd). A cutscene pode usar desenha_legenda() (ver abaixo).
## Uso: const CaixaTexto := preload("res://scripts/interface/caixa_texto.gd")
##
## Arte: tools/arte/revisao_17_caixa.py -> assets/sprites/arte/ui/caixa_texto.png (9-slice
## ladrilhado: cantos 1:1, bordas e miolo repetidos), ui/icone_ler.png e ui/seta_avancar.png.
## Sem a arte gravada, tudo e desenhado em codigo (reserva).

const PixelFont := preload("res://scripts/interface/pixel_font.gd")
const Sprites := preload("res://scripts/nucleo/sprites.gd")

const MADEIRA := 0
const PEDRA := 1

const ARTE := "ui/caixa_texto"
## peca -> [x, y, largura, altura, margem esq, cima, dir, baixo] em caixa_texto.png
## (a tabela PECAS de tools/arte/revisao_17_caixa.py). As margens de baixo/direita incluem a
## sombra de 1 px.
const PECAS := {
	"caixa_madeira": [0, 0, 25, 25, 6, 6, 7, 7],
	"caixa_pedra": [25, 0, 25, 25, 6, 6, 7, 7],
	"aba_madeira": [50, 0, 13, 13, 4, 4, 5, 5],
	"aba_pedra": [75, 0, 13, 13, 4, 4, 5, 5],
	"bico_madeira": [100, 0, 8, 5, 0, 0, 0, 0],
	"bico_pedra": [125, 0, 8, 5, 0, 0, 0, 0],
}
## Seta para CIMA piscando sobre a placa (16 quadros de 9x10) e setinha para BAIXO no canto da
## fala que espera o jogador (16 quadros de 7x8).
const ICONE_LER := "ui/icone_ler"
const ICONE_LER_TAM := Vector2(9, 10)
const SETA_AVANCAR := "ui/seta_avancar"
const SETA_AVANCAR_TAM := Vector2(7, 8)
const ICONE_FPS := 12.0

## Velocidade da maquina de escrever (letras por segundo) e de quantas em quantas letras toca
## o blip.
const LETRAS_POR_SEG := 45.0
const BLIP_A_CADA := 2
## Medidas do texto dentro da caixa (fonte pequena: letra de 5 px + acento de 2 + folga).
const LINHA := 9.0  # px de uma linha ate a outra
const PAD_X := 8.0  # da borda de fora da caixa ate o texto (moldura de 5 px + 3)
const PAD_Y := 8.0
const PAD_BAIXO := 9.0  # inclui a sombra de 1 px

## Cores do texto (Endesga 32).
const COR_TEXTO := Color("#ffffff")
const COR_NOME := Color("#fee761")
const COR_AVISO := Color("#c0cbdc")
## Cores da reserva (sem a arte): [contorno, moldura, miolo] por tema.
const RESERVA := [
	[Color("#3e2731"), Color("#b86f50"), Color("#3e2731")],
	[Color("#181425"), Color("#8b9bb4"), Color("#262b44")],
]


## Tema da caixa na cena atual: pedra dentro da torre (Parallax.cenario = 1), madeira no resto.
static func tema_da_cena(tree: SceneTree) -> int:
	if tree == null or tree.current_scene == null:
		return MADEIRA
	var par := tree.current_scene.get_node_or_null("Parallax")
	if par != null and "cenario" in par and int(par.get("cenario")) == 1:
		return PEDRA
	return MADEIRA


# ------------------------------------------------------------------ texto
static func _fonte_peq() -> bool:
	return PixelFont.has_peq()


static func largura(s: String) -> float:
	return PixelFont.width_peq(s) if _fonte_peq() else PixelFont.width(s)


## Quebra o texto em linhas de no maximo 'max_w' px: "|" e "\n" quebram sempre; palavras que nao
## cabem passam para a linha de baixo.
static func quebra(texto: String, max_w: float) -> PackedStringArray:
	var out := PackedStringArray()
	for bloco: String in texto.replace("\n", "|").split("|"):
		var linha := ""
		for palavra: String in bloco.split(" ", false):
			var tenta := palavra if linha.is_empty() else linha + " " + palavra
			if linha.is_empty() or largura(tenta) <= max_w:
				linha = tenta
			else:
				out.append(linha)
				linha = palavra
		out.append(linha)
	return out


## Letras que a maquina de escrever conta (sem as quebras de linha).
static func total_letras(linhas: PackedStringArray) -> int:
	var n := 0
	for l: String in linhas:
		n += l.length()
	return n


## Tamanho do bloco de texto (largura da maior linha, altura das linhas).
static func medida(linhas: PackedStringArray) -> Vector2:
	var w := 0.0
	for l: String in linhas:
		w = maxf(w, largura(l))
	return Vector2(ceilf(w), maxf(1.0, linhas.size()) * LINHA - (LINHA - 7.0))


## Tamanho da caixa inteira (moldura + texto) para estas linhas.
static func tamanho_caixa(linhas: PackedStringArray, largura_min := 0.0) -> Vector2:
	var m := medida(linhas)
	return Vector2(maxf(largura_min, m.x + PAD_X * 2.0 + 1.0), m.y + PAD_Y + PAD_BAIXO)


## Desenha as linhas a partir de (x, y) (canto de cima/esquerda do texto, sem o acento), so as
## 'letras' primeiras (maquina de escrever; < 0 = todas). halign: PixelFont.LEFT ou CENTER
## (CENTER: x = meio do bloco).
static func desenha_linhas(ci: CanvasItem, x: float, y: float, linhas: PackedStringArray,
		letras: int, cor: Color, halign := PixelFont.LEFT) -> void:
	var resta := letras if letras >= 0 else 1 << 30
	for i in linhas.size():
		if resta <= 0:
			return
		var l := linhas[i]
		var vis := l.left(resta) if resta < l.length() else l
		resta -= l.length()
		var lx := x
		if halign == PixelFont.CENTER:
			# a linha fica onde ficara inteira: a maquina de escrever nao faz o texto andar
			lx = x - floorf(largura(l) * 0.5)
		var cy := floorf(y + i * LINHA) + 2.0  # centro da letra de 5 px
		if _fonte_peq():
			PixelFont.draw_peq(ci, lx, cy, vis, cor, PixelFont.LEFT)
		else:
			PixelFont.draw_plain(ci, lx, cy + 1.0, vis, cor, PixelFont.LEFT)


# ------------------------------------------------------------------ moldura
static func _tem_arte() -> bool:
	return Sprites.has_art(ARTE)


## 9-slice LADRILHADO da peca 'peca' em (x, y, w, h): cantos 1:1, bordas e miolo repetidos (as
## emendas da arte tem periodo 6, entao repetir nao mostra costura). Pixels inteiros sempre.
static func _nove(ci: CanvasItem, peca: String, x: float, y: float, w: float, h: float,
		mod: Color) -> void:
	var p: Array = PECAS[peca]
	var tex := Sprites.art(ARTE)
	x = floorf(x)
	y = floorf(y)
	w = floorf(w)
	h = floorf(h)
	var ml: float = minf(p[4], floorf(w / 2.0))
	var mt: float = minf(p[5], floorf(h / 2.0))
	var mr: float = minf(p[6], w - ml)
	var mb: float = minf(p[7], h - mt)
	var sx := [float(p[0]), p[0] + ml, p[0] + p[2] - mr, float(p[0] + p[2])]
	var sy := [float(p[1]), p[1] + mt, p[1] + p[3] - mb, float(p[1] + p[3])]
	var dx := [x, x + ml, x + w - mr, x + w]
	var dy := [y, y + mt, y + h - mb, y + h]
	for j in 3:
		var th: float = sy[j + 1] - sy[j]
		if th <= 0.0:
			continue
		for i in 3:
			var tw: float = sx[i + 1] - sx[i]
			if tw <= 0.0:
				continue
			var yy: float = dy[j]
			while yy < dy[j + 1]:
				var hh := minf(th, dy[j + 1] - yy)
				var xx: float = dx[i]
				while xx < dx[i + 1]:
					var ww := minf(tw, dx[i + 1] - xx)
					ci.draw_texture_rect_region(tex, Rect2(xx, yy, ww, hh),
						Rect2(sx[i], sy[j], ww, hh), mod)
					xx += tw
				yy += th


## Caixa (moldura + miolo) ocupando 'r' (a sombra de 1 px fica dentro de r, embaixo/direita).
static func desenha_caixa(ci: CanvasItem, r: Rect2, tema: int, alfa := 1.0) -> void:
	var mod := Color(1, 1, 1, alfa)
	if _tem_arte():
		_nove(ci, "caixa_pedra" if tema == PEDRA else "caixa_madeira",
			r.position.x, r.position.y, r.size.x, r.size.y, mod)
		return
	var c: Array = RESERVA[clampi(tema, 0, 1)]
	var x := floorf(r.position.x)
	var y := floorf(r.position.y)
	var w := floorf(r.size.x) - 1.0
	var h := floorf(r.size.y) - 1.0
	ci.draw_rect(Rect2(x + 1, y + 1, w, h), Color(Color("#181425"), alfa))
	ci.draw_rect(Rect2(x, y, w, h), Color(c[0], alfa))
	ci.draw_rect(Rect2(x + 1, y + 1, w - 2, h - 2), Color(c[1], alfa))
	ci.draw_rect(Rect2(x + 4, y + 4, w - 8, h - 8), Color(c[2], alfa))


## Aba com o nome de quem fala, com o canto de cima/esquerda em (x, y): 15 px de altura (com a
## sombra); ponha 10 px acima da caixa para ela cobrir so a moldura de cima. Devolve a altura.
static func desenha_aba(ci: CanvasItem, x: float, y: float, nome: String, tema: int,
		alfa := 1.0) -> float:
	var w := largura(nome) + 9.0
	var h := 15.0
	if _tem_arte():
		_nove(ci, "aba_pedra" if tema == PEDRA else "aba_madeira", x, y, w, h, Color(1, 1, 1, alfa))
	else:
		var c: Array = RESERVA[clampi(tema, 0, 1)]
		ci.draw_rect(Rect2(floorf(x), floorf(y), w - 1.0, h - 1.0), Color(c[0], alfa))
		ci.draw_rect(Rect2(floorf(x) + 1, floorf(y) + 1, w - 3.0, h - 3.0), Color(c[2], alfa))
	var cor := Color(COR_NOME, alfa)
	if _fonte_peq():
		PixelFont.draw_peq(ci, floorf(x) + 4.0, floorf(y) + 8.0, nome, cor)
	else:
		PixelFont.draw_plain(ci, floorf(x) + 4.0, floorf(y) + 8.0, nome, cor)
	return h


## Bico do balao (ponta para baixo) com o canto de cima/esquerda em (x, y): 7x4 + sombra.
static func desenha_bico(ci: CanvasItem, x: float, y: float, tema: int, alfa := 1.0) -> void:
	if _tem_arte():
		var p: Array = PECAS["bico_pedra" if tema == PEDRA else "bico_madeira"]
		ci.draw_texture_rect_region(Sprites.art(ARTE), Rect2(floorf(x), floorf(y), p[2], p[3]),
			Rect2(p[0], p[1], p[2], p[3]), Color(1, 1, 1, alfa))
		return
	var c: Array = RESERVA[clampi(tema, 0, 1)]
	for i in 4:
		ci.draw_rect(Rect2(floorf(x) + i, floorf(y) + i, 7 - i * 2, 1), Color(c[0], alfa))


## Icone animado (ICONE_LER ou SETA_AVANCAR) com o canto em (x, y); 't' = segundos.
static func desenha_icone(ci: CanvasItem, nome: String, x: float, y: float, t: float,
		alfa := 1.0) -> void:
	var q := int(t * ICONE_FPS) % 16
	if Sprites.has_art(nome):
		Sprites.draw_art(ci, nome, floorf(x), floorf(y), q, 16, Color(1, 1, 1, alfa))
		return
	# reserva: triangulo piscando
	if q >= 12:
		return
	var cor := Color(COR_NOME, alfa)
	if nome == ICONE_LER:
		for i in 4:
			ci.draw_rect(Rect2(floorf(x) + 4 - i, floorf(y) + 1 + i, 1 + i * 2, 1), cor)
		ci.draw_rect(Rect2(floorf(x) + 3, floorf(y) + 5, 3, 3), cor)
	else:
		for i in 3:
			ci.draw_rect(Rect2(floorf(x) + 1 + i, floorf(y) + 2 + i, 5 - i * 2, 1), Color(COR_TEXTO, alfa))


## Legenda pronta (cutscene): caixa centrada em 'centro' (x = meio, y = meio da caixa) com o
## texto letra a letra pelo tempo 'decorrido' (s) desde que ela entrou. alfa < 1 desbota (use
## com o material de dither). Devolve quantas letras ja aparecem (para tocar o blip ao mudar).
static func desenha_legenda(ci: CanvasItem, centro: Vector2, texto: String, decorrido: float,
		tema := MADEIRA, cor := COR_TEXTO, alfa := 1.0, max_w := 300.0) -> int:
	var linhas := quebra(texto, max_w)
	var tam := tamanho_caixa(linhas)
	var r := Rect2(floorf(centro.x - tam.x * 0.5), floorf(centro.y - tam.y * 0.5), tam.x, tam.y)
	desenha_caixa(ci, r, tema, alfa)
	var letras := mini(total_letras(linhas), int(maxf(0.0, decorrido) * LETRAS_POR_SEG))
	desenha_linhas(ci, r.position.x + floorf(tam.x * 0.5), r.position.y + PAD_Y, linhas, letras,
		Color(cor, alfa), PixelFont.CENTER)
	return letras


## A letra 'i' (contando de 0, sem as quebras) e um espaco? (o blip nao toca nos espacos)
static func eh_espaco(linhas: PackedStringArray, i: int) -> bool:
	for l: String in linhas:
		if i < l.length():
			return l[i] == " "
		i -= l.length()
	return true


# ------------------------------------------------------------------ som
static var _blip: AudioStreamWAV


## "Blip" curto das letras (onda quadrada de 35 ms, caindo de tom), sintetizado uma vez.
static func blip_stream() -> AudioStreamWAV:
	if _blip != null:
		return _blip
	var rate := 22050
	var dur := 0.035
	var n := int(rate * dur)
	var data := PackedByteArray()
	data.resize(n * 2)
	var fase := 0.0
	for k in n:
		var t := float(k) / rate
		var freq := lerpf(980.0, 720.0, float(k) / n)
		fase = fmod(fase + freq / rate, 1.0)
		var s := 1.0 if fase < 0.5 else -1.0
		var env := minf(1.0, t / 0.003) * minf(1.0, (dur - t) / 0.015)
		data.encode_s16(k * 2, int(clampf(s * env * 0.09, -1.0, 1.0) * 32767.0))
	_blip = AudioStreamWAV.new()
	_blip.format = AudioStreamWAV.FORMAT_16_BITS
	_blip.mix_rate = rate
	_blip.stereo = false
	_blip.data = data
	return _blip
