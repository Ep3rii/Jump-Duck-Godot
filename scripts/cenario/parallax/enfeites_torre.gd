extends RefCounted
## Onde ficam as janelas e os estandartes da parede da torre por dentro. Os enfeites ficam presos
## ao mundo (ENFEITE_FATOR 1.0), e nao a parede de tijolos (que anda mais devagar): assim cada um
## tem um lugar fixo e da para escolher esse lugar pelo terreno, sem arco de janela nascendo no
## chao nem estandarte atravessado por plataforma.

const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")
const TerrenoFixo := preload("res://scripts/cenario/parallax/terreno_fixo.gd")

const ENFEITE_FATOR := 1.0
## Uma janela por celula (e um estandarte em celula sim, celula nao).
const CELULA := Vector2(160.0, 144.0)
## Retangulo de cada enfeite em volta do seu ponto (x, y, largura, altura) e quanto precisa
## ficar livre embaixo dele.
const RET_JANELA := Rect2(-18.0, -30.0, 36.0, 60.0)
const LIVRE_JANELA := 16.0
const RET_BANDEIRA := Rect2(-10.0, 0.0, 20.0, 56.0)
const LIVRE_BANDEIRA := 16.0

var _terreno: TerrenoFixo
## Celula da grade (Vector2i) -> [janela, bandeira] ja testados no terreno (Vector2 no mundo,
## ou null quando nao coube na celula).
var _por_celula: Dictionary = {}


func _init(terreno: TerrenoFixo) -> void:
	_terreno = terreno


## Janelas e estandartes da parede que aparecem na tela: [[centro da janela...],
## [canto do estandarte...]], em coordenadas do mundo. 'dourado' (sala do trono) poe estandarte
## em toda celula.
func pontos_na_tela(v: Vista, dourado: bool) -> Array:
	var ox := v.x * ENFEITE_FATOR
	var oy := v.y * ENFEITE_FATOR
	var janelas: Array[Vector2] = []
	var bandeiras: Array[Vector2] = []
	var c0 := floori((ox - 120.0) / CELULA.x)
	var r0 := floori((oy - 110.0) / CELULA.y)
	var desvio := Vector2(v.x - ox, v.y - oy).floor()
	for r in range(r0, r0 + int(v.altura / CELULA.y) + 3):
		for c in range(c0, c0 + int(v.largura / CELULA.x) + 3):
			_juntar_enfeites(_enfeites_da_celula(c, r, dourado), desvio, janelas, bandeiras)
	return [janelas, bandeiras]


static func _juntar_enfeites(enfeites: Array, desvio: Vector2, janelas: Array[Vector2],
		bandeiras: Array[Vector2]) -> void:
	if enfeites[0] != null:
		janelas.append(enfeites[0] + desvio)
	if enfeites[1] != null:
		bandeiras.append(enfeites[1] + desvio)


func _enfeites_da_celula(c: int, r: int, dourado: bool) -> Array:
	var chave := Vector2i(c, r)
	if _por_celula.has(chave):
		return _por_celula[chave]
	var bx := c * CELULA.x
	var by := r * CELULA.y
	var enfeites := [_lugar_livre(Vector2(bx + 60.0, by + 62.0), RET_JANELA, LIVRE_JANELA), null]
	if posmod(c + r, 2) == 0 or dourado:
		enfeites[1] = _lugar_livre(Vector2(bx + 96.0, by + 30.0), RET_BANDEIRA, LIVRE_BANDEIRA)
	# so guarda depois que o terreno da fase existe (o teste e feito uma vez por celula)
	if _terreno.tem_tiles():
		_por_celula[chave] = enfeites
	return enfeites


## Ponto livre para um enfeite: tenta o lugar original e depois sobe de 16 em 16 px (ate 3
## vezes); se ainda bater em algo solido, o enfeite nao aparece nessa celula.
func _lugar_livre(p: Vector2, ret: Rect2, livre_embaixo: float) -> Variant:
	for i in 4:
		var q := p - Vector2(0.0, 16.0 * i)
		var r := Rect2(q + ret.position, ret.size)
		r.size.y += livre_embaixo
		if not _terreno.bate(r):
			return q
	return null
