@tool
class_name TanqueAgua
extends AguaFase
## Tanque do claustro (Sala do Trono, fase 6): agua que enche e esvazia pelo AcionadorToque
## (set_active). O nivel anda um bloco por vez e o pato que boia sobe ou desce com ele; vazio, da para
## andar no fundo. 'tiles_h' na cena e o tanque cheio.

const QUADROS_POR_BLOCO := 14  # ~1,1 px por quadro: da para acompanhar boiando

## Como o tanque comeca; o sinal ligado leva ao contrario.
@export var comeca_cheio := true

var _cheio_h := 0
var _alvo_h := 0
var _espera := 0


func _ready() -> void:
	super()
	if Engine.is_editor_hint():
		return
	_cheio_h = tiles_h
	_alvo_h = _nivel_para(false)
	tiles_h = _alvo_h
	visible = tiles_h > 0


func set_active(on: bool) -> void:
	_alvo_h = _nivel_para(on)
	Game.audio.play_sfx("splash")


## O nivel chegou onde o registro pediu.
func parado() -> bool:
	return tiles_h == _alvo_h


func _nivel_para(sinal: bool) -> int:
	return _cheio_h if comeca_cheio != sinal else 0


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing" or parado():
		return
	_espera -= 1
	if _espera > 0:
		return
	_espera = QUADROS_POR_BLOCO
	tiles_h += signi(_alvo_h - tiles_h)
	visible = tiles_h > 0
