class_name CortinaFade
extends ColorRect
## Cortina preta do fade entre cenas (acima de tudo). O alfa vira cortina de blocos 2x2 em
## dither (PixelFx), na cor mais escura da paleta, para o fade continuar pixelado.

const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")


func _init() -> void:
	color = Color(PixelFx.COR_CORTINA, 0.0)
	material = PixelFx.material_cortina()
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


## Escurece a tela toda em 'segundos' (use com await).
func escurecer(segundos: float) -> void:
	var tw := create_tween()
	tw.tween_property(self, "color:a", 1.0, segundos)
	await tw.finished


func clarear(segundos: float) -> void:
	create_tween().tween_property(self, "color:a", 0.0, segundos)
