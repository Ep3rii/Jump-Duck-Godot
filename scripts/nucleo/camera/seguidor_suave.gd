class_name SeguidorSuave
extends RefCounted
## Posicao que persegue um alvo sem tranco (camera.gd, pedido do dono de 2026-12-24: rolagem suave em
## todos os estados do pato). Sao dois filtros em serie: com um so, a camera ja sai na velocidade cheia
## no quadro em que o pato arranca, para, vira ou olha para cima; com dois, ela acelera e freia.

var _passo: Vector2  # fracao do caminho por quadro, em cada eixo e em cada filtro
var _posicao := Vector2.ZERO
var _meio := Vector2.ZERO


func _init(passo: Vector2) -> void:
	_passo = passo


func posicao() -> Vector2:
	return _posicao


## Vai direto ao alvo, parado (primeiro quadro, pato que reapareceu longe).
func pular_para(alvo: Vector2) -> void:
	_posicao = alvo
	_meio = alvo


func seguir(alvo: Vector2) -> void:
	_meio += (alvo - _meio) * _passo
	_posicao += (_meio - _posicao) * _passo


## prende: (posicao: Vector2) -> Vector2, a regra do limite da arena.
func prender(prende: Callable) -> void:
	_posicao = prende.call(_posicao)
	_meio = prende.call(_meio)
