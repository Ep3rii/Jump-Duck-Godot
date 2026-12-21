class_name VidaJacare
extends RefCounted
## Pisao e golpes do jacare gigante. Pedido 2026-12-13 (combate de verdade): o PISAO SO VALE NAS
## ABERTURAS (pode_levar_golpe): preso (a mordida errou e cravou no tronco) ou tonto (a investida
## bateu num tronco). Nos ataques (salto, bote, rabada, investida) encostar nele machuca.
## Pisou: perde 1 de vida, solta o tronco e mergulha ferido (a animacao de dano, piscando e sem
## machucar); depois recomeca o ciclo, ja na fase de vida seguinte se for o caso
## (CorpoJacare.fase_de_vida). 5 golpes derrotam (DesmaioJacare).
## Sem barra de vida: cada golpe deixa uma marca que fica ate o fim da luta (linha da tira =
## golpes levados: galo, crista lascada e dente a menos, olho roxo, verde apagado e suor).

const HURT_TIME := 50
## As aberturas: so nelas o golpe (pisao ou caixa) conta.
const ESTADOS_ABERTOS: Array[String] = ["preso", "tonto"]

var _corpo: CorpoJacare
var _mordida: MordidaJacare
var _partida: Partida
var _tocar_som: Callable  # (nome: String) -> void


func _init(corpo: CorpoJacare, mordida: MordidaJacare, partida: Partida, tocar_som: Callable) -> void:
	_corpo = corpo
	_mordida = mordida
	_partida = partida
	_tocar_som = tocar_som


## Pode levar golpe (pisao ou caixa) agora? So numa abertura e com o corpo para fora d'agua
## (topo da mascara acima da linha d'agua).
func pode_levar_golpe() -> bool:
	if _corpo.hp <= 0 or _corpo.derrotado or _corpo.water == null:
		return false
	if not _corpo.state in ESTADOS_ABERTOS:
		return false
	return _corpo.mascara().position.y < _corpo.water.surface_y()


## Levou golpe e ainda tem vida: o ataque em curso acaba (boca fecha, solta o tronco) e ele
## mergulha ferido (HURT_TIME, animacao de dano piscando e sem machucar); depois recomeca o
## ciclo. Pisado no ar (salto), primeiro cai com gravidade ate a agua.
func ferir(estava: String) -> void:
	_mordida.solta_tronco()
	_corpo.state = "ferido"
	_corpo.timer = HURT_TIME
	_corpo.mouth = 0.0
	_corpo.caindo_ferido = estava == "salto" and _corpo.posicao.y < _corpo.surface()
	_corpo.vy = maxf(_corpo.vy, 1.0) if _corpo.caindo_ferido else 0.0
	_partida.boss_hp = _corpo.hp
	_tocar_som.call("jacare_dor")


## Ferido. Devolve true quando acaba (ja na agua): o ciclo recomeca.
func passo_ferido() -> bool:
	if _corpo.caindo_ferido:
		_terminar_queda()
	else:
		_corpo.posicao.y = move_toward(_corpo.posicao.y, _corpo.surface() + CorpoJacare.DEEP, 1.0)
	return _corpo.timer <= 0 and not _corpo.caindo_ferido


## Pisado no meio do salto: termina a queda (mesma gravidade do salto) e so entao afunda.
func _terminar_queda() -> void:
	_corpo.vy += CorpoJacare.LEAP_GRAVITY
	_corpo.posicao.y = minf(_corpo.posicao.y + _corpo.vy, _corpo.surface())
	if _corpo.posicao.y >= _corpo.surface():
		_corpo.caindo_ferido = false
		_corpo.vy = 0.0
		_tocar_som.call("splash")
