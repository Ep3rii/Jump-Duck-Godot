class_name LugaresTorre
extends RefCounted
## Onde ficam as janelas e os estandartes da parede da torre por dentro: uma janela por celula da grade
## (e um estandarte em celula sim, celula nao), so onde o terreno da fase deixa, sem arco de janela
## nascendo no chao, estandarte atravessado por plataforma nem coluna ou mecanismo na frente deles. Tudo
## em multiplos de 16 px.

const CELULA := Vector2(160.0, 144.0)
## Retangulo de cada enfeite em volta do seu ponto (x, y, largura, altura) e quanto precisa
## ficar livre embaixo dele.
const RET_JANELA := Rect2(-18.0, -30.0, 36.0, 60.0)
const LIVRE_JANELA := 16.0
const RET_BANDEIRA := Rect2(-10.0, 0.0, 20.0, 56.0)
const LIVRE_BANDEIRA := 16.0
## Quanto o enfeite pode andar para os lados quando o lugar original esta ocupado, do mais perto ao mais longe.
const DESVIOS: Array[float] = [0.0, 16.0, -16.0, 32.0, -32.0]

var _terreno: TerrenoFixo
var _na_frente: Array[Rect2]
## O que ja foi posto na parede: um enfeite nao encosta no outro.
var _ocupados: Array[Rect2] = []


## na_frente: retangulos do que o jogo desenha na frente da parede sem ser terreno (sino, veneziana, jorro,
## pedras soltas).
func _init(terreno: TerrenoFixo, na_frente: Array[Rect2] = []) -> void:
	_terreno = terreno
	_na_frente = na_frente


## [[centro do vidro de cada janela], [meio de cima de cada estandarte]] dentro de 'sala' (px do mundo).
## em_toda_celula: estandarte em todas (sala do trono).
func escolher(sala: Rect2, em_toda_celula: bool) -> Array:
	var janelas: Array[Vector2] = []
	var estandartes: Array[Vector2] = []
	_ocupados.clear()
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


## Ponto livre para um enfeite: tenta o lugar original, depois sobe de 16 em 16 px (ate 3 vezes) e entao
## repete ao lado; se nada servir, o enfeite nao aparece nessa celula.
func _lugar_livre(p: Vector2, ret: Rect2, livre_embaixo: float) -> Variant:
	for desvio in DESVIOS:
		for i in 4:
			var q := p + Vector2(desvio, -16.0 * i)
			var peca := Rect2(q + ret.position, ret.size)
			if _parede_livre(peca, livre_embaixo):
				_ocupados.append(peca)
				return q
	return null


func _parede_livre(peca: Rect2, livre_embaixo: float) -> bool:
	if TorreFundo.bate_em_coluna(peca):
		return false
	if (_ocupados + _na_frente).any(func(outra: Rect2) -> bool: return outra.intersects(peca)):
		return false
	return not _terreno.bate(peca.grow_side(SIDE_BOTTOM, livre_embaixo))
