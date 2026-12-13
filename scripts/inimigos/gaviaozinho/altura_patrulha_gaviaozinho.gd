class_name AlturaPatrulhaGaviaozinho
extends RefCounted
## Desce a patrulha do gaviaozinho para altura_voo px acima do chao/patamar embaixo do ponto da
## cena, so se o chao for o mesmo (nivelado, sem vao) em todo o trecho da patrulha e a faixa nova
## ficar fora das correntes de ar para cima. Escada, lance diagonal ou vao no trecho: fica onde a
## cena pos.

const Solids := preload("res://scripts/nucleo/solids.gd")
## Procura o chao ate esta distancia abaixo da posicao da cena (sem chao: fica na altura dela).
const BUSCA_CHAO := 112.0
## O chao do trecho da patrulha e conferido a cada AMOSTRA px; so desce se for todo nivelado.
const AMOSTRA := 8.0
## Folga da faixa da patrulha nova contra correntes de ar para cima (o pato boia no topo delas).
const FOLGA_CORRENTE := 16.0
const VENTO_PARA_CIMA := 2  # vento.gd: direcao

var _corpo: CorpoGaviaozinho


func _init(corpo: CorpoGaviaozinho) -> void:
	_corpo = corpo


## snap: Solids.snapshot da fase. ventos: os nos do grupo "vento" (vento.gd).
func assentar(snap: Array, ventos: Array[Node]) -> void:
	if _corpo.derrotado or _corpo.altura_voo <= 0.0:
		return
	var y0 := roundf(_corpo.posicao.y)
	if Solids.hits(snap, Rect2(_corpo.posicao.x - 6.0, y0, 12.0, 1.0)):
		return  # posto dentro de um solido: nao mexe
	var chao := _chao_nivelado(snap, y0)
	if is_nan(chao):
		return
	var novo := chao - _corpo.altura_voo
	if _cruza_corrente(novo, ventos):
		return  # corrente para cima: o pato subiria boiando atraves da patrulha
	_corpo.cruise_y = novo
	_corpo.posicao = Vector2(_corpo.posicao.x, novo)


## O chao do trecho inteiro da patrulha; NAN se ha vao ou desnivel (escada, lance, degrau).
func _chao_nivelado(snap: Array, y0: float) -> float:
	var alcance := _corpo.alcance
	var n := maxi(1, int(2.0 * alcance / AMOSTRA))
	var chao := NAN
	for i in n + 1:
		var x := _corpo.start_x - alcance + 2.0 * alcance * float(i) / float(n)
		var c := _chao_em(snap, x, y0)
		if is_nan(c):
			return NAN
		if not is_nan(chao) and absf(c - chao) > 0.5:
			return NAN
		if is_nan(chao):
			chao = c
	return chao


func _cruza_corrente(novo: float, ventos: Array[Node]) -> bool:
	var alcance := _corpo.alcance
	var faixa := Rect2(_corpo.start_x - alcance - 8.0, novo - 6.0 - FOLGA_CORRENTE,
		2.0 * alcance + 16.0, 10.0 + 2.0 * FOLGA_CORRENTE)
	for v in ventos:
		var d: Variant = v.get("direcao")
		if d is int and d == VENTO_PARA_CIMA and v.has_method("get_rect") and faixa.intersects(v.get_rect()):
			return true
	return false


## Primeiro chao (solido ou degrau fino) abaixo de y0 na coluna x, ate BUSCA_CHAO; NAN se nao ha.
static func _chao_em(snap: Array, x: float, y0: float) -> float:
	for d in int(BUSCA_CHAO):
		var y := y0 + d
		if Solids.hits_pe(snap, Rect2(x - 6.0, y, 12.0, 1.0), y):
			return y
	return NAN
