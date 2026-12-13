class_name DesenhoToqueReserva
extends RefCounted
## Botoes de toque desenhados em codigo (reserva, sem ui/botoes_toque.png): cruz do direcional
## com setas, discos do A (seta de pulo) e do B (caixinha) e o quadrado da pausa. Solto aparece
## em dither (ALFA no alfa da cor), apertado fica cheio e afunda 1 px.

const ALFA := DesenhoToqueArte.ALFA

const COR_FUNDO := Color("#262b44")
const COR_FUNDO_ON := Color("#3a4466")
const COR_BORDA := Color("#8b9bb4")
const COR_BORDA_ON := Color("#ffffff")
const COR_ICONE := Color("#c0cbdc")
const COR_PULO := Color("#feae34")
const COR_PEGA := Color("#63c74d")
const COR_SOMBRA := Color("#181425")
const BRACOS: Dictionary = {"left": Vector2.LEFT, "right": Vector2.RIGHT, "up": Vector2.UP,
	"down": Vector2.DOWN}

var _ci: CanvasItem
var _apertadas: AcoesApertadasToque


func _init(ci: CanvasItem, apertadas: AcoesApertadasToque) -> void:
	_ci = ci
	_apertadas = apertadas


func desenha() -> void:
	_desenha_dpad()
	_desenha_botao(LayoutToque.PULO_C, LayoutToque.PULO_R, _apertadas.esta_apertada("jump"),
		COR_PULO, "pulo")
	_desenha_botao(LayoutToque.PEGA_C, LayoutToque.PEGA_R, _apertadas.esta_apertada("grab"),
		COR_PEGA, "pega")
	_desenha_pausa()


## Cor com o alfa de solto/apertado (o material de dither transforma em pixel cheio ou vazio).
func _cor_alfa(cor: Color, on: bool) -> Color:
	return Color(cor, 1.0 if on else ALFA)


func _retangulo(x: float, y: float, w: float, h: float, cor: Color) -> void:
	_ci.draw_rect(Rect2(floorf(x), floorf(y), w, h), cor)


## Disco de pixels (linhas inteiras, sem antisserrilhado).
func _disco(c: Vector2, r: int, cor: Color) -> void:
	for dy in range(-r, r + 1):
		var w := floori(sqrt(r * r - dy * dy + r * 0.8))
		_retangulo(c.x - w, c.y + dy, w * 2 + 1, 1, cor)


## Triangulo de pixels apontando para 'dir' (seta do direcional), ponta em 'p'.
func _seta(p: Vector2, dir: Vector2, cor: Color) -> void:
	var lado := Vector2(-dir.y, dir.x)
	for i in 4:
		var meio := p - dir * i
		for j in range(-i, i + 1):
			var q := meio + lado * j
			_retangulo(q.x, q.y, 1, 1, cor)


func _desenha_dpad() -> void:
	var c := LayoutToque.DPAD_C
	var b := LayoutToque.DPAD_BRACO
	var l := LayoutToque.DPAD_LARG
	var algum_braco := _apertadas.alguma_apertada(LayoutToque.DIRECOES)
	var borda := _cor_alfa(COR_BORDA, algum_braco)
	# cruz: borda e depois o miolo 1 px para dentro
	_retangulo(c.x - b - l, c.y - l, (b + l) * 2 + 1, l * 2 + 1, borda)
	_retangulo(c.x - l, c.y - b - l, l * 2 + 1, (b + l) * 2 + 1, borda)
	var fundo := _cor_alfa(COR_FUNDO, algum_braco)
	_retangulo(c.x - b - l + 1, c.y - l + 1, (b + l) * 2 - 1, l * 2 - 1, fundo)
	_retangulo(c.x - l + 1, c.y - b - l + 1, l * 2 - 1, (b + l) * 2 - 1, fundo)
	for acao: String in BRACOS:
		var d: Vector2 = BRACOS[acao]
		var on := _apertadas.esta_apertada(acao)
		if on:
			_acende_braco(d)
		var ponta := c + d * (b + l - 4)
		_seta(ponta, d, _cor_alfa(COR_BORDA_ON if on else COR_ICONE, algum_braco))


## Braco apertado do direcional na direcao 'd' acende.
func _acende_braco(d: Vector2) -> void:
	var c := LayoutToque.DPAD_C
	var b := LayoutToque.DPAD_BRACO
	var l := LayoutToque.DPAD_LARG
	var a := c + d * (l + 1)
	var e := c + d * (b + l - 1)
	var rr := Rect2(a, Vector2.ZERO).expand(e)
	rr = rr.grow_individual(
		0 if d.x != 0 else l - 2, 0 if d.y != 0 else l - 2,
		0 if d.x != 0 else l - 2, 0 if d.y != 0 else l - 2)
	_retangulo(rr.position.x, rr.position.y, rr.size.x + 1, rr.size.y + 1, _cor_alfa(COR_FUNDO_ON, true))


func _desenha_botao(c: Vector2, r: int, on: bool, destaque: Color, icone: String) -> void:
	var dy := 1.0 if on else 0.0  # apertado afunda 1 px
	var cc := c + Vector2(0, dy)
	if not on:
		_disco(c + Vector2(0, 1), r, _cor_alfa(COR_SOMBRA, false))  # sombra embaixo
	_disco(cc, r, _cor_alfa(COR_BORDA_ON if on else COR_BORDA, on))
	_disco(cc, r - 1, _cor_alfa(COR_FUNDO_ON if on else COR_FUNDO, on))
	var cor := _cor_alfa(COR_BORDA_ON if on else destaque, on)
	if icone == "pulo":
		# seta para cima com haste
		_seta(cc + Vector2(0, -5), Vector2.UP, cor)
		_retangulo(cc.x - 1, cc.y - 2, 3, 7, cor)
		return
	# caixinha (pegar / arremessar caixa)
	_retangulo(cc.x - 4, cc.y - 3, 9, 7, cor)
	_retangulo(cc.x - 3, cc.y - 2, 7, 5, _cor_alfa(COR_FUNDO_ON if on else COR_FUNDO, on))
	_retangulo(cc.x - 3, cc.y, 7, 1, cor)


func _desenha_pausa() -> void:
	var on := _apertadas.esta_apertada("pause")
	var p := LayoutToque.PAUSA
	_retangulo(p.position.x, p.position.y, p.size.x, p.size.y, _cor_alfa(COR_BORDA_ON if on else COR_BORDA, on))
	_retangulo(p.position.x + 1, p.position.y + 1, p.size.x - 2, p.size.y - 2,
		_cor_alfa(COR_FUNDO_ON if on else COR_FUNDO, on))
	var cor := _cor_alfa(COR_BORDA_ON if on else COR_ICONE, on)
	_retangulo(p.position.x + 4, p.position.y + 4, 2, 6, cor)
	_retangulo(p.position.x + 8, p.position.y + 4, 2, 6, cor)
