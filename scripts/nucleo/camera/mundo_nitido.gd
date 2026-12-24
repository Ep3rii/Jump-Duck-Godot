class_name MundoNitido
extends Node
## Mundo da fase sem flicar em qualquer janela. Com o zoom de 0,8, um pixel do mundo vale 4 px em 1080p,
## mas 2,4 em 1280x720: la cada coluna da arte sai com 2 ou 3 px, e o formato do pato e da plataforma mudava
## a cada passo (o dono viu em 2026-12-24). Quando a conta nao e inteira, a fase e desenhada numa imagem a
## parte com pixels inteiros e reduzida, com media, para o tamanho da janela. Em 1080p nada disso liga.
## Placar e menus continuam desenhados direto na janela.

const FORA_DA_VISTA := Vector2(-1.0e6, -1.0e6)
## Camadas que fazem parte da fase (pelicula de luz, balao das placas): quem as cria poe neste grupo.
const GRUPO_CAMADA_DO_MUNDO := &"camada_do_mundo"
const CAMADA := 1  # acima do mundo (0), abaixo do placar (10)
## Media de quatro pontos dentro de cada pixel da janela.
const SHADER_REDUZ := """
shader_type canvas_item;
render_mode unshaded;

uniform vec2 sobra = vec2(0.0);

void fragment() {
	vec2 uv = UV + sobra;
	vec2 passo = vec2(dFdx(UV.x), dFdy(UV.y)) * 0.25;
	COLOR = 0.25 * (texture(TEXTURE, uv + passo) + texture(TEXTURE, uv - passo)
		+ texture(TEXTURE, uv + passo * vec2(1.0, -1.0)) + texture(TEXTURE, uv + passo * vec2(-1.0, 1.0)));
	COLOR.a = 1.0;
}
"""

var _tela: Vector2i  # pixels do jogo
var _zoom: float
var _desenho := 0.0  # px da imagem a parte por pixel do mundo (0 = desligada)
var _imagem: SubViewport
var _camada: CanvasLayer
var _reduz: ShaderMaterial


func _init(tela: Vector2i, zoom: float) -> void:
	_tela = tela
	_zoom = zoom
	process_mode = Node.PROCESS_MODE_ALWAYS  # a janela pode mudar de tamanho com o jogo pausado


## Px por pixel do mundo em que a fase deve ser desenhada: os da janela, se forem inteiros; senao, o numero
## par logo acima (par: as plataformas andam de meio em meio pixel).
static func px_do_desenho(px_na_janela: float) -> float:
	if is_equal_approx(px_na_janela, roundf(px_na_janela)):
		return px_na_janela
	return ceilf(px_na_janela * 0.5) * 2.0


func ligado() -> bool:
	return _imagem != null


## A grade em que a camera tem de parar.
func px_por_mundo() -> float:
	return px_do_desenho(_px_na_janela())


## canto: onde a camera parou, ja encaixado na grade. exato: onde ela queria estar. O que o encaixe cortou
## volta ao mostrar a imagem: sem isso a camera e a plataforma, cada uma arredondada na sua vez, tremiam
## ate 1 px da janela uma contra a outra.
func enquadrar(canto: Vector2, exato: Vector2) -> void:
	if not ligado():
		return
	_imagem.canvas_transform = Transform2D(0.0, Vector2(_zoom, _zoom), 0.0, -canto * _zoom)
	_reduz.set_shader_parameter("sobra", sobra_do_encaixe(canto, exato, px_por_mundo()) * _zoom / Vector2(_tela))


## O que o encaixe cortou (px do mundo), sempre menor que um passo da grade.
static func sobra_do_encaixe(canto: Vector2, exato: Vector2, grade: float) -> Vector2:
	return (exato - canto).clamp(Vector2.ZERO, Vector2.ONE / grade)


func _process(_delta: float) -> void:
	conferir()


