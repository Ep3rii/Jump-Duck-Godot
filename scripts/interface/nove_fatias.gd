class_name NoveFatias
extends RefCounted
## Cortes de um 9-slice em pixels inteiros: as 4 colunas/linhas da peca no atlas e as 4 no
## destino (cantos 1:1). Quem desenha decide se o miolo estica (kit da UI) ou ladrilha (caixa
## de texto). A margem encolhe quando o destino e menor que os dois cantos juntos.

var origem_x: Array[float] = []
var origem_y: Array[float] = []
var destino_x: Array[float] = []
var destino_y: Array[float] = []


## 'peca' = [x, y, largura, altura, margem esquerda, cima, direita, baixo] dentro do atlas.
static func cortar(peca: Array, x: float, y: float, w: float, h: float) -> NoveFatias:
	x = floorf(x)
	y = floorf(y)
	w = floorf(w)
	h = floorf(h)
	var ml: float = minf(peca[4], floorf(w / 2.0))
	var mt: float = minf(peca[5], floorf(h / 2.0))
	var mr: float = minf(peca[6], w - ml)
	var mb: float = minf(peca[7], h - mt)
	var sx := float(peca[0])
	var sy := float(peca[1])
	var sw := float(peca[2])
	var sh := float(peca[3])
	var cortes := NoveFatias.new()
	cortes.origem_x.assign([sx, sx + ml, sx + sw - mr, sx + sw])
	cortes.origem_y.assign([sy, sy + mt, sy + sh - mb, sy + sh])
	cortes.destino_x.assign([x, x + ml, x + w - mr, x + w])
	cortes.destino_y.assign([y, y + mt, y + h - mb, y + h])
	return cortes
