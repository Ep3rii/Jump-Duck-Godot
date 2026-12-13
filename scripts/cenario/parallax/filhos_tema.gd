extends RefCounted
## Filhos do Parallax que desenham outro tema por cima do principal, com o mesmo script dele:
## - "TemaSeguinte": a paisagem da proxima fase, em quadriculado (PixelFx.material_dither),
##   invisivel ate a transicao comecar;
## - "RecorteAnterior" com "TemaAnterior" dentro: o recorte so desenha o retangulo da tela a
##   esquerda da fachada e corta o filho (clip_children), entao cada pixel a esquerda da fachada
##   e do lado de fora e a direita e do lado de dentro, sem quadriculado nem fade.

const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")
const TemasParallax := preload("res://scripts/cenario/parallax/temas_parallax.gd")


static func criar_tema_seguinte(script_parallax: GDScript, tema: int) -> Node2D:
	var filho := _filho_do_tema(script_parallax, tema, "TemaSeguinte")
	filho.set("_eh_seguinte", true)
	filho.material = PixelFx.material_dither()
	filho.modulate.a = 0.0
	filho.visible = false
	return filho


## O recorte, com o filho "TemaAnterior" ja dentro dele.
static func criar_recorte_anterior(script_parallax: GDScript, tema: int, fachada_x: float) -> Node2D:
	var recorte: Node2D = script_parallax.new()
	recorte.set("_eh_recorte", true)
	recorte.set("_fachada_x", fachada_x)
	recorte.name = "RecorteAnterior"
	recorte.clip_children = CanvasItem.CLIP_CHILDREN_ONLY
	var anterior := _filho_do_tema(script_parallax, tema, "TemaAnterior")
	anterior.set("_eh_anterior", true)
	anterior.set("_fachada_x", fachada_x)
	recorte.add_child(anterior)
	return recorte


## Filho que desenha o tema (TEMAS) com o script do Parallax.
static func _filho_do_tema(script_parallax: GDScript, tema: int, nome: String) -> Node2D:
	var t: Dictionary = TemasParallax.TEMAS[tema]
	var filho: Node2D = script_parallax.new()
	filho.name = nome
	filho.set("cenario", t["cenario"])
	filho.set("hora", t["hora"])
	filho.set("mostrar_torre", t["torre"])
	filho.set("torre_distancia", t["dist"])
	filho.set("andar", t["andar"])
	filho.set("mostrar_celeiro", false)
	filho.set("_pecas", TemasParallax.pecas_do_tema(tema))
	if t.has("luz"):
		filho.set("_luz_tema", t["luz"])
	return filho
