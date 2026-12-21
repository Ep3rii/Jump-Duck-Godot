class_name LugaresTorre
extends RefCounted
## Onde ficam as janelas e os estandartes da parede da torre por dentro: uma janela por celula da grade
## (e um estandarte em celula sim, celula nao), so onde o terreno da fase deixa, sem arco de janela
## nascendo no chao nem estandarte atravessado por plataforma. Tudo em multiplos de 16 px.

const CELULA := Vector2(160.0, 144.0)
## Retangulo de cada enfeite em volta do seu ponto (x, y, largura, altura) e quanto precisa
## ficar livre embaixo dele.
const RET_JANELA := Rect2(-18.0, -30.0, 36.0, 60.0)
const LIVRE_JANELA := 16.0
const RET_BANDEIRA := Rect2(-10.0, 0.0, 20.0, 56.0)
const LIVRE_BANDEIRA := 16.0

var _terreno: TerrenoFixo


func _init(terreno: TerrenoFixo) -> void:
	_terreno = terreno


## [[centro do vidro de cada janela], [meio de cima de cada estandarte]] dentro de 'sala' (px do mundo).
## em_toda_celula: estandarte em todas (sala do trono).
func escolher(sala: Rect2, em_toda_celula: bool) -> Array:
	var janelas: Array[Vector2] = []
	var estandartes: Array[Vector2] = []
	for linha in range(floori(sala.position.y / CELULA.y), ceili(sala.end.y / CELULA.y)):
		for coluna in range(floori(sala.position.x / CELULA.x), ceili(sala.end.x / CELULA.x)):
			var canto := Vector2(coluna, linha) * CELULA
			_juntar(janelas, _lugar_livre(canto + Vector2(56.0, 64.0), RET_JANELA, LIVRE_JANELA), sala)
			if em_toda_celula or posmod(coluna + linha, 2) == 0:
				_juntar(estandartes, _lugar_livre(canto + Vector2(96.0, 32.0), RET_BANDEIRA, LIVRE_BANDEIRA), sala)
	return [janelas, estandartes]


static func _juntar(lugares: Array[Vector2], lugar: Variant, sala: Rect2) -> void:
	if lugar != null and sala.has_point(lugar):
		lugares.append(lugar)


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
