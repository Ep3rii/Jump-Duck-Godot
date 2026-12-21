extends RefCounted
## Medidas lidas dos PNGs das camadas de fundo (cor da base, pico mais alto, crista por coluna).
## Ler a imagem custa caro e a arte nao muda durante o jogo: cada medida e lida uma vez so e
## guardada aqui para todas as fases.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

static var _cor_da_base: Dictionary = {}
static var _topo: Dictionary = {}
static var _cristas: Dictionary = {}


## Cor da ultima linha da tira (pintada embaixo dela, em salas altas).
static func cor_da_base_da_textura(textura: Texture2D) -> Color:
	var id := textura.get_rid()
	if not _cor_da_base.has(id):
		_cor_da_base[id] = textura.get_image().get_pixel(0, textura.get_height() - 1)
	return _cor_da_base[id]


## Primeira linha com pixel da arte (o pico mais alto de uma tira de morros).
static func topo(arte: String) -> float:
	if not _topo.has(arte):
		_topo[arte] = float(Sprites.art(arte).get_image().get_used_rect().position.y)
	return _topo[arte]


## Primeira linha opaca de cada coluna da arte (a crista de uma tira de morros).
static func cristas(arte: String) -> PackedInt32Array:
	if _cristas.has(arte):
		return _cristas[arte]
	var imagem := Sprites.art(arte).get_image()
	var por_coluna := PackedInt32Array()
	por_coluna.resize(imagem.get_width())
	for x in imagem.get_width():
		por_coluna[x] = _primeira_linha_opaca(imagem, x)
	_cristas[arte] = por_coluna
	return por_coluna


## Coluna toda transparente = altura da imagem (sem crista).
static func _primeira_linha_opaca(imagem: Image, x: int) -> int:
	for y in imagem.get_height():
		if imagem.get_pixel(x, y).a > 0.5:
			return y
	return imagem.get_height()
