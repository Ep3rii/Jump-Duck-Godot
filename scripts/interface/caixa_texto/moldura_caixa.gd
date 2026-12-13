class_name MolduraCaixa
extends RefCounted
## Moldura das caixas de texto em pixel art: madeira na fazenda/brejo, pedra na torre. Caixa,
## aba do nome e bico do balao.
##
## Arte: tools/arte/revisao_17_caixa.py -> assets/sprites/arte/ui/caixa_texto.png (9-slice
## ladrilhado: cantos 1:1, bordas e miolo repetidos). Sem a arte gravada, tudo e desenhado em
## codigo (reserva).

const PixelFont := preload("res://scripts/interface/pixel_font.gd")
const Sprites := preload("res://scripts/nucleo/sprites.gd")

const MADEIRA := 0
const PEDRA := 1

const ARTE := "ui/caixa_texto"
## peca -> [x, y, largura, altura, margem esq, cima, dir, baixo] em caixa_texto.png
## (a tabela PECAS de tools/arte/revisao_17_caixa.py). As margens de baixo/direita incluem a
## sombra de 1 px.
const PECAS: Dictionary = {
	"caixa_madeira": [0, 0, 25, 25, 6, 6, 7, 7],
	"caixa_pedra": [25, 0, 25, 25, 6, 6, 7, 7],
	"aba_madeira": [50, 0, 13, 13, 4, 4, 5, 5],
	"aba_pedra": [75, 0, 13, 13, 4, 4, 5, 5],
	"bico_madeira": [100, 0, 8, 5, 0, 0, 0, 0],
	"bico_pedra": [125, 0, 8, 5, 0, 0, 0, 0],
}
## Cores da reserva (sem a arte): [contorno, moldura, miolo] por tema.
const RESERVA: Array = [
	[Color("#3e2731"), Color("#b86f50"), Color("#3e2731")],
	[Color("#181425"), Color("#8b9bb4"), Color("#262b44")],
]
const COR_SOMBRA := Color("#181425")


## Tema da caixa na cena atual: pedra dentro da torre (Parallax.cenario = 1), madeira no resto.
static func tema_da_cena(tree: SceneTree) -> int:
	if tree == null or tree.current_scene == null:
		return MADEIRA
	var par := tree.current_scene.get_node_or_null("Parallax")
	if par != null and "cenario" in par and int(par.get("cenario")) == 1:
		return PEDRA
	return MADEIRA


static func _tem_arte() -> bool:
	return Sprites.has_art(ARTE)


static func _cores_reserva(tema: int) -> Array:
	return RESERVA[clampi(tema, 0, 1)]


## 9-slice LADRILHADO da peca 'peca' em (x, y, w, h): cantos 1:1, bordas e miolo repetidos (as
## emendas da arte tem periodo 6, entao repetir nao mostra costura). Pixels inteiros sempre.
static func _nove(ci: CanvasItem, peca: String, x: float, y: float, w: float, h: float,
		mod: Color) -> void:
	var cortes := NoveFatias.cortar(PECAS[peca], x, y, w, h)
	var tex := Sprites.art(ARTE)
	for celula in 9:  # linha a linha, da esquerda para a direita
		var i := celula % 3
		var j := floori(celula / 3.0)
		var tw: float = cortes.origem_x[i + 1] - cortes.origem_x[i]
		var th: float = cortes.origem_y[j + 1] - cortes.origem_y[j]
		if tw <= 0.0 or th <= 0.0:
			continue
		var origem := Rect2(cortes.origem_x[i], cortes.origem_y[j], tw, th)
		var destino := Rect2(cortes.destino_x[i], cortes.destino_y[j],
			cortes.destino_x[i + 1] - cortes.destino_x[i], cortes.destino_y[j + 1] - cortes.destino_y[j])
		_ladrilha(ci, tex, origem, destino, mod)


