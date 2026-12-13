class_name DedosToque
extends RefCounted
## Dedos na tela: em que zona cada um comecou e onde esta agora. O dedo fica na zona onde
## comecou mesmo que escorregue para fora dela (LayoutToque decide o que ele aperta).

var _dedos: Dictionary = {}  # indice do dedo -> {"zona": String, "pos": Vector2}


## Dedo novo em 'pos': guarda se caiu num controle. false = fora dos controles (ignorado).
func tocar(indice: int, pos: Vector2) -> bool:
	var zona := LayoutToque.zona_em(pos)
	if zona.is_empty():
		return false
	_dedos[indice] = {"zona": zona, "pos": pos}
	return true


func levantar(indice: int) -> void:
	_dedos.erase(indice)


## Dedo arrastado; so conta se ele comecou num controle.
func arrastar(indice: int, pos: Vector2) -> void:
	if _dedos.has(indice):
		_dedos[indice]["pos"] = pos


func limpar() -> void:
	_dedos.clear()


func vazio() -> bool:
	return _dedos.is_empty()


## Acoes que os dedos na tela querem apertadas agora.
func acoes_desejadas() -> Dictionary:
	var acoes := {}
	for indice: int in _dedos:
		var dedo: Dictionary = _dedos[indice]
		LayoutToque.marca_acoes_do_dedo(dedo["zona"], dedo["pos"], acoes)
	return acoes
