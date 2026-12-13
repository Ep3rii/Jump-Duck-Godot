class_name FlorCutsceneInicial
extends RefCounted
## A flor da cutscene inicial: na mao do pato, vai para a Pata, cai quando ela e agarrada e o pato
## a guarda. Nas tiras 'offer' e 'pick' do pato ela ja vem desenhada (a solta nao aparece junto).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Roteiro := preload("res://scripts/cutscenes/cutscene_inicial/roteiro_inicial.gd")
const ARTE := "flor_unica"
const PIVO := Vector2(8, 15)
const NA_PATA := Vector2(-7, -7)  # a partir dos pes da Pata

var _relogio: RelogioCutscene
var _pato: PatoCutsceneInicial
var _pata: PataCutsceneInicial


func _init(relogio: RelogioCutscene, pato: PatoCutsceneInicial, pata: PataCutsceneInicial) -> void:
	_relogio = relogio
	_pato = pato
	_pata = pata


## Pivo da flor (pe do cabo); null = nao aparece.
func posicao() -> Variant:
	var t := _relogio.t
	var pato := Vector2(floorf(_pato.x()), Roteiro.FLOOR_Y)
	if t < Roteiro.T_FLOR or t > Roteiro.T_PEGA_FLOR + 1.8:
		return null
	if t < Roteiro.T_ENTREGA:
		return pato + Vector2(7, -6 - floorf(3.0 * _relogio.fase(Roteiro.T_FLOR, Roteiro.T_FLOR + 0.4)))
	if t < Roteiro.T_ENTREGA + 0.8:
		return _entregando(pato)
	if t < Roteiro.T_AGARRA:
		return _pata.posicao() + NA_PATA
	# caiu no chao, ao lado de onde a Pata estava
	var chao := Vector2(Roteiro.DUCK_STOP + Roteiro.PATA_GAP - 10.0, Roteiro.FLOOR_Y)
	var k := _relogio.fase(Roteiro.T_AGARRA, Roteiro.T_AGARRA + 0.5)
	return chao + Vector2(0, -floorf(14.0 * (1.0 - k * k)))


func desenhar(ci: CanvasItem) -> void:
	var p: Variant = posicao()
	if p == null or not Sprites.has_art(ARTE) or _pato.flor_na_tira():
		return
	Sprites.draw_bicho(ci, ARTE, int(_relogio.t * 12.0) % 16, 16, PIVO, false, Color.WHITE, p)


## Da mao do pato para a Pata, num arco.
func _entregando(pato: Vector2) -> Vector2:
	var de := pato + Vector2(7, -9)
	var para := _pata.posicao() + NA_PATA
	var k := _relogio.fase(Roteiro.T_ENTREGA, Roteiro.T_ENTREGA + 0.8)
	var p := de.lerp(para, k)
	p.y -= sin(k * PI) * 6.0
	return p.floor()
