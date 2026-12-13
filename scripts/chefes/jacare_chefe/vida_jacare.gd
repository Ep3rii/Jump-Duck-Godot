class_name VidaJacare
extends RefCounted
## Pisao e golpes do jacare gigante. O PISAO VALE SEMPRE que o corpo esta fora d'agua
## (pode_levar_golpe): no salto, no aviso da mordida ja na superficie, no bote, preso e ate
## nadando rente a superficie. Pisou: perde 1 de vida, o ataque e interrompido (solta o tronco)
## e ele mergulha ferido (a animacao de dano, piscando e sem machucar); depois recomeca o ciclo.
## Submerso fundo (nadando, aviso) ninguem alcanca. 5 golpes derrotam (DesmaioJacare).
## Sem barra de vida: cada golpe deixa uma marca que fica ate o fim da luta (linha da tira =
## golpes levados: galo, crista lascada e dente a menos, olho roxo, verde apagado e suor).

const HURT_TIME := 50
## Fora da luta (espera), ainda piscando (ferido) e desmaiado nao leva golpe.
const ESTADOS_SEM_GOLPE: Array[String] = ["espera", "ferido", "desmaio", "desmaiado"]

var _corpo: CorpoJacare
var _mordida: MordidaJacare
var _partida: Partida
var _tocar_som: Callable  # (nome: String) -> void


func _init(corpo: CorpoJacare, mordida: MordidaJacare, partida: Partida, tocar_som: Callable) -> void:
	_corpo = corpo
	_mordida = mordida
	_partida = partida
	_tocar_som = tocar_som


## Pode levar golpe (pisao ou caixa) agora? Em qualquer estado da luta, desde que o corpo esteja
## para fora d'agua (topo da mascara acima da linha d'agua).
func pode_levar_golpe() -> bool:
	if _corpo.hp <= 0 or _corpo.derrotado or _corpo.water == null:
		return false
	if _corpo.state in ESTADOS_SEM_GOLPE:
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
