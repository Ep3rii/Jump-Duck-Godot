class_name DesmaioJacare
extends RefCounted
## Derrota do jacare gigante: ele NAO some. Desmaia (desmaio, 16 quadros) e fica boiando no
## lugar (desmaiado, laco com olhos em X e estrelinhas), sem machucar, como plataforma de mao
## unica: o dorso achatado (plataforma) so e solido enquanto o pe do pato esta acima dele.

const DESMAIO_TIME := 60  # quadros do desmaio (16 quadros da tira, tocados 1 vez)
## Plataforma do jacare desmaiado: o dorso achatado (colunas 28..59 do quadro, topo 12 px acima
## da barriga), com a barriga na altura do nado (SURFACE_DEPTH): 4 px de dorso fora d'agua.
const PLAT_MEIA := 16.0
const PLAT_TOPO := 12.0
const PLAT_ALTURA := 6.0

var _corpo: CorpoJacare
var _mordida: MordidaJacare
var _partida: Partida
var _tocar_som: Callable  # (nome: String) -> void
var _emitir_particulas: Callable  # (tipo: String, pos: Vector2, qtd: int) -> void


func _init(corpo: CorpoJacare, mordida: MordidaJacare, partida: Partida, tocar_som: Callable,
		emitir_particulas: Callable) -> void:
	_corpo = corpo
	_mordida = mordida
	_partida = partida
	_tocar_som = tocar_som
	_emitir_particulas = emitir_particulas


## A parte do modulo na derrota: solta o tronco, comeca o desmaio e avisa a partida. Pisado no
## ar (salto), cai com gravidade ate a agua antes de boiar (passo_desmaio).
func desmaiar() -> void:
	var no_ar := _corpo.state == "salto" and _corpo.posicao.y < _corpo.surface() - 4.0
	_mordida.solta_tronco()
	_corpo.hp = 0
	_corpo.state = "desmaio"
	_corpo.timer = DESMAIO_TIME
	_corpo.mouth = 0.0
	_corpo.vy = 1.0 if no_ar else 0.0
	_corpo.caindo_ferido = false
	_corpo.y_boia = roundf(_corpo.surface())
	_partida.boss_hp = 0
	_partida.clear_boss()
	_tocar_som.call("stomp")
	_tocar_som.call("jacare_gemido")
	_tocar_som.call("complete")


func passo_desmaio() -> void:
	if _corpo.vy > 0.0:
		_cair_ate_boiar()
	else:
		_corpo.posicao.y = move_toward(_corpo.posicao.y, _corpo.y_boia, 0.5)
	if _corpo.timer <= 0:
		_corpo.state = "desmaiado"
		_corpo.posicao.y = _corpo.y_boia


func passo_desmaiado() -> void:
	_corpo.posicao.y = _corpo.y_boia


## Dorso do jacare desmaiado (o get_rect do grupo "solid").
func plataforma() -> Rect2:
	return Rect2(roundf(_corpo.posicao.x) - PLAT_MEIA, _corpo.y_boia - PLAT_TOPO, PLAT_MEIA * 2.0, PLAT_ALTURA)


## Mao unica: so e solido enquanto o pe do pato esta no dorso ou acima dele. Nadando por baixo
## ou pulando de dentro d'agua o pato atravessa; caindo de cima, pousa e anda nele.
func pato_por_cima(p: Player) -> bool:
	if p == null or p.is_queued_for_deletion() or p.corpo.player_state == "dead":
		return false
	var m: Rect2 = p.get_mask()
	return m.end.y <= plataforma().position.y + 0.01


## Derrotado no ar: cai como no fim do salto ate a linha em que vai boiar.
func _cair_ate_boiar() -> void:
	_corpo.vy += CorpoJacare.LEAP_GRAVITY
	_corpo.posicao.y = minf(_corpo.posicao.y + _corpo.vy, _corpo.y_boia)
	if _corpo.posicao.y < _corpo.y_boia:
		return
	_corpo.vy = 0.0
	_tocar_som.call("splash")
	_emitir_particulas.call("respingo", Vector2(_corpo.posicao.x, _corpo.water.surface_y()), 10)
