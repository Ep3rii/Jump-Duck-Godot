class_name AlcanceDaAgua
extends RefCounted
## O que a agua subindo encontra (agua_poco.gd): as aves vao embora, as tochas apagam, as bicas passam a
## cair na superficie nova e o ponto de volta do pato, se ficou no fundo, sobe com ela. Sem isso quem perdesse um coracao na cheia reapareceria
## preso debaixo de um andar inteiro de agua.

const Particulas := preload("res://scripts/cenario/particulas.gd")
const Solids := preload("res://scripts/nucleo/solids.gd")

const CORPO_DO_PATO := Vector2(15.0, 16.0)
const PASSO := 16.0

var _arvore: SceneTree
var _partida: Partida
var _volta_entre: Vector2


func _init(arvore: SceneTree, partida: Partida, volta_entre: Vector2) -> void:
	_arvore = arvore
	_partida = partida
	_volta_entre = volta_entre


func cobrir_ate(superficie: float) -> void:
	for ave: Enemy in _arvore.get_nodes_in_group("ave"):
		if ave.global_position.y > superficie and not ave.derrotado:
			Particulas.emit(_arvore, "pena", ave.global_position, 6)
			ave.queue_free()
	for luz in _arvore.get_nodes_in_group("luz"):
		if luz is Decoracao and luz.global_position.y > superficie:
			(luz as Decoracao).apagar()
	for bica in _arvore.get_nodes_in_group("bica"):
		bica.superficie = superficie
	if _partida.has_checkpoint and _partida.checkpoint_pos.y > superficie:
		_partida.checkpoint_pos = _lugar_para_boiar(superficie)


## O lugar livre na superficie mais perto do meio do poco.
func _lugar_para_boiar(superficie: float) -> Vector2:
	var solidos := Solids.snapshot(_arvore)
	var pe := superficie + NadoPato.FLOAT_DEPTH
	var meio := (_volta_entre.x + _volta_entre.y) * 0.5
	var distancia := 0.0
	while distancia <= _volta_entre.y - meio:
		for x: float in [meio - distancia, meio + distancia]:
			var corpo := Rect2(x - CORPO_DO_PATO.x * 0.5, pe - CORPO_DO_PATO.y, CORPO_DO_PATO.x, CORPO_DO_PATO.y)
			if not Solids.hits(solidos, corpo):
				return Vector2(x, pe)
		distancia += PASSO
	return Vector2(meio, pe)
