class_name PataCutsceneInicial
extends RefCounted
## A Pata na cutscene inicial: anda junto com o pato ate parar, recebe a flor (abraca), fica feliz
## e e agarrada pelo Rei Gaviao (T_AGARRA), pendurada pelas costas e se debatendo. Com a tira
## antiga (sem o bloco agarrada) so corre no lugar enquanto e levada.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Roteiro := preload("res://scripts/cutscenes/cutscene_inicial/roteiro_inicial.gd")

var _relogio: RelogioCutscene
var _rei: ReiGaviaoCutsceneInicial


func _init(relogio: RelogioCutscene, rei: ReiGaviaoCutsceneInicial) -> void:
	_relogio = relogio
	_rei = rei


## Os pes da Pata; depois de agarrada, o ponto de agarre (o alto das costas, nas garras).
func posicao() -> Vector2:
	if _relogio.t < Roteiro.T_AGARRA:
		var anda := lerpf(Roteiro.DUCK_START, Roteiro.DUCK_STOP, _relogio.fase(0.3, Roteiro.T_PARA))
		return Vector2(floorf(anda + Roteiro.PATA_GAP), Roteiro.FLOOR_Y)
	return _rei.posicao() + _rei.garras()


func desenhar(ci: CanvasItem) -> void:
	var t := _relogio.t
	var nova := TiraPata.tira_nova()
	var q := int(t * 8.0) % 16
	var pivo := TiraPata.PIVO
	var olha_esq := t > Roteiro.T_PARA and t < Roteiro.T_AGARRA  # virada para o pato
	if t < Roteiro.T_PARA:
		q = TiraPata.ANDANDO + int(t * 20.0) % 16
	elif nova and t > Roteiro.T_ENTREGA + 0.6 and t < Roteiro.T_ENTREGA + 1.8:
		q = TiraPata.quadro_recebe(t - Roteiro.T_ENTREGA - 0.6)  # recebe a flor
	elif t > Roteiro.T_ENTREGA + 0.8 and t < Roteiro.T_SOMBRA + 0.6:
		q = TiraPata.FELIZ + int(t * 16.0) % 16  # feliz com a flor
	elif t >= Roteiro.T_AGARRA and nova:
		q = TiraPata.AGARRADA + int(t * 20.0) % 16  # pendurada, se debatendo
		pivo = TiraPata.PIVO_AGARRADA
		olha_esq = _rei.olha_esquerda()
	elif t >= Roteiro.T_AGARRA:
		q = TiraPata.ANDANDO + int(t * 30.0) % 16
	Sprites.draw_bicho(ci, TiraPata.ARTE, q, TiraPata.n_quadros(), pivo, olha_esq, Color.WHITE, posicao())
