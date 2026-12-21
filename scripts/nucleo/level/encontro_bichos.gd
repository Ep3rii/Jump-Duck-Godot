class_name EncontroBichos
extends Node
## Anota no ALBUM DO PATO os bichos de que o pato chega perto (posto pelo level.gd em cada fase).
## Recebe por injecao como achar os nos do grupo e onde anotar.

const DISTANCIA := 96.0
const A_CADA_QUADROS := 20
const GRUPOS: Array[StringName] = [&"falante", &"enemy"]

var _registrar: Callable  # (id: String) -> void
var _quadro := 0


func _init(registrar: Callable) -> void:
	name = "EncontroBichos"
	_registrar = registrar


func _physics_process(_delta: float) -> void:
	_quadro += 1
	if _quadro % A_CADA_QUADROS != 0:
		return
	var pato := get_tree().get_first_node_in_group("player") as Player
	if pato == null:
		return
	for grupo in GRUPOS:
		_anotar_os_de_perto(pato.global_position, get_tree().get_nodes_in_group(grupo))


func _anotar_os_de_perto(centro: Vector2, bichos: Array[Node]) -> void:
	for no: Node in bichos:
		var id := BichosAlbum.id_do_no(no)
		if not id.is_empty() and (no as Node2D).global_position.distance_to(centro) <= DISTANCIA:
			_registrar.call(id)
