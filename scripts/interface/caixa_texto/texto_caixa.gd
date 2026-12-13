class_name TextoCaixa
extends RefCounted
## Texto das caixas de fala, placas e legendas: fonte pequena (FontePequena; sem a arte, a
## fonte normal), quebra de linha, medidas da caixa e desenho das linhas letra a letra.

const PixelFont := preload("res://scripts/interface/pixel_font.gd")

## Medidas do texto dentro da caixa (fonte pequena: letra de 5 px + acento de 2 + folga).
const LINHA := 9.0  # px de uma linha ate a outra
const PAD_X := 8.0  # da borda de fora da caixa ate o texto (moldura de 5 px + 3)
const PAD_Y := 8.0
const PAD_BAIXO := 9.0  # inclui a sombra de 1 px

## Cores do texto (Endesga 32).
const COR_TEXTO := Color("#ffffff")
const COR_NOME := Color("#fee761")
const COR_AVISO := Color("#c0cbdc")


static func largura(s: String) -> float:
	return FontePequena.largura(s) if FontePequena.existe() else PixelFont.width(s)


## Quebra o texto em linhas de no maximo 'max_w' px: "|" e "\n" quebram sempre; palavras que nao
## cabem passam para a linha de baixo.
static func quebra(texto: String, max_w: float) -> PackedStringArray:
	var out := PackedStringArray()
	for bloco: String in texto.replace("\n", "|").split("|"):
		out.append_array(_quebra_bloco(bloco, max_w))
	return out


## Um bloco sem quebras forcadas, cortado nas palavras que passam de 'max_w'.
static func _quebra_bloco(bloco: String, max_w: float) -> PackedStringArray:
	var out := PackedStringArray()
	var linha := ""
	for palavra: String in bloco.split(" ", false):
		var tenta := palavra if linha.is_empty() else linha + " " + palavra
		if linha.is_empty() or largura(tenta) <= max_w:
			linha = tenta
			continue
		out.append(linha)
		linha = palavra
	out.append(linha)
	return out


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
		if FontePequena.existe():
			FontePequena.desenha(ci, lx, cy, vis, cor, PixelFont.LEFT)
		else:
			PixelFont.draw_plain(ci, lx, cy + 1.0, vis, cor, PixelFont.LEFT)
