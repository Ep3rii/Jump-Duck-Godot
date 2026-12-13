class_name TelaFasesUi
extends RefCounted
## Menu FASES: uma linha por fase com o icone, o numero, o nome, o recorde e as estrelas (as
## fases trancadas ficam apagadas, com o cadeado no lugar do icone). O ultimo botao do layout
## (VOLTAR) e desenhado pelo MenusUi.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")
## Tira de icones de 9x9 (tools/arte/revisao_36_icones_fases.py): quadro i = fase i da lista
## (lista_fases.gd), o ultimo = cadeado.
const ICONES := "ui/icones_fases"
const ICONE_TRANCADA := 10
const MEDALHA := "ui/medalha"  # medalha de tempo (9x9), ao lado dos pontos

var _ci: CanvasItem
var _pincel: PincelUi
var _botao: BotaoUi
var _moldura: MolduraMenuUi
var _progresso: ProgressoSalvo
var _fases: ListaFases


func _init(ci: CanvasItem, pincel: PincelUi, botao: BotaoUi, moldura: MolduraMenuUi,
		progresso: ProgressoSalvo, fases: ListaFases) -> void:
	_ci = ci
	_pincel = pincel
	_botao = botao
	_moldura = moldura
	_progresso = progresso
	_fases = fases


## Desenha o painel e as linhas das fases; devolve a partir de qual botao o laco generico segue.
func desenha(layout: Array, sel: int, now: int) -> int:
	_moldura.painel(30, 2, 290, 178)
	_moldura.titulo(2, "FASES")
	for i in layout.size() - 1:
		var r: Dictionary = layout[i]
		var on := sel == i
		var ty: float = (r["y1"] + r["y2"]) / 2.0
		_botao.desenha(r, on, now)
		if r.has("room"):  # laboratorio (so em debug)
			var cor_teste := CoresUi.COL_YELLOW_DARK if on else CoresUi.COL_HINT
			_pincel.texto_liso(r["x1"] + 10, ty + 1, r["label"] + " (TESTE)", cor_teste, PixelFont.LEFT)
			continue
		var unlocked: bool = _progresso.fase_liberada(r["level"])
		var fg := CoresUi.COL_YELLOW_DARK if on else (Color.WHITE if unlocked else CoresUi.COL_DIM)
		var icone := Rect2(floorf(r["x1"] + 5.0), floorf(ty - 4.0), 9.0, 9.0)
		Sprites.draw_frame(_ci, ICONES, icone, icone_da_fase(r["level"], unlocked))
		_pincel.texto_liso(r["x1"] + 18, ty + 1, "%d. %s" % [i + 1, r["label"]], fg, PixelFont.LEFT)
		var rec: Dictionary = _progresso.best.get(_fases.lista[r["level"]]["id"], {})
		if not rec.is_empty():
			_desenha_recorde(r, ty, on, fg, rec)
	return layout.size() - 1


## Quadro da tira de icones: o da propria fase, ou o cadeado se ela ainda esta trancada.
static func icone_da_fase(indice: int, liberada: bool) -> int:
	return indice if liberada else ICONE_TRANCADA


## Pontos e estrelas pequenas (9x9, estrela_mini) de 11 em 11 px (2 px de folga): cabem dentro
## da linha de 11 px, entre a borda de cima e a de baixo do botao. Na linha selecionada
## (amarela) elas ganham uma plaquinha escura atras: o miolo da estrela cheia e do mesmo amarelo
## e sumiria no fundo.
func _desenha_recorde(r: Dictionary, ty: float, on: bool, fg: Color, rec: Dictionary) -> void:
	_pincel.texto_liso(r["x2"] - 40, ty + 1, str(rec["score"]), fg, PixelFont.RIGHT)
	if rec.get("medalha", false):
		var mx: float = r["x2"] - 40.0 - PixelFont.width(str(rec["score"])) - 12.0
		Sprites.draw_frame(_ci, MEDALHA, Rect2(floorf(mx), floorf(ty - 4.0), 9.0, 9.0))
	if on:
		_pincel.arredondado(r["x2"] - 38.0, ty - 4.0, r["x2"] - 4.0, ty + 4.0, CoresUi.COL_DARK, 1)
	for s in 3:
		_estrela_mini(r["x2"] - 36.0 + s * 11.0, ty - 4.0, s < int(rec["stars"]))


## Estrela pequena com o canto em (x, y), em pixels inteiros.
func _estrela_mini(x: float, y: float, cheia: bool) -> void:
	Sprites.draw_frame(_ci, "estrela_mini", Rect2(floorf(x), floorf(y), 9.0, 9.0), 0 if cheia else 1)