## Repete a fatia 'origem' ate cobrir 'destino' (a ultima copia de cada lado sai cortada).
static func _ladrilha(ci: CanvasItem, tex: Texture2D, origem: Rect2, destino: Rect2,
		mod: Color) -> void:
	var yy := destino.position.y
	while yy < destino.end.y:
		var hh := minf(origem.size.y, destino.end.y - yy)
		var xx := destino.position.x
		while xx < destino.end.x:
			var ww := minf(origem.size.x, destino.end.x - xx)
			ci.draw_texture_rect_region(tex, Rect2(xx, yy, ww, hh),
				Rect2(origem.position.x, origem.position.y, ww, hh), mod)
			xx += origem.size.x
		yy += origem.size.y


## Caixa (moldura + miolo) ocupando 'r' (a sombra de 1 px fica dentro de r, embaixo/direita).
static func desenha_caixa(ci: CanvasItem, r: Rect2, tema: int, alfa := 1.0) -> void:
	if _tem_arte():
		_nove(ci, "caixa_pedra" if tema == PEDRA else "caixa_madeira",
			r.position.x, r.position.y, r.size.x, r.size.y, Color(1, 1, 1, alfa))
		return
	var c := _cores_reserva(tema)
	var x := floorf(r.position.x)
	var y := floorf(r.position.y)
	var w := floorf(r.size.x) - 1.0
	var h := floorf(r.size.y) - 1.0
	ci.draw_rect(Rect2(x + 1, y + 1, w, h), Color(COR_SOMBRA, alfa))
	ci.draw_rect(Rect2(x, y, w, h), Color(c[0], alfa))
	ci.draw_rect(Rect2(x + 1, y + 1, w - 2, h - 2), Color(c[1], alfa))
	ci.draw_rect(Rect2(x + 4, y + 4, w - 8, h - 8), Color(c[2], alfa))


## Aba com o nome de quem fala, com o canto de cima/esquerda em (x, y): 15 px de altura (com a
## sombra); ponha 10 px acima da caixa para ela cobrir so a moldura de cima. Devolve a altura.
static func desenha_aba(ci: CanvasItem, x: float, y: float, nome: String, tema: int,
		alfa := 1.0) -> float:
	var w := TextoCaixa.largura(nome) + 9.0
	var h := 15.0
	if _tem_arte():
		_nove(ci, "aba_pedra" if tema == PEDRA else "aba_madeira", x, y, w, h, Color(1, 1, 1, alfa))
	else:
		var c := _cores_reserva(tema)
		ci.draw_rect(Rect2(floorf(x), floorf(y), w - 1.0, h - 1.0), Color(c[0], alfa))
		ci.draw_rect(Rect2(floorf(x) + 1, floorf(y) + 1, w - 3.0, h - 3.0), Color(c[2], alfa))
	var cor := Color(TextoCaixa.COR_NOME, alfa)
	if FontePequena.existe():
		FontePequena.desenha(ci, floorf(x) + 4.0, floorf(y) + 8.0, nome, cor)
	else:
		PixelFont.draw_plain(ci, floorf(x) + 4.0, floorf(y) + 8.0, nome, cor)
	return h


## Bico do balao (ponta para baixo) com o canto de cima/esquerda em (x, y): 7x4 + sombra.
static func desenha_bico(ci: CanvasItem, x: float, y: float, tema: int, alfa := 1.0) -> void:
	if _tem_arte():
		var p: Array = PECAS["bico_pedra" if tema == PEDRA else "bico_madeira"]
		ci.draw_texture_rect_region(Sprites.art(ARTE), Rect2(floorf(x), floorf(y), p[2], p[3]),
			Rect2(p[0], p[1], p[2], p[3]), Color(1, 1, 1, alfa))
		return
	var c := _cores_reserva(tema)
	for i in 4:
		ci.draw_rect(Rect2(floorf(x) + i, floorf(y) + i, 7 - i * 2, 1), Color(c[0], alfa))
