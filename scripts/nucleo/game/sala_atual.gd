class_name SalaAtual
extends RefCounted
## Sala (cena) atual e a vista da camera nela. Modulo do autoload Game (Game.sala): menu.gd e
## level.gd preenchem o tamanho da sala; camera.gd, a arena do chefe e o jogador mexem na vista.

var room: String = "menu"
var room_width: int = 320
var room_height: int = 180
var cam_pos: Vector2 = Vector2.ZERO  # canto superior esquerdo da "view" (camera.gd)
var view_size: Vector2 = Vector2(TelaJanela.TELA)  # area do mundo que a tela mostra
## Px a mais que a camera mostra acima (<0) ou abaixo (>0) com o pato olhando (player.gd).
var camera_olhar: float = 0.0
var camera_offset_y: float = -50.0  # Level.camera_offset_y da fase atual
## Retangulo da sala que a camera pode mostrar (vazio = a sala toda). A arena do chefe
## (arena_chefe.gd) prende a camera nele: nada fora dele aparece, em x e em y.
var camera_limit: Rect2 = Rect2()
## Quadros da transicao suave quando camera_limit volta a ficar vazio (camera.gd le e zera).
## 0 = usa o padrao da camera (camera.gd SOLTAR_QUADROS).
var camera_soltar_quadros: int = 0
## Quadros do deslize suave quando camera_limit liga (arena fechando; camera.gd le e zera).
## 0 = usa o padrao da camera (camera.gd FECHAR_QUADROS).
var camera_fechar_quadros: int = 0
## Arena de chefe fechada agora (arena_chefe.gd), ou null.
var arena_chefe: Node = null
## Tremor da camera nas pancadas dos chefes (camera.gd soma).
var tremor := TremorCamera.new()


## Comeco de uma fase: camera solta, sem olhar para cima/baixo e sem arena fechada.
func zerar_camera() -> void:
	camera_limit = Rect2()
	camera_olhar = 0.0
	camera_soltar_quadros = 0
	camera_fechar_quadros = 0
	arena_chefe = null
	tremor.parar()
