@tool
class_name CorpoCaixa
extends RefCounted
## Estado da caixa (caixa.gd) dividido pelos modulos de scripts/objetos/caixa/: o estado, a
## velocidade, quem a carrega e onde ela comecou.
##
## A posicao e a do proprio no da caixa: guardar uma copia aqui obrigaria a sincronizar a cada
## mudanca de fora (o pato, o vento, as plataformas e os testes mexem em position).
##
## state: idle (parada, caindo ou boiando) | carried (no colo do pato) | thrown (arremessada)

const GRAVIDADE := 0.25
const QUEDA_MAX := 6.0
const LADO := 16.0

var state: String = "idle"
var vel: Vector2 = Vector2.ZERO
var carrier: Node2D = null
## Onde a caixa comecou: volta para ca se cair do mapa ou se o pato reaparecer carregando.
var inicio: Vector2 = Vector2.ZERO

var posicao: Vector2:
	get:
		return _no_da_caixa.position
	set(valor):
		_no_da_caixa.position = valor

var _no_da_caixa: Node2D


## no_da_caixa: so a posicao dele e usada.
func _init(no_da_caixa: Node2D) -> void:
	_no_da_caixa = no_da_caixa
	inicio = no_da_caixa.position


## Caixa 16x16 com a origem no centro da base, em pixels inteiros.
static func retangulo_em(p: Vector2) -> Rect2:
	return Rect2(roundf(p.x) - LADO * 0.5, roundf(p.y) - LADO, LADO, LADO)


func retangulo() -> Rect2:
	return retangulo_em(posicao)
