class_name TeclasDepuracao
extends RefCounted
## Teclas de depuracao F1..F4 (o Game so chama em build de debug, dentro de uma fase):
## F1 invencivel, F2 +1 vida, F3 recomeca a fase, F4 conclui a fase agora.
## Recebe por injecao a partida e os passos do fluxo que usa.

var _partida: Partida
var _ao_recomecar_fase: Callable  # () -> void
var _ao_concluir_fase: Callable  # () -> void


func _init(partida: Partida, ao_recomecar_fase: Callable, ao_concluir_fase: Callable) -> void:
	_partida = partida
	_ao_recomecar_fase = ao_recomecar_fase
	_ao_concluir_fase = ao_concluir_fase


## jogando: o jogo esta no estado "playing" (F4 so conclui a fase jogando).
func apertou(code: Key, jogando: bool) -> void:
	if code == KEY_F4 and jogando:
		_ao_concluir_fase.call()
		return
	match code:
		KEY_F1:
			_partida.debug_invincible = not _partida.debug_invincible
		KEY_F2:
			_partida.player_lives = mini(_partida.max_lives, _partida.player_lives + 1)
		KEY_F3:
			_ao_recomecar_fase.call()
