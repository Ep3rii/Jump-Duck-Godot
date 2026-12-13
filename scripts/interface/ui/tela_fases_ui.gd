class_name TelaFasesUi
extends RefCounted
## Menu FASES no MAPA DA AVENTURA (pedido 2026-12-13): cada fase e um marco do mapa
## (MapaAventuraUi); a escolhida ganha o anel e o pato anda ate ela pela trilha. Na faixa de
## baixo, a legenda da fase escolhida: icone, numero e nome, e o recorde (pontos, medalha de
## tempo e estrelas) ou BLOQUEADA. O laboratorio (debug) e o VOLTAR sao botoes comuns,
## desenhados pelo MenusUi.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")
## Tira de icones de 9x9 (tools/arte/revisao_36_icones_fases.py): quadro i = fase i da lista
## (lista_fases.gd), o ultimo = cadeado.
const ICONES := "ui/icones_fases"
const ICONE_TRANCADA := 10
const MEDALHA := "ui/medalha"  # medalha de tempo (9x9), ao lado dos pontos
## Legenda da fase escolhida, na faixa de baixo do mapa (o mapa deixa y 150..180 so de papel).
const LEGENDA := Rect2(6, 152, 186, 24)

var _ci: CanvasItem
var _pincel: PincelUi
var _botao: BotaoUi
var _progresso: ProgressoSalvo
var _fases: ListaFases
var _mapa: MapaAventuraUi
var _ultima := 0  # ultima fase escolhida (o pato fica nela quando o VOLTAR esta selecionado)


func _init(ci: CanvasItem, pincel: PincelUi, botao: BotaoUi, progresso: ProgressoSalvo,
		fases: ListaFases, mapa: MapaAventuraUi) -> void:
	_ci = ci
	_pincel = pincel
	_botao = botao
	_progresso = progresso
	_fases = fases
	_mapa = mapa


## Marcos, pato e legenda; devolve a partir de qual botao o laco generico segue (o primeiro que
## nao e fase: laboratorio e VOLTAR).
func desenha(layout: Array, sel: int, now: int) -> int:
	var primeiro_botao := layout.size()
	for i in layout.size():
		if not layout[i].has("level"):
			primeiro_botao = i
			break
	if sel < primeiro_botao:
		_ultima = sel
	_mapa.desenha_marcos(sel if sel < primeiro_botao else -1)
	_mapa.desenha_pato(_ultima, now)
	_desenha_legenda(layout[_ultima] if _ultima < primeiro_botao else {}, _ultima)
	return primeiro_botao


## Quadro da tira de icones: o da propria fase, ou o cadeado se ela ainda esta trancada.
static func icone_da_fase(indice: int, liberada: bool) -> int:
	return indice if liberada else ICONE_TRANCADA


func _desenha_legenda(r: Dictionary, i: int) -> void:
	if r.is_empty():
		return
	var x := LEGENDA.position.x
	var y := LEGENDA.position.y
	_pincel.arredondado(x, y, LEGENDA.end.x, LEGENDA.end.y, CoresUi.COL_DARK, 2)
	var liberada := _progresso.fase_liberada(i)
	Sprites.draw_frame(_ci, ICONES, Rect2(x + 4, y + 3, 9, 9), icone_da_fase(i, liberada))
	var cor := Color.WHITE if liberada else CoresUi.COL_DIM
	_pincel.texto_liso(x + 17, y + 8, "%d. %s" % [i + 1, r["label"]], cor, PixelFont.LEFT)
	var rec: Dictionary = _progresso.best.get(_fases.lista[i]["id"], {})
	if not liberada or rec.is_empty():
		var aviso := "BLOQUEADA" if not liberada else "AINDA NÃO JOGADA"
		_pincel.texto_liso(x + 17, y + 18, aviso, CoresUi.COL_HINT, PixelFont.LEFT)
		return
	_desenha_recorde(x + 17, y + 18, rec)


## Pontos, medalha de tempo e as estrelas pequenas (9x9, estrela_mini) na segunda linha.
func _desenha_recorde(x: float, y: float, rec: Dictionary) -> void:
	var pontos := "RECORDE: %d" % int(rec.get("score", 0))
	_pincel.texto_liso(x, y, pontos, CoresUi.COL_YELLOW, PixelFont.LEFT)
	var sx := x + PixelFont.width(pontos) + 6.0
	if rec.get("medalha", false):
		Sprites.draw_frame(_ci, MEDALHA, Rect2(floorf(sx), floorf(y - 5.0), 9.0, 9.0))
		sx += 12.0
	for s in 3:
		var cheia := s < int(rec.get("stars", 0))
		Sprites.draw_frame(_ci, "estrela_mini", Rect2(floorf(sx + s * 11.0), floorf(y - 5.0), 9.0, 9.0), 0 if cheia else 1)
