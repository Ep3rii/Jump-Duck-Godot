class_name GradeDaTela
extends RefCounted
## Encaixa a camera nos pixels da TELA, nao nos do mundo. Com o zoom de 0,8, um pixel do mundo ocupa 4 px
## em 1080p e 2,4 em 720p: andando de pixel em pixel do mundo a rolagem saia em saltos desiguais. Num
## passo inteiro da tela a imagem toda desliza junta, e a arte nao tremula.

const FOLGA := 0.001  # a conta em ponto flutuante nao pode cair no pixel de tras


## px_por_mundo: pixels da tela em cada pixel do mundo. minimo: a borda (da sala ou da arena) que o
## arredondamento para tras nao pode passar; se 'pos' ja esta antes dela, fica livre.
static func encaixar(pos: Vector2, px_por_mundo: float, minimo: Vector2) -> Vector2:
	var preso := ((pos * px_por_mundo + Vector2(FOLGA, FOLGA)).floor()) / px_por_mundo
	return Vector2(maxf(preso.x, minf(pos.x, minimo.x)), maxf(preso.y, minf(pos.y, minimo.y)))
