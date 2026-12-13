class_name PalcoCutscene
extends RefCounted
## Montagem comum das cutscenes (cutscene_inicial.gd e cutscene.gd): a camera parada, a camada de
## cima (textos, coracoes e o "!") e o pedido de pular com ENTER / ESPACO / ESC.

const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")
## A tecla que abriu a cena (ENTER no menu) nao pode pula-la logo no primeiro quadro.
const PULAR_DEPOIS_DE := 0.5


## Camera parada com o canto de cima/esquerda em 'canto' (px do mundo).
static func criar_camera(pai: Node, canto: Vector2) -> Camera2D:
	var cam := Camera2D.new()
	cam.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT
	cam.position = canto
	pai.add_child(cam)
	cam.make_current()
	return cam


## Camada de cima, desenhada por 'ao_desenhar'. O que desbota nela vira quadriculado (dither de
## Bayer), nunca alfa continuo.
static func criar_camada_de_cima(pai: Node, z: int, ao_desenhar: Callable) -> Node2D:
	var camada := Node2D.new()
	camada.z_index = z
	camada.material = PixelFx.material_dither()
	camada.draw.connect(ao_desenhar)
	pai.add_child(camada)
	return camada


## O jogador pediu para pular a cena (depois de PULAR_DEPOIS_DE s).
static func pediu_pular(t: float) -> bool:
	if t <= PULAR_DEPOIS_DE:
		return false
	return Input.is_action_just_pressed("confirm") or Input.is_action_just_pressed("pause") \
		or Input.is_action_just_pressed("jump")
