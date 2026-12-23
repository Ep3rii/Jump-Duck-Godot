class_name SaidaJogo
extends RefCounted
## Fecha o jogo com o som ja parado. O AudioServer so solta um som alguns blocos de audio depois do
## stop(): fechar na hora deixa a musica em uso, e o Godot registra um recurso vazado.

const ESPERA_DO_SOM_S := 0.1

var _arvore: Callable  # () -> SceneTree
var _silenciar: Callable
var _fechar: Callable
var _saindo := false


func _init(arvore: Callable, silenciar: Callable, fechar: Callable) -> void:
	_arvore = arvore
	_silenciar = silenciar
	_fechar = fechar


func sair() -> void:
	if _saindo:
		return
	_saindo = true
	_silenciar.call()
	await _arvore.call().create_timer(ESPERA_DO_SOM_S, true, false, true).timeout
	_fechar.call()
