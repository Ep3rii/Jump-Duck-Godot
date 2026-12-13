class_name SonsCutscene
extends RefCounted
## Efeitos sonoros do roteiro de uma cutscene: cada linha [segundo, som] da tabela toca uma vez,
## no primeiro quadro em que o relogio passa daquele segundo.

const SEGUNDO := 0
const SOM := 1

var _tabela: Array
var _tocar_som: Callable
var _tocados: Dictionary = {}  # indice da linha -> true


## tabela: [[segundo: float, som: String], ...]. tocar_som: (nome: String) -> void.
func _init(tabela: Array, tocar_som: Callable) -> void:
	_tabela = tabela
	_tocar_som = tocar_som


## Marca como ja tocados, sem tocar, os sons antes de t: ao avancar para a proxima fala os
## efeitos do trecho saltado nao saem todos juntos no mesmo quadro.
func calar_ate(t: float) -> void:
	for i in _tabela.size():
		if t >= float(_tabela[i][SEGUNDO]):
			_tocados[i] = true


func tocar_ate(t: float) -> void:
	for i in _tabela.size():
		if t < float(_tabela[i][SEGUNDO]) or _tocados.has(i):
			continue
		_tocados[i] = true
		_tocar_som.call(String(_tabela[i][SOM]))
