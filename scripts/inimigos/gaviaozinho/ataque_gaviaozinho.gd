class_name AtaqueGaviaozinho
extends RefCounted
## Ataque do gaviaozinho depois de avistar o pato: preparo, investida e recuperacao, cada parte
## com a animacao inteira (os 16 quadros tocados do primeiro ao ultimo, nada pulado). Nunca entra
## em solido: a investida segue o trajeto medido antes de sair (a mesma conta de altura na medida
## e no movimento) e a recuperacao confere cada passo.

## Duracao (quadros de fisica) de cada parte do ataque. Cada uma tem pelo menos 16 quadros de
## fisica, entao os 16 desenhos aparecem todos (quadro do desenho = tempo * 16 / duracao).
const PREPARO_T := 28  # ~0,47 s: recua, ergue as asas, grita e da o bote
const RECUPERA_T := 32  # ~0,53 s: freia empinando e volta a bater as asas
const INVESTIDA_VEL := 3.0  # px por quadro na investida (o pato corre a 2)
const INVESTIDA_MIN := 48.0
const INVESTIDA_MAX := 120.0
const INVESTIDA_ALEM := 32.0  # a investida passa do ponto onde o pato estava

## Quadros da investida (o desenho reparte os 16 quadros nela).
var duracao_investida: int = 16

var _corpo: CorpoGaviaozinho
var _solidos: Callable
var _tocar_som: Callable
var _sx: float = 0.0
var _sy: float = 0.0
var _span: float = 0.0  # distancia livre da investida (px inteiros)
var _quer: float = INVESTIDA_MIN  # distancia pedida (a altura da investida e medida sobre ela)
var _alvo_y: float = 0.0
var _vel: float = 0.0  # sobra de velocidade na recuperacao


## solidos: () -> Array (Solids.snapshot da fase). tocar_som: (nome: String) -> void.
func _init(corpo: CorpoGaviaozinho, solidos: Callable, tocar_som: Callable) -> void:
	_corpo = corpo
	_solidos = solidos
	_tocar_som = tocar_som


func passo_preparo(p: Player) -> void:
	_corpo.timer += 1
	if _corpo.timer >= PREPARO_T:
		_comecar_investida(p)


func passo_investida() -> void:
	var corpo := _corpo
	corpo.timer += 1
	var t := minf(float(corpo.timer) / duracao_investida, 1.0)
	# x em px inteiros do trajeto medido: os mesmos pontos conferidos em _medir_investida
	var nx := _span if corpo.timer >= duracao_investida else floorf(_span * t)
	var alvo := Vector2(_sx + corpo.dir * nx, _altura_investida(nx))
	if corpo.livre(_solidos.call(), alvo):
		corpo.posicao = alvo
		corpo.anotar_rastro()
	else:
		corpo.timer = duracao_investida  # algo fechou o caminho depois da medida (porta, caixa): para ali
	if corpo.timer < duracao_investida:
		return
	corpo.state = "recuperacao"
	corpo.timer = 0
	_sy = corpo.posicao.y
	_vel = INVESTIDA_VEL if _span >= INVESTIDA_MIN else 0.0


## A sobra da investida freia ate parar e sobe de volta, sem entrar em solido.
func passo_recuperacao() -> void:
	var corpo := _corpo
	corpo.timer += 1
	var snap: Array = _solidos.call()
	_vel = move_toward(_vel, 0.0, INVESTIDA_VEL / (RECUPERA_T * 0.6))
	if _vel > 0.0:
		var px := corpo.posicao + Vector2(corpo.dir * _vel, 0.0)
		if corpo.livre(snap, px):
			corpo.posicao = px
		else:
			_vel = 0.0
	var t := minf(float(corpo.timer) / RECUPERA_T, 1.0)
	var py := Vector2(corpo.posicao.x, lerpf(_sy, corpo.cruise_y, suave(t)))
	if corpo.livre(snap, py):
		corpo.posicao = py
	corpo.anotar_rastro()
	if corpo.timer >= RECUPERA_T:
		corpo.state = "volta"
		corpo.refaz_rastro = false
		corpo.dir = 1 if corpo.start_x >= corpo.posicao.x else -1


static func suave(t: float) -> float:
	return 0.5 - 0.5 * cos(PI * clampf(t, 0.0, 1.0))


## Mira onde o pato esta agora e mede o trajeto livre (reto na horizontal, descendo ate a altura
## do meio do pato no primeiro terco de _quer). O movimento usa os mesmos pontos (x em px inteiros
## a partir de _sx e _altura_investida), entao o trajeto feito e o conferido. A investida sempre
## toca os 16 quadros, mesmo curta.
func _comecar_investida(p: Player) -> void:
	var corpo := _corpo
	corpo.state = "investida"
	corpo.timer = 0
	_sx = corpo.posicao.x
	_sy = corpo.posicao.y
	corpo.rastro.clear()
	corpo.rastro.append(corpo.posicao)
	var mira := p.position if p != null else corpo.posicao + Vector2(corpo.dir * INVESTIDA_MIN, 8.0)
	_alvo_y = clampf(mira.y - 8.0, corpo.cruise_y - 16.0, corpo.cruise_y + PatrulhaGaviaozinho.VISAO_BAIXO)
	_quer = clampf(absf(mira.x - corpo.posicao.x) + INVESTIDA_ALEM, INVESTIDA_MIN, INVESTIDA_MAX)
	var snap: Array = _solidos.call()
	_span = _medir_investida(snap)
	if _span < _quer * 0.34:
		_alvo_y = _sy  # parede logo ali: nem desce (e mede de novo, agora reto)
		_span = _medir_investida(snap)
	duracao_investida = maxi(16, ceili(_span / INVESTIDA_VEL))
	_tocar_som.call("swoop")


## Altura da investida a nx px do comeco (a mesma conta na medida e no movimento).
func _altura_investida(nx: float) -> float:
	return lerpf(_sy, _alvo_y, suave(minf(nx / _quer * 3.0, 1.0)))


## Quantos px inteiros a investida anda, de 1 em 1, sem a mascara tocar solido (ate _quer).
func _medir_investida(snap: Array) -> float:
	var span := 0.0
	while span + 1.0 <= _quer:
		var nx := span + 1.0
		if not _corpo.livre(snap, Vector2(_sx + _corpo.dir * nx, _altura_investida(nx))):
			break
		span = nx
	return span
