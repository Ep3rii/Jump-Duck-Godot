extends RefCounted
## Teclas de depuracao F1..F4 (o Game so chama em build de debug, dentro de uma fase):
## F1 invencivel, F2 +1 vida, F3 recomeca a fase, F4 conclui a fase agora.
## Recebe o Game por injecao (_init).

var _jogo: Node


func _init(jogo: Node) -> void:
	_jogo = jogo


func apertou(code: Key) -> void:
	match code:
		KEY_F1:
			_jogo.debug_invincible = not _jogo.debug_invincible
		KEY_F2:
			_jogo.player_lives = mini(_jogo.max_lives, _jogo.player_lives + 1)
		KEY_F3:
			_jogo.restart_level()
		KEY_F4:
			_concluir_fase()


func _concluir_fase() -> void:
	if _jogo.game_state == "playing":
		_jogo.finish_level()
