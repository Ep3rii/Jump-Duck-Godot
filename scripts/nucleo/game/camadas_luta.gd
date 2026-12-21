class_name CamadasLuta
extends RefCounted
## Musica de chefe em camadas (pedido 2026-12-21): tres trilhas do mesmo tamanho tocam sempre
## juntas (AudioStreamSynchronized: nunca saem do compasso) e a luta so aumenta o volume das de
## cima. Nivel 1 = so a base; 2 = entra o orgao com mais bumbo; 3 = entram os sinos, a segunda
## voz e a caixa. As trilhas sao geradas em tools/audio/musica_partes/trilhas_torre.py.

const TRILHAS: Array[String] = ["chefe", "chefe_2", "chefe_3"]
const NIVEL_MAXIMO := 3
## Vida que ainda resta (0..1) acima da qual a luta esta no nivel 1 e no 2. Serve para os dois
## chefes: o jacare muda de fase de vida com 3 e com 1 de 5; o Rei fica tenso no mesmo ritmo.
const VIDA_NIVEL_1 := 0.6
const VIDA_NIVEL_2 := 0.2
const ENTRADA_S := 1.2  # segundos para uma camada entrar ou sair
const QUASE_MUDO := 0.0001  # linear_to_db(0) da -inf

var nivel := 1

var _stream: AudioStreamSynchronized
var _volumes: Array[float] = [1.0, 0.0, 0.0]


static func nivel_da_vida(hp: int, hp_max: int) -> int:
	var resta := float(hp) / maxf(1.0, float(hp_max))
	if resta > VIDA_NIVEL_1:
		return 1
	return 2 if resta > VIDA_NIVEL_2 else 3


## As tres camadas prontas para tocar, ja no nivel 1. carregar = (nome) -> AudioStreamWAV em laco.
func montar(carregar: Callable) -> AudioStream:
	_stream = AudioStreamSynchronized.new()
	_stream.stream_count = TRILHAS.size()
	for i in TRILHAS.size():
		_stream.set_sync_stream(i, carregar.call(TRILHAS[i]))
	nivel = 1
	_volumes = [1.0, 0.0, 0.0]
	_aplicar()
	return _stream


func mudar_nivel(novo: int) -> void:
	nivel = clampi(novo, 1, NIVEL_MAXIMO)


## Volume (0..1) que a camada tem agora.
func volume_da_camada(i: int) -> float:
	return _volumes[i]


func passo(delta: float) -> void:
	if _stream == null:
		return
	var mudou := false
	for i in _volumes.size():
		var alvo := 1.0 if i < nivel else 0.0
		mudou = mudou or _volumes[i] != alvo
		_volumes[i] = move_toward(_volumes[i], alvo, delta / ENTRADA_S)
	if mudou:
		_aplicar()


func _aplicar() -> void:
	for i in _volumes.size():
		_stream.set_sync_stream_volume(i, linear_to_db(maxf(QUASE_MUDO, _volumes[i])))
