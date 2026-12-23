class_name PausaPorFoco
extends RefCounted
## O jogo perdeu o foco (alt-tab) ou o celular foi para segundo plano: pausa a fase. Com a tela
## escurecendo, numa cutscene ou com o pato andando sozinho para a saida nao da para pausar: o pedido
## espera o primeiro quadro jogavel, e o foco que volta antes disso o cancela.

const PERDEU: Array[int] = [Node.NOTIFICATION_APPLICATION_FOCUS_OUT, Node.NOTIFICATION_APPLICATION_PAUSED]
const VOLTOU: Array[int] = [Node.NOTIFICATION_APPLICATION_FOCUS_IN, Node.NOTIFICATION_APPLICATION_RESUMED]

var _estado: EstadoJogo
var _partida: Partida
var _pausar: Callable  # () -> void
var _esperando := false


func _init(estado: EstadoJogo, partida: Partida, pausar: Callable) -> void:
	_estado = estado
	_partida = partida
	_pausar = pausar


func notificar(what: int) -> void:
	if what in VOLTOU:
		_esperando = false
	if not what in PERDEU:
		return
	_esperando = _estado.transitioning or _partida.saindo or _estado.game_state == "cutscene"
	_pausar_se_der()


## Por quadro de fisica: o pedido que ficou esperando.
func passo() -> void:
	if _esperando:
		_pausar_se_der()


func _pausar_se_der() -> void:
	if not _estado.in_level or _estado.game_state != "playing" or _estado.transitioning \
			or _partida.saindo:
		return
	_esperando = false
	_pausar.call()