## Liga, desliga ou refaz a imagem conforme o tamanho da janela.
func conferir() -> void:
	var na_janela := _px_na_janela()
	var desenho := px_do_desenho(na_janela)
	if desenho == na_janela:
		_desligar()
		return
	if not ligado():
		_ligar()
	if desenho != _desenho:
		_desenho = desenho
		_imagem.size = Vector2i((Vector2(_tela) * desenho / _zoom).round())
	for camada: CanvasLayer in get_tree().get_nodes_in_group(GRUPO_CAMADA_DO_MUNDO):
		_levar_a_camada(camada)


func _px_na_janela() -> float:
	return get_viewport().get_final_transform().get_scale().x * _zoom


func _ligar() -> void:
	var janela := get_viewport()
	_imagem = SubViewport.new()
	_imagem.name = "Imagem"
	_imagem.world_2d = janela.find_world_2d()
	_imagem.size_2d_override = _tela
	_imagem.size_2d_override_stretch = true
	_imagem.disable_3d = true
	_imagem.gui_disable_input = true
	_imagem.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	_imagem.snap_2d_vertices_to_pixel = true
	_imagem.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_imagem)
	_imagem.canvas_transform = janela.canvas_transform
	add_child(_nova_camada(_imagem.get_texture()))
	_imagem.tree_exiting.connect(_desligar)  # no _exit_tree daqui a imagem ja teria saido, e as camadas ficariam nela
	RenderingServer.frame_pre_draw.connect(_tirar_o_mundo_da_janela)


func _nova_camada(textura: Texture2D) -> CanvasLayer:
	_camada = CanvasLayer.new()
	_camada.layer = CAMADA
	var quadro := TextureRect.new()
	quadro.texture = textura
	quadro.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	quadro.size = _tela
	quadro.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	quadro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var shader := Shader.new()
	shader.code = SHADER_REDUZ
	_reduz = ShaderMaterial.new()
	_reduz.shader = shader
	quadro.material = _reduz
	_camada.add_child(quadro)
	return _camada


func _desligar() -> void:
	if not ligado():
		return
	var janela := get_viewport()
	for camada: CanvasLayer in get_tree().get_nodes_in_group(GRUPO_CAMADA_DO_MUNDO):
		_devolver_a_camada(camada)
	_imagem.tree_exiting.disconnect(_desligar)
	_imagem.queue_free()
	_camada.queue_free()
	_imagem = null
	_camada = null
	_reduz = null
	_desenho = 0.0
	RenderingServer.frame_pre_draw.disconnect(_tirar_o_mundo_da_janela)
	_por_o_mundo_da_janela_em(janela.canvas_transform)


## O mundo ja vem na imagem: por baixo dela a janela o desenharia de novo. Longe da vista, nada dele e
## desenhado (tirar a camada dele da janela faz o Godot reclamar a cada movimento da camera). So na hora de
## desenhar, porque a camera repoe o lugar certo a cada quadro.
func _tirar_o_mundo_da_janela() -> void:
	_por_o_mundo_da_janela_em(Transform2D(0.0, FORA_DA_VISTA))


func _por_o_mundo_da_janela_em(lugar: Transform2D) -> void:
	var janela := get_viewport()
	RenderingServer.viewport_set_canvas_transform(janela.get_viewport_rid(), janela.find_world_2d().canvas, lugar)


## A pelicula de luz escurece o mundo e o balao das placas segue a camera: vao para a imagem junto com ele.
## Na janela, com o mundo fora da vista, o balao sumiria.
func _levar_a_camada(camada: CanvasLayer) -> void:
	if camada.custom_viewport == _imagem:
		return
	camada.custom_viewport = _imagem
	# o Godot exige que ela saia da fase na mesma tela em que entrou
	camada.tree_exiting.connect(_devolver_a_camada.bind(camada), CONNECT_ONE_SHOT)


func _devolver_a_camada(camada: CanvasLayer) -> void:
	if camada.custom_viewport != _imagem:
		return
	camada.custom_viewport = get_viewport()
	if camada.tree_exiting.is_connected(_devolver_a_camada):
		camada.tree_exiting.disconnect(_devolver_a_camada)
