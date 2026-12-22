class_name QuedaCaixa
extends RefCounted
## A caixa parada (state idle, caixa.gd): cai com gravidade ate um solido, um degrau fino ou o
## pato, e na agua boia com a base 4 px abaixo da linha d'agua (da para subir nela nadando).

## Limite de passos de 1 px ao encostar (a velocidade maxima e bem menor).
const PASSOS_MAX := 64

var _corpo: CorpoCaixa
var _colisao: ColisaoCaixa
var _boia: BoiaCaixa
var _redesenhar: Callable  # () -> void


func _init(corpo: CorpoCaixa, colisao: ColisaoCaixa, boia: BoiaCaixa, redesenhar: Callable) -> void:
	_corpo = corpo
	_colisao = colisao
	_boia = boia
	_redesenhar = redesenhar


func passo() -> void:
	var agua := _boia.agua_aqui()
	if _boia.balancar(agua):
		_redesenhar.call()
	if agua != null:
		_boiar(agua)
		return
	var snap := _colisao.solidos()
	var pos := _corpo.posicao
	if _colisao.bloqueado(CorpoCaixa.retangulo_em(pos + Vector2(0, 1)), snap, roundf(pos.y)):
		_corpo.vel.y = 0.0
		return
	_corpo.vel.y = minf(_corpo.vel.y + CorpoCaixa.GRAVIDADE, CorpoCaixa.QUEDA_MAX)
	_mover_y(snap)


## Sobe 1 px por quadro ate a linha, com o pato que estiver em cima, e para debaixo de uma laje;
## descendo, vai na velocidade da queda (no minimo 1 px).
func _boiar(agua: AguaFase) -> void:
	var alvo := agua.surface_y() + BoiaCaixa.FUNDO_NA_AGUA
	var y := _corpo.posicao.y
	if y > alvo and not _abre_caminho_para_cima():
		return
	_corpo.posicao.y = move_toward(y, alvo, 1.0 if y > alvo else maxf(1.0, _corpo.vel.y))
	_corpo.vel.y = 0.0


func _abre_caminho_para_cima() -> bool:
	var pato := _colisao.pato_em_cima()
	var solidos := _colisao.solidos()
	var acima := CorpoCaixa.retangulo_em(_corpo.posicao + Vector2.UP)
	if pato == null:
		return not _colisao.bloqueado(acima, solidos)
	if _colisao.bate(solidos, acima):
		return false
	pato.carry_by(Vector2.UP, null)
	return true


## Caindo, os degraus finos seguram (pe = fundo atual); subindo, atravessa.
func _pe_fino() -> float:
	return roundf(_corpo.posicao.y) if _corpo.vel.y >= 0.0 else NAN


func _mover_y(snap: Array) -> void:
	var vy := _corpo.vel.y
	if not _colisao.bloqueado(CorpoCaixa.retangulo_em(_corpo.posicao + Vector2(0, vy)), snap, _pe_fino()):
		_corpo.posicao.y += vy
		return
	_corpo.posicao.y = roundf(_corpo.posicao.y)
	var passos := 0
	while passos < PASSOS_MAX and not _encostou(snap, signf(vy)):
		_corpo.posicao.y += signf(vy)
		passos += 1
	_corpo.vel.y = 0.0


func _encostou(snap: Array, sentido: float) -> bool:
	return _colisao.bloqueado(CorpoCaixa.retangulo_em(_corpo.posicao + Vector2(0, sentido)), snap, _pe_fino())
