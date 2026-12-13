extends RefCounted
## Filhos do Parallax que desenham outro tema por cima do principal, com o mesmo script dele:
## - "TemaSeguinte": a paisagem da proxima fase, em quadriculado (PixelFx.material_dither),
##   invisivel ate a transicao comecar;
## - "RecorteAnterior" com "TemaAnterior" dentro: o recorte so desenha o retangulo da tela a
##   esquerda da fachada e corta o filho (clip_children), entao cada pixel a esquerda da fachada
##   e do lado de fora e a direita e do lado de dentro, sem quadriculado nem fade.

const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")
const TemasParallax := preload("res://scripts/cenario/parallax/temas_parallax.gd")


static func criar_tema_seguinte(tema: int) -> ParallaxFase:
	var filho := _filho_do_tema(tema, "TemaSeguinte", "seguinte", -1.0)
	filho.material = PixelFx.material_dither()
	filho.modulate.a = 0.0
	filho.visible = false
	return filho


## O recorte, com o filho "TemaAnterior" ja dentro dele.
static func criar_recorte_anterior(tema: int, fachada_x: float) -> ParallaxFase:
	var recorte := ParallaxFase.new()
	recorte.preparar_filho("recorte", [], Color(0, 0, 0, 0), fachada_x)
	recorte.name = "RecorteAnterior"
	recorte.clip_children = CanvasItem.CLIP_CHILDREN_ONLY
	recorte.add_child(_filho_do_tema(tema, "TemaAnterior", "anterior", fachada_x))
	return recorte


## Filho que desenha o tema (TemasParallax.TEMAS) com o script do Parallax.
static func _filho_do_tema(tema: int, nome: String, papel: String, fachada_x: float) -> ParallaxFase:
	var t: Dictionary = TemasParallax.TEMAS[tema]
	var filho := ParallaxFase.new()
	filho.name = nome
	filho.cenario = t["cenario"]
	filho.hora = t["hora"]
	filho.mostrar_torre = t["torre"]
	filho.torre_distancia = t["dist"]
	filho.andar = t["andar"]
	filho.mostrar_celeiro = false
	filho.preparar_filho(papel, TemasParallax.pecas_do_tema(tema), t.get("luz", Color(0, 0, 0, 0)), fachada_x)
	return filho
