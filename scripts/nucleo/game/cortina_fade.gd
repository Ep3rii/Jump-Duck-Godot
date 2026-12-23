class_name CortinaFade
extends ColorRect
## Cortina preta do fade entre cenas (acima de tudo). O alfa vira cortina de blocos 2x2 em
## dither (PixelFx), na cor mais escura da paleta, para o fade continuar pixelado. Com a tela
## fechada mostra o titulo da fase que vai comecar.

## O fade em andamento terminou, ou outro tomou o lugar dele: quem esperava segue.
signal fade_encerrado

const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")

var _titulo: Control  # filho: sem o dither da cortina
var _texto := ""
var _tween: Tween


func _init() -> void:
	color = Color(PixelFx.COR_CORTINA, 0.0)
	material = PixelFx.material_cortina()
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_titulo = Control.new()
	_titulo.name = "Titulo"
	_titulo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_titulo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_titulo.draw.connect(_desenhar_titulo)
	add_child(_titulo)


## Escurece a tela toda em 'segundos' (use com await) e mostra o titulo.
func escurecer(segundos: float, titulo := "") -> void:
	await _animar(1.0, segundos)
	_mostrar(titulo)


func clarear(segundos: float) -> void:
	_mostrar("")
	await _animar(0.0, segundos)


func titulo_na_tela() -> String:
	return _texto


## Um fade novo assume de onde o anterior parou; o anterior nao termina por cima dele.
func _animar(alfa: float, segundos: float) -> void:
	if _tween != null and _tween.is_valid():
		_tween.kill()
		fade_encerrado.emit()  # o Tween morto nunca emite finished
	_tween = create_tween()
	_tween.tween_property(self, "color:a", alfa, segundos)
	_tween.finished.connect(fade_encerrado.emit)
	await fade_encerrado


func _mostrar(titulo: String) -> void:
	_texto = titulo
	_titulo.queue_redraw()


func _desenhar_titulo() -> void:
	if _texto.is_empty():
		return
	var meio := (_titulo.size * 0.5).floor()
	PixelFont.draw_plain(_titulo, meio.x, meio.y, _texto, CoresUi.COL_YELLOW, PixelFont.CENTER)
