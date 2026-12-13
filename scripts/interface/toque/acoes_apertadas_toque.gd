class_name AcoesApertadasToque
extends RefCounted
## Acoes do InputMap que os controles de toque seguram apertadas (Input.action_press): o jogo
## nao sabe se vieram do teclado, do controle ou do toque.

var _apertadas: Dictionary = {}  # acao -> true


func apertar(acao: String) -> void:
	_apertadas[acao] = true
	Input.action_press(acao)


func soltar(acao: String) -> void:
	_apertadas.erase(acao)
	Input.action_release(acao)


func soltar_todas() -> void:
	for acao: String in _apertadas.keys():
		soltar(acao)


func esta_apertada(acao: String) -> bool:
	return _apertadas.has(acao)


func alguma_apertada(acoes: Array[String]) -> bool:
	for acao: String in acoes:
		if _apertadas.has(acao):
			return true
	return false


## Solta o que os dedos nao querem mais e aperta o que passaram a querer.
func sincronizar(desejadas: Dictionary) -> void:
	for acao: String in _apertadas.keys():
		if not desejadas.has(acao):
			soltar(acao)
	for acao: String in desejadas:
		if not _apertadas.has(acao):
			apertar(acao)
