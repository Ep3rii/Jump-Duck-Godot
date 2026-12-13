@tool
class_name VeuAgua
extends RefCounted
## Veu da frente da agua: um quadriculado (dither ordenado, PixelFx.material_dither: o alfa da
## cor vira cobertura, pixel cheio ou vazio) na cor do fundo do lago. No fundo ele some (mesma
## cor) e no pato/jacare mergulhado vira pontinhos de agua -- "dentro" d'agua sem alfa.

## Fracao de pixels acesos (Bayer 4x4, os limiares mais baixos). Leve (2/16, pontinhos em
## diagonal) para o pato mergulhado manter o contorno escuro e o laranja do bico.
const VEU_COBERTURA := 2.0 / 16.0
## Grama do fundo do lago: o mesmo quadriculado, mais denso (4/16), no azul fundo por cima da
## faixa de grama do chao submerso, para ela ficar "dentro" d'agua (sem ele parecia gramado seco).
const FUNDO_COBERTURA := 4.0 / 16.0
const FUNDO_ALTURA := 6.0  # px da faixa de grama do tile de topo
## A grama do fundo passa 3 px para os lados: a curva da grama no pe das margens.
const FUNDO_SOBRA := 3.0
const BLOCO := 16.0


## Abaixo da espuma (opaca, 16 px) ate o fundo, na cor do fundo de cada metade. Com a arte nova
## o corpo e todo da cor funda (os reflexos claros sao poucos), entao o veu inteiro e dessa cor.
static func desenhar(canvas: CanvasItem, estilo: EstiloAgua, arte_nova: bool, tiles: Vector2i) -> void:
	var w := BLOCO * tiles.x
	var h := BLOCO * tiles.y
	if h > BLOCO and arte_nova:
		canvas.draw_rect(Rect2(0, -h + BLOCO, w, h - BLOCO), Color(estilo.col_deep, VEU_COBERTURA))
	elif h > BLOCO:
		_duas_metades(canvas, estilo, w, h)
	canvas.draw_rect(Rect2(-FUNDO_SOBRA, 0.0, w + 2.0 * FUNDO_SOBRA, FUNDO_ALTURA),
		Color(estilo.col_deep, FUNDO_COBERTURA))


## Arte antiga: metade de cima na cor rasa, metade de baixo na funda.
static func _duas_metades(canvas: CanvasItem, estilo: EstiloAgua, w: float, h: float) -> void:
	var meio := -h * 0.5
	var topo := -h + BLOCO
	if topo < meio:
		canvas.draw_rect(Rect2(0, topo, w, meio - topo), Color(estilo.col_back, VEU_COBERTURA))
	canvas.draw_rect(Rect2(0, maxf(topo, meio), w, -maxf(topo, meio)), Color(estilo.col_deep, VEU_COBERTURA))
