extends RefCounted
## Caixa de texto do jogo: moldura em pixel art (MolduraCaixa), texto na fonte pequena
## (TextoCaixa), letra a letra (MaquinaEscrever), icones (IconesCaixa) e o blip (BlipLetras),
## todos em scripts/interface/caixa_texto/. Usada pelas falas e legendas (LegendaUi), pelos
## baloes das placas (dica.gd) e dos bichos (animal.gd). Aqui fica so a legenda pronta das
## cutscenes, que junta as partes.
## Uso: const CaixaTexto := preload("res://scripts/interface/caixa_texto.gd")

const PixelFont := preload("res://scripts/interface/pixel_font.gd")


## Legenda pronta (cutscene): caixa centrada em 'centro' (x = meio, y = meio da caixa) com o
## texto letra a letra pelo tempo 'decorrido' (s) desde que ela entrou. alfa < 1 desbota (use
## com o material de dither). Devolve quantas letras ja aparecem (para tocar o blip ao mudar).
static func desenha_legenda(ci: CanvasItem, centro: Vector2, texto: String, decorrido: float,
		tema := MolduraCaixa.MADEIRA, cor := TextoCaixa.COR_TEXTO, alfa := 1.0,
		max_w := 300.0) -> int:
	var linhas := TextoCaixa.quebra(texto, max_w)
	var tam := TextoCaixa.tamanho_caixa(linhas)
	var r := Rect2(floorf(centro.x - tam.x * 0.5), floorf(centro.y - tam.y * 0.5), tam.x, tam.y)
	MolduraCaixa.desenha_caixa(ci, r, tema, alfa)
	var letras := mini(MaquinaEscrever.total_letras(linhas),
		int(maxf(0.0, decorrido) * MaquinaEscrever.LETRAS_POR_SEG))
	TextoCaixa.desenha_linhas(ci, r.position.x + floorf(tam.x * 0.5), r.position.y + TextoCaixa.PAD_Y,
		linhas, letras, Color(cor, alfa), PixelFont.CENTER)
	return letras
