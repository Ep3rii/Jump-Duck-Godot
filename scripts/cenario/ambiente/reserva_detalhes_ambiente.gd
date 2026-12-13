class_name ReservaDetalhesAmbiente
extends RefCounted
## Desenho em codigo dos detalhes do chao e do teto, de reserva para quando a arte
## (DesenhoDetalhesAmbiente) falta. Os detalhes do brejo nao tem reserva: sem a arte, somem.

# Cores so da ENDESGA 32 (a paleta da arte, ver tools/arte/pixelkit.py), sem clarear/escurecer
# em codigo: o tom de luz e o de sombra sao outra cor da paleta.
const GRASS := Color("#3e8948")
const GRASS_DARK := Color("#265c42")
const GRASS_LIGHT := Color("#63c74d")
const PETALS: Array[Color] = [Color("#ffffff"), Color("#fee761"), Color("#f6757a"), Color("#b55088")]
const FLOWER_CORE := Color("#feae34")
const PEBBLE := Color("#8b9bb4")
const PEBBLE_LIGHT := Color("#c0cbdc")
const MOSS := Color("#3e8948")
const MOSS_DARK := Color("#265c42")
const RUBBLE := Color("#8b9bb4")
const RUBBLE_DARK := Color("#5a6988")
const WEB := Color("#c0cbdc")
## Teia de canto (so onde parede encontra teto), pixel a pixel (1 px opaco), com o canto em
## (0, 0): um fio na diagonal e dois arcos ligando teto e parede. Sem fio colado no teto nem na
## parede (com eles a teia virava uma letra).
const WEB_PIXELS: Array[Vector2i] = [
	Vector2i(0, 0), Vector2i(1, 1), Vector2i(2, 2), Vector2i(3, 3), Vector2i(4, 4), Vector2i(5, 5),
	Vector2i(6, 6), Vector2i(7, 7),
	Vector2i(3, 0), Vector2i(3, 1), Vector2i(2, 1), Vector2i(1, 2), Vector2i(1, 3), Vector2i(0, 3),
	Vector2i(6, 0), Vector2i(6, 1), Vector2i(5, 2), Vector2i(5, 3), Vector2i(3, 5), Vector2i(2, 5),
	Vector2i(1, 6), Vector2i(0, 6)]


static func desenhar(canvas: CanvasItem, p: Vector2, kind: String, h: int, tempo: float) -> void:
	match kind:
		"tufo":
			_tufo(canvas, p, h, tempo)
		"flor":
			_flor(canvas, p, h, tempo)
		"pedrinha":
			canvas.draw_rect(Rect2(p.x, p.y - 2, 3, 2), PEBBLE)
			canvas.draw_rect(Rect2(p.x, p.y - 2, 2, 1), PEBBLE_LIGHT)
		"musgo":
			canvas.draw_rect(Rect2(p.x - 1, p.y - 1, 5, 2), MOSS_DARK)
			canvas.draw_rect(Rect2(p.x, p.y - 2, 3, 1), MOSS)
		"entulho":
			canvas.draw_rect(Rect2(p.x, p.y - 2, 2, 2), RUBBLE)
			canvas.draw_rect(Rect2(p.x + 2, p.y - 1, 2, 1), RUBBLE_DARK)
		"teia":
			_teia(canvas, p, h == 1)
		"musgo_pendurado":
			_musgo_pendurado(canvas, p, h, tempo)


## 3 folhinhas de 1 px; so a ponta balanca, 1 px inteiro por vez.
static func _tufo(canvas: CanvasItem, p: Vector2, h: int, tempo: float) -> void:
	var sway := roundf(sin(tempo * 2.0 + p.x * 0.1) * 0.8)
	var tall := 2.0 + h % 3
	var base := p.floor()
	var altos: Array[float] = [tall, tall + 1.0, tall - 1.0]
	var cores: Array[Color] = [GRASS_DARK, GRASS, GRASS_LIGHT]
	for f in 3:
		var alto := altos[f]
		var cor := cores[f]
		canvas.draw_rect(Rect2(base.x + f, base.y - alto + 1.0, 1, alto - 1.0), cor)
		canvas.draw_rect(Rect2(base.x + f + sway, base.y - alto, 1, 1), cor)


static func _flor(canvas: CanvasItem, p: Vector2, h: int, tempo: float) -> void:
	var sway := roundf(sin(tempo * 1.6 + p.x * 0.13) * 0.7)
	var c := PETALS[h % PETALS.size()]
	var base := p.floor()
	canvas.draw_rect(Rect2(base.x, base.y - 3, 1, 3), GRASS_DARK)
	canvas.draw_rect(Rect2(base.x - 1 + sway, base.y - 6, 3, 2), c)
	canvas.draw_rect(Rect2(base.x + sway, base.y - 7, 1, 4), c)
	canvas.draw_rect(Rect2(base.x + sway, base.y - 6, 1, 1), FLOWER_CORE)


## Canto esquerdo ou direito do bloco de ar (espelhada em x).
static func _teia(canvas: CanvasItem, p: Vector2, direita: bool) -> void:
	var x0 := floorf(p.x) + (15.0 if direita else 0.0)
	for c in WEB_PIXELS:
		var dx := -c.x if direita else c.x
		canvas.draw_rect(Rect2(x0 + dx, floorf(p.y) + c.y, 1, 1), WEB)


static func _musgo_pendurado(canvas: CanvasItem, p: Vector2, h: int, tempo: float) -> void:
	var comprimento := 3.0 + h % 6
	var sway := roundf(sin(tempo * 1.2 + p.x) * 0.6)
	var base := p.floor()
	canvas.draw_rect(Rect2(base.x + 4, base.y, 1, comprimento - 1.0), MOSS_DARK)
	canvas.draw_rect(Rect2(base.x + 4 + sway, base.y + comprimento - 1.0, 1, 1), MOSS_DARK)
	var curto := maxf(2.0, floorf(comprimento * 0.6))
	canvas.draw_rect(Rect2(base.x + 7, base.y, 1, curto - 1.0), MOSS)
	canvas.draw_rect(Rect2(base.x + 7 + sway, base.y + curto - 1.0, 1, 1), MOSS)
