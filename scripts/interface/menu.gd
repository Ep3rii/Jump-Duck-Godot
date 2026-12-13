extends Node2D
## Sala "menu": desde o pedido de 2026-12-13 o menu e o MAPA DA AVENTURA, desenhado pela
## interface (MapaAventuraUi, no autoload Game) na grade de 320x180. Esta cena so prende a
## camera e pinta a moldura escura em volta da grade (a tela tem 384x216, TelaJanela.TELA).

## A camera mostra a sala de 320x180 centrada na tela de 384x216.
const CAM_POS := Vector2(-32, -18)
const COR_MOLDURA := Color("181425")  # Endesga 32, o tom mais escuro


func _enter_tree() -> void:
	Game.leave_level()
	Game.sala.room = "menu"
	Game.sala.room_width = 320
	Game.sala.room_height = 180
	Game.sala.cam_pos = CAM_POS
	Game.sala.view_size = Vector2(TelaJanela.TELA)
	Game.sala.camera_offset_y = -50.0


func _ready() -> void:
	var cam := Camera2D.new()
	cam.name = "Camera"
	cam.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT
	cam.position = CAM_POS
	add_child(cam)
	cam.make_current()
	var parallax := get_node_or_null("Parallax")
	if parallax != null:
		parallax.queue_free()  # o mapa cobre a grade; em volta, so a moldura escura
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(CAM_POS, Vector2(TelaJanela.TELA)), COR_MOLDURA)
