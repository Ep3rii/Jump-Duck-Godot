class_name InvestidaJacare
extends RefCounted
## MERGULHO FUNDO E INVESTIDA do jacare gigante (fase de vida 3, pedido 2026-12-13): ele some no
## fundo (mergulho, MERGULHO_TIME) e nada ate a ponta do lago mais longe do pato; dali emerge e
## dispara rente a superficie, de bocarra aberta, na direcao do pato. Quem esta nadando na frente
## leva dano; quem esta em pe num tronco fica por cima (a mascara rente nao sobe ate o pe dele) e
## o jacare BATE NO TRONCO: fica tonto (MordidaJacare.atordoar no tronco, que treme e afunda) e
## essa e a abertura para o pisao. Sem tronco no caminho ele chega a margem e volta a nadar.

const MERGULHO_TIME := 70
const FUNDO_EXTRA := 14.0  # mais fundo que o nado normal (some de vez debaixo do veu)
const NADO_FUNDO_SPEED := 3.0
const INVESTIDA_SPEED := 3.25

var _corpo: CorpoJacare
var _mordida: MordidaJacare
var _tocar_som: Callable  # (nome: String) -> void
var _emitir_particulas: Callable  # (tipo: String, pos: Vector2, qtd: int) -> void


func _init(corpo: CorpoJacare, mordida: MordidaJacare, tocar_som: Callable,
		emitir_particulas: Callable) -> void:
	_corpo = corpo
	_mordida = mordida
	_tocar_som = tocar_som
	_emitir_particulas = emitir_particulas


## Mergulha fundo e escolhe a ponta do lago mais longe do pato (de onde a investida sai).
func comecar_mergulho(p: Node2D) -> void:
	var px := p.position.x if p != null else _corpo.posicao.x
	var lago := _corpo.water.get_rect()
	var ponta := lago.position.x if px > lago.get_center().x else lago.end.x
	_corpo.target_x = _corpo.clamp_x(ponta)
	_corpo.state = "mergulho"
	_corpo.timer = MERGULHO_TIME
	_corpo.mouth = 0.0
	_tocar_som.call("jacare_mergulho")


## Fundo, indo para a ponta. Devolve true quando chegou e ja passou o tempo (hora da investida).
func passo_mergulho() -> bool:
	var fundo := _corpo.surface() + CorpoJacare.DEEP + FUNDO_EXTRA
	_corpo.posicao.y = move_toward(_corpo.posicao.y, fundo, 1.5)
	var dx := _corpo.target_x - _corpo.posicao.x
	if absf(dx) > 1.0:
		_corpo.dir = 1 if dx > 0 else -1
		_corpo.posicao.x += clampf(dx, -NADO_FUNDO_SPEED, NADO_FUNDO_SPEED)
	return _corpo.timer <= 0 and absf(dx) <= 1.0


## Emerge na ponta virado para o meio do lago e dispara.
func comecar_investida() -> void:
	_corpo.dir = 1 if _corpo.posicao.x < _corpo.water.get_rect().get_center().x else -1
	_corpo.posicao.y = _corpo.surface()
	_corpo.state = "investida"
	_corpo.mouth = 1.0
	_tocar_som.call("bite")
	_emitir_particulas.call("respingo", Vector2(_corpo.posicao.x, _corpo.water.surface_y()), 10)


## Disparando rente a superficie. Devolve true quando chega a outra margem sem bater em nada.
## Bater num tronco deixa ele tonto (o estado muda para "tonto"; devolve false).
func passo_investida() -> bool:
	_corpo.posicao.y = _corpo.surface()
	var x0 := _corpo.posicao.x
	_corpo.posicao.x = _corpo.clamp_x(x0 + INVESTIDA_SPEED * _corpo.dir)
	var batido := _tronco_na_frente()
	if batido != null:
		_bater(batido)
		return false
	return is_equal_approx(_corpo.posicao.x, x0)


## O tronco que o focinho alcancou agora (null = nenhum).
func _tronco_na_frente() -> TroncoBoiando:
	var focinho := _corpo.posicao.x + CorpoJacare.FOCINHO_X * _corpo.dir
	for t in _mordida.troncos():
		var r := t.get_rect()
		if focinho >= r.position.x and focinho <= r.end.x:
			return t
	return null


func _bater(tronco: TroncoBoiando) -> void:
	var r := tronco.get_rect()
	var ponta := r.position.x if _corpo.dir == 1 else r.end.x
	# a bocarra para cravada na ponta do tronco, como no preso (os dentes por cima da madeira)
	_corpo.posicao.x = ponta - MordidaJacare.PRESO_ALCANCE * _corpo.dir
	_mordida.atordoar(tronco)
	_emitir_particulas.call("respingo", Vector2(ponta, _corpo.water.surface_y()), 12)
