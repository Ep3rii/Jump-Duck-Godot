class_name VooCaixa
extends RefCounted
## A caixa arremessada (state thrown, caixa.gd): bate nos inimigos do caminho (AcertoCaixa),
## para nas paredes e, caindo, pousa no chao ou num degrau fino (mao unica); subindo, atravessa
## os degraus finos.

## Limites de passos de 1 px ao encostar numa parede e no chao/teto.
const PASSOS_MAX_X := 16
const PASSOS_MAX_Y := 64

var _corpo: CorpoCaixa
var _colisao: ColisaoCaixa
var _acerto: AcertoCaixa
var _pousar: Callable  # () -> void: a caixa volta a ficar parada e solida
var _tocar_som: Callable  # (nome: String) -> void
var _emitir_particulas: Callable  # (tipo: String, pos: Vector2, qtd: int) -> void


func _init(corpo: CorpoCaixa, colisao: ColisaoCaixa, acerto: AcertoCaixa, pousar: Callable,
		tocar_som: Callable, emitir_particulas: Callable) -> void:
	_corpo = corpo
	_colisao = colisao
	_acerto = acerto
	_pousar = pousar
	_tocar_som = tocar_som
	_emitir_particulas = emitir_particulas


func passo() -> void:
	var snap := _colisao.solidos()
	_acerto.bater_no_caminho()
	_mover_x(snap)
	_corpo.vel.y = minf(_corpo.vel.y + CorpoCaixa.GRAVIDADE, CorpoCaixa.QUEDA_MAX)
	_mover_y(snap)


func _mover_x(snap: Array) -> void:
	var vx := _corpo.vel.x
	if vx != 0.0 and _colisao.bate(snap, CorpoCaixa.retangulo_em(_corpo.posicao + Vector2(vx, 0))):
		var passos := 0
		while passos < PASSOS_MAX_X and not _bate_x(snap, signf(vx)):
			_corpo.posicao.x += signf(vx)
			passos += 1
		_corpo.vel.x = 0.0
	_corpo.posicao.x += _corpo.vel.x


func _bate_x(snap: Array, sentido: float) -> bool:
	return _colisao.bate(snap, CorpoCaixa.retangulo_em(_corpo.posicao + Vector2(sentido, 0)))


func _mover_y(snap: Array) -> void:
	var vy := _corpo.vel.y
	var caindo := vy > 0.0
	if not _colisao.bate_voando(snap, CorpoCaixa.retangulo_em(_corpo.posicao + Vector2(0, vy)), caindo):
		_corpo.posicao.y += vy
		return
	_corpo.posicao.y = roundf(_corpo.posicao.y)
	var passos := 0
	while passos < PASSOS_MAX_Y and not _bate_y(snap, signf(vy), caindo):
		_corpo.posicao.y += signf(vy)
		passos += 1
	_corpo.vel.y = 0.0
	if not caindo:
		_corpo.posicao.y += _corpo.vel.y
		return
	_corpo.vel = Vector2.ZERO
	_pousar.call()
	_emitir_particulas.call("pouso", _corpo.posicao, 6)
	_tocar_som.call("thud")


func _bate_y(snap: Array, sentido: float, caindo: bool) -> bool:
	return _colisao.bate_voando(snap, CorpoCaixa.retangulo_em(_corpo.posicao + Vector2(0, sentido)), caindo)
