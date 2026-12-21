class_name TelaFasesUi
extends RefCounted
## Menu FASES no MAPA DA AVENTURA (pedido 2026-12-13): cada fase e um marco do mapa
## (MapaAventuraUi); a escolhida ganha o anel e o pato anda ate ela pela trilha. Na faixa de
## baixo, a legenda da fase escolhida: icone, numero e nome, a pena dourada e o recorde
## (estrelas, pontos, flores, tempo e medalha) ou BLOQUEADA. O laboratorio (debug), o ALBUM e o
## VOLTAR sao botoes comuns, desenhados pelo MenusUi.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")
## Tira de icones de 9x9 (tools/arte/revisao_36_icones_fases.py): quadro i = fase i da lista
## (lista_fases.gd), o ultimo = cadeado.
const ICONES := "ui/icones_fases"
const ICONE_TRANCADA := 10
## Legenda da fase escolhida, na faixa de baixo do mapa (o mapa deixa y 150..180 so de papel).
const LEGENDA := Rect2(6, 152, 186, 24)

var _ci: CanvasItem
var _pincel: PincelUi
var _icones: IconesUi
var _progresso: ProgressoSalvo
var _fases: ListaFases
var _mapa: MapaAventuraUi
var _ultima := 0  # ultima fase escolhida (o pato fica nela quando o VOLTAR esta selecionado)


func _init(ci: CanvasItem, pincel: PincelUi, icones: IconesUi, progresso: ProgressoSalvo,
		fases: ListaFases, mapa: MapaAventuraUi) -> void:
	_ci = ci
	_pincel = pincel
	_icones = icones
	_progresso = progresso
	_fases = fases
	_mapa = mapa


## Marcos, pato e legenda; devolve a partir de qual botao o laco generico segue (o primeiro que
## nao e fase: laboratorio, ALBUM e VOLTAR).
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
	if not liberada:
		_pincel.texto_liso(x + 17, y + 18, "BLOQUEADA", CoresUi.COL_HINT, PixelFont.LEFT)
		return
	var id: String = _fases.lista[i]["id"]
	_icones.desenha(IconesUi.PENA if _progresso.tem_pena(id) else IconesUi.PENA_FALTA,
		LEGENDA.end.x - 13.0, y + 8)
	var rec: Dictionary = _progresso.best.get(id, {})
	if rec.is_empty():
		_pincel.texto_liso(x + 17, y + 18, "AINDA NÃO JOGADA", CoresUi.COL_HINT, PixelFont.LEFT)
		return
	_desenha_recorde(x + 17, y + 18, rec)


## Segunda linha (pedido 2026-12-21): estrelas, pontos, flores e o melhor tempo, com a medalha.
func _desenha_recorde(x: float, y: float, rec: Dictionary) -> void:
	var cx := _icones.estrelas(x, y, int(rec.get("stars", 0))) + 6.0
	cx = _texto_seguido(cx, y, "%d PTS" % int(rec.get("score", 0))) + 8.0
	_icones.desenha(IconesUi.FLOR, cx, y)
	cx = _texto_seguido(cx + 11.0, y, "%d/%d" % [int(rec.get("flores", 0)),
		int(rec.get("flores_total", 0))]) + 8.0
	if rec.get("medalha", false):
		_icones.medalha(cx, y, true)
	else:
		_icones.desenha(IconesUi.RELOGIO, cx, y)
	_texto_seguido(cx + 11.0, y, "%.1f S" % float(rec.get("time", 0.0)))


## Escreve e devolve onde o texto termina.
func _texto_seguido(x: float, y: float, texto: String) -> float:
	_pincel.texto_liso(x, y, texto, CoresUi.COL_YELLOW, PixelFont.LEFT)
	return x + _pincel.largura_do_texto(texto)
