class_name FakeSolido
extends Node
## Solido de teste que ocupa tudo em volta (contrato do grupo "solid": get_rect()).


func get_rect() -> Rect2:
	return Rect2(-10000.0, -10000.0, 40000.0, 40000.0)
