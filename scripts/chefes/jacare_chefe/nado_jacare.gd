class_name NadoJacare
extends RefCounted
## Nado e salto do jacare gigante: submerso, vai para baixo do pato; bolhas na superficie marcam
## o ponto (aviso) e ele pula da agua contra as plataformas, ate a altura do pato. Cansado (cada
## golpe levado) nada mais devagar. O lago vai de portao a portao: o salto alcanca as pontas (so
## vertical ate o pato colado na borda).

const SWIM_SPEED := 2.5
const WARN_TIME := 45

var _corpo: CorpoJacare
var _tocar_som: Callable  # (nome: String) -> void


func _init(corpo: CorpoJacare, tocar_som: Callable) -> void:
	_corpo = corpo
	_tocar_som = tocar_som


## Nadando submerso ate o alvo. Devolve true quando chegou e ja esta fundo (hora do ataque).
func passo_nadando() -> bool:
	var fundo := _corpo.surface() + CorpoJacare.DEEP
	_corpo.posicao.y = move_toward(_corpo.posicao.y, fundo, 1.5)
	var dx := _corpo.target_x - _corpo.posicao.x
	var vel := SWIM_SPEED - 0.25 * _corpo.dano()  # cansado: nada mais devagar a cada golpe
	if absf(dx) > 1.0:
		_corpo.dir = 1 if dx > 0 else -1
		_corpo.posicao.x += clampf(dx, -vel, vel)
		return false
	return absf(_corpo.posicao.y - (_corpo.surface() + CorpoJacare.DEEP)) < 1.0


## Bolhas na superficie: o salto sai dali no fim do aviso.
func comecar_aviso() -> void:
	_corpo.state = "aviso"
	_corpo.timer = WARN_TIME
	_tocar_som.call("jacare_bolhas")


func escolher_alvo_salto(p: Node2D) -> void:
	_corpo.target_x = _corpo.clamp_x(p.position.x if p != null else _corpo.posicao.x)


## Salta ate a altura do pato (se ele esta acima da agua) ou um pouco acima da superficie.
func start_leap(p: Node2D) -> void:
	var peak := _corpo.surface() - 48.0
	if p != null and p.position.y < _corpo.water.surface_y():
		peak = p.position.y + 2.0
	peak = clampf(peak, _corpo.surface() - 130.0, _corpo.surface() - 32.0)
	_corpo.posicao.y = _corpo.surface()
	_corpo.vy = -sqrt(2.0 * CorpoJacare.LEAP_GRAVITY * (_corpo.posicao.y - peak))
	_corpo.vy0 = -_corpo.vy
	_corpo.state = "salto"
	_corpo.mouth = 1.0
	_tocar_som.call("splash")


## No ar. Devolve true quando cai de volta na agua (um salto a menos, volta a nadar).
func passo_salto() -> bool:
	_corpo.vy += CorpoJacare.LEAP_GRAVITY
	_corpo.posicao.y += _corpo.vy
	if _corpo.vy <= 0.0 or _corpo.posicao.y < _corpo.surface():
		return false
	_tocar_som.call("splash")
	_corpo.leaps_left -= 1
	_corpo.state = "nadando"
	return true
