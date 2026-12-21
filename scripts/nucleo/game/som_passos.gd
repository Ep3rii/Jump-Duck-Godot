class_name SomPassos
extends RefCounted
## Toca os passos do pato (pedido 2026-12-21): dois desenhos por chao, alternados e com o tom
## variando um pouco, para nao soar como metralhadora. Usa um tocador so dele: os passos nunca
## roubam a vez de um efeito importante.

const Sfx := preload("res://scripts/nucleo/sfx.gd")

const CHAOS: Array[String] = ["grama", "lama", "pedra", "madeira", "tapete"]
const VARIACOES := 2
const TOM_VARIA := 0.08
const VOLUME_POUSO := 1.8  # o pouso de uma queda e o mesmo som, mais forte e mais grave
const TOM_POUSO := 0.85

## Ultimo som tocado e quantos ja foram (testes).
var ultimo := ""
var tocados := 0

var _tocador: AudioStreamPlayer
var _rng := RandomNumberGenerator.new()


## Ligado no _ready do AudioJogo. O modulo ja existe antes: rodando a fase direto pelo editor (F6),
## o pato e criado antes do _ready dos autoloads e guarda passo() e pouso() no _init.
func ligar(tocador: AudioStreamPlayer) -> void:
	_tocador = tocador


static func nome_do_som(chao: String, variacao: int) -> String:
	return "passo_%s_%d" % [chao, variacao + 1]


func passo(chao: String) -> void:
	_tocar(chao, 1.0, 1.0)


func pouso(chao: String) -> void:
	_tocar(chao, VOLUME_POUSO, TOM_POUSO)


func _tocar(chao: String, volume: float, tom: float) -> void:
	if not chao in CHAOS:
		push_warning("passo num chao sem som: '%s' (esperado um de %s)" % [chao, CHAOS])
		return
	ultimo = nome_do_som(chao, tocados % VARIACOES)
	tocados += 1
	_tocador.stream = Sfx.get_stream(ultimo)
	_tocador.volume_db = linear_to_db(volume)
	_tocador.pitch_scale = tom * _rng.randf_range(1.0 - TOM_VARIA, 1.0 + TOM_VARIA)
	_tocador.play()
