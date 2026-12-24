class_name SeguidorSuave
extends RefCounted
## Posicao que persegue um alvo sem tranco (camera.gd, pedido do dono de 2026-12-24: rolagem suave em
## todos os estados do pato). Dois cuidados somados:
## - faixa de transicao: perto do centro a camera quase nao reage, e a forca do puxao cresce aos poucos
##   ate a borda da faixa. Um passinho ou uma virada nao arrastam a tela, e parado ela ainda recentra;
## - segundo filtro: sem ele a camera mudaria de velocidade no mesmo quadro em que o alvo muda.

var _ritmo_no_centro: Vector2  # fracao do caminho por quadro com o alvo no centro, em cada eixo
var _ritmo_na_borda: Vector2  # a mesma fracao da borda da faixa para fora
var _faixa: Vector2  # px do centro ate a borda da faixa
var _amortece: Vector2  # fracao por quadro do segundo filtro
var _posicao := Vector2.ZERO
var _meio := Vector2.ZERO


func _init(ritmo_no_centro: Vector2, ritmo_na_borda: Vector2, faixa: Vector2, amortece: Vector2) -> void:
	_ritmo_no_centro = ritmo_no_centro
	_ritmo_na_borda = ritmo_na_borda
	_faixa = faixa
	_amortece = amortece


func posicao() -> Vector2:
	return _posicao


## Vai direto ao alvo, parado (primeiro quadro, pato que reapareceu longe).
func pular_para(alvo: Vector2) -> void:
	_posicao = alvo
	_meio = alvo


func seguir(alvo: Vector2) -> void:
	var falta := alvo - _meio
	_meio += falta * _ritmo(falta.abs())
	_posicao += (_meio - _posicao) * _amortece


func _ritmo(distancia: Vector2) -> Vector2:
	var peso := Vector2(smoothstep(0.0, _faixa.x, distancia.x), smoothstep(0.0, _faixa.y, distancia.y))
	return _ritmo_no_centro + (_ritmo_na_borda - _ritmo_no_centro) * peso


## prende: (posicao: Vector2) -> Vector2, a regra do limite da arena.
func prender(prende: Callable) -> void:
	_posicao = prende.call(_posicao)
	_meio = prende.call(_meio)
