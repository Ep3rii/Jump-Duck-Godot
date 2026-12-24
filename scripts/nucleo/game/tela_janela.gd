class_name TelaJanela
extends RefCounted
## Janela do jogo: escala inteira da tela de 384x216, modo (tela cheia, sem borda, janela) e
## tamanho. O tamanho novo da janela fica pendente e e aplicado no proximo quadro de fisica
## (aplicar_redimensionamento, chamado pelo Game), depois da troca de modo.

## Tela do jogo: 384x216 pixels do jogo (o mundo visivel), ampliada por um fator INTEIRO
## (Window.CONTENT_SCALE_STRETCH_INTEGER): 3x com faixas pretas em 1280x720, 5x em 1920x1080,
## 6x com faixas em 2560x1440, 10x em 4K. No HUD, nos menus e nas cutscenes cada pixel da arte tem
## sempre o mesmo numero de pixels da tela. Nas fases a camera ainda multiplica por 0,8 (camera.gd,
## pedido do dono): la o pixel so sai inteiro com fator multiplo de 5 (1080p e 4K); nos outros a fase e
## desenhada maior e reduzida com media (MundoNitido).
const TELA := Vector2i(384, 216)
## Os menus foram desenhados numa grade de 320x180: ficam centrados na tela de 384x216.
const UI_DESIGN := Vector2(320, 180)
const UI_OFS := (Vector2(TELA) - UI_DESIGN) / 2.0
## Tamanhos de janela da opcao TAMANHO (indice = resolution_index).
const TAMANHOS: Array[Vector2i] = [Vector2i(1280, 720), Vector2i(1600, 900), Vector2i(1920, 1080)]
const TAMANHO_MINIMO := Vector2i(960, 540)

var pending_resize := false
var pending_window_size := Vector2i(1920, 1080)


## Tela de 'tela' pixels ampliada so por fatores inteiros (ver TELA).
static func configurar_raiz(root: Window, tela: Vector2i) -> void:
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
	root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_KEEP
	root.content_scale_size = tela
	root.content_scale_stretch = Window.CONTENT_SCALE_STRETCH_INTEGER


static func limitar_tamanho_minimo() -> void:
	var screen := DisplayServer.screen_get_size()
	DisplayServer.window_set_min_size(Vector2i(mini(TAMANHO_MINIMO.x, screen.x),
		mini(TAMANHO_MINIMO.y, screen.y)))


## Aplica o modo e o tamanho. Devolve o modo de fato usado (um modo desconhecido vira
## "windowed").
func aplicar(screen_mode: String, resolution_index: int) -> String:
	var tamanho := _tamanho_que_cabe(resolution_index)
	match screen_mode:
		"fullscreen":
			pending_resize = false
			DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, false)
			# Tela cheia "sem borda" do sistema: alt-tab funciona no Windows.
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
			return screen_mode
		"borderless":
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
			DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true)
		_:
			screen_mode = "windowed"
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
			DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, false)
	pending_window_size = tamanho
	pending_resize = true
	return screen_mode


## Muda o tamanho pedido pelo ultimo aplicar() e centraliza a janela no monitor.
func aplicar_redimensionamento() -> void:
	if not pending_resize:
		return
	DisplayServer.window_set_size(pending_window_size)
	var screen := DisplayServer.screen_get_size()
	DisplayServer.window_set_position(Vector2i(
		maxi(0, floori((screen.x - pending_window_size.x) / 2.0)),
		maxi(0, floori((screen.y - pending_window_size.y) / 2.0))))
	pending_resize = false


## Tamanho escolhido, reduzido (na mesma proporcao) se o monitor for menor que ele. Indice fora
## da lista: o maior tamanho.
static func _tamanho_que_cabe(resolution_index: int) -> Vector2i:
	var valido := resolution_index >= 0 and resolution_index < TAMANHOS.size()
	var tamanho: Vector2i = TAMANHOS[resolution_index] if valido else TAMANHOS[-1]
	var screen := DisplayServer.screen_get_size()
	var display_scale := minf(1.0, minf(float(screen.x) / tamanho.x, float(screen.y) / tamanho.y))
	return Vector2i(floori(tamanho.x * display_scale), floori(tamanho.y * display_scale))


## Camada de CanvasLayer nova (menus, toque, fade) pendurada em 'pai'.
static func nova_camada(pai: Node, camada: int) -> CanvasLayer:
	var layer := CanvasLayer.new()
	layer.layer = camada
	pai.add_child(layer)
	return layer
