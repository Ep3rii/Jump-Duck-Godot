class_name PalcoCutscene
extends RefCounted
## Montagem comum das cutscenes (cutscene_inicial.gd e cutscene.gd): a camera parada, a camada de
## cima (textos, coracoes e o "!") e o pedido de avancar para a proxima fala com ESPACO.

const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")
## A tecla que abriu a cena nao pode avancar a primeira fala logo no primeiro quadro.
const AVANCAR_DEPOIS_DE := 0.5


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


## O jogador pediu a proxima fala (depois de AVANCAR_DEPOIS_DE s). Decisao do dono: so a tecla
## de pular (ESPACO) avanca, fala a fala; ENTER e ESC nao pulam a cena inteira.
static func pediu_avancar(t: float) -> bool:
	if t <= AVANCAR_DEPOIS_DE:
		return false
	return Input.is_action_just_pressed("jump")
