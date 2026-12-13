class_name AudioJogo
extends Node
## Som do jogo: barramentos Music/SFX e seus volumes, musica de fundo em laco, a troca suave
## para a musica tensa, o rodizio de tocadores de efeitos e o blip da caixa de texto.
## Filho do Game (roda tambem com a arvore pausada, como ele).

const Sfx := preload("res://scripts/nucleo/sfx.gd")
const CaixaTexto := preload("res://scripts/interface/caixa_texto.gd")
const MusicaTensa := preload("res://scripts/nucleo/musica_tensa.gd")

const MUSICA_FUNDO := "res://assets/audio/MP3_SND_Grasslands.mp3"
const MUSICA_VOLUME := 0.6
const MUSICA_TROCA_S := 0.8  # segundos da troca entre as duas musicas
## Efeitos que podem tocar ao mesmo tempo (cada play_sfx usa o proximo tocador da roda).
const TOCADORES_SFX := 6
const VOLUME_MINIMO_LINEAR := 0.0001  # linear_to_db(0) da -inf: usa quase-silencio
const PITCH_VOZ_GRAVE := 0.75

## Musica tensa (scripts/nucleo/musica_tensa.gd, sintetizada): toca no lugar da normal no climax
## do fim da fase 9 (rei_passagem.gd liga; o portao do topo, morrer e comecar uma fase desligam).
var musica_tensa_ligada := false

var _music: AudioStreamPlayer
var _music_tensa: AudioStreamPlayer
var _musica_mix := 0.0  # 0 = so a normal, 1 = so a tensa
var _musica_tween: Tween
var _sfx_players: Array[AudioStreamPlayer] = []
var _sfx_next := 0
var _blip: AudioStreamPlayer  # blip das letras da caixa de texto (caixa_texto.gd)


func _ready() -> void:
	_music = _novo_tocador("Music")
	var stream: AudioStream = load(MUSICA_FUNDO)
	if stream is AudioStreamMP3:
		(stream as AudioStreamMP3).loop = true
	_music.stream = stream
	_music.volume_db = linear_to_db(MUSICA_VOLUME)
	_music.play()
	for i in TOCADORES_SFX:
		_sfx_players.append(_novo_tocador("SFX"))
	_blip = _novo_tocador("SFX")
	_blip.stream = CaixaTexto.blip_stream()


## Cria os barramentos Music e SFX (se ainda nao existem), mandando para o Master.
static func criar_barramentos() -> void:
	for bus_name: String in ["Music", "SFX"]:
		if AudioServer.get_bus_index(bus_name) >= 0:
			continue
		AudioServer.add_bus()
		var idx := AudioServer.bus_count - 1
		AudioServer.set_bus_name(idx, bus_name)
		AudioServer.set_bus_send(idx, "Master")


## Volumes de 0 a 10 (0 = mudo).
func aplicar_volumes(musica: int, sons: int) -> void:
	_aplicar_volume_do_barramento("Music", musica)
	_aplicar_volume_do_barramento("SFX", sons)


func play_sfx(sfx_name: String) -> void:
	if _sfx_players.is_empty():
		return
	var p := _sfx_players[_sfx_next]
	_sfx_next = (_sfx_next + 1) % _sfx_players.size()
	p.stream = Sfx.get_stream(sfx_name)
	p.play()


## Blip curto de uma letra da caixa de texto (grave = voz do Rei).
func tocar_blip(grave := false) -> void:
	if _blip == null:
		return
	_blip.pitch_scale = PITCH_VOZ_GRAVE if grave else 1.0
	_blip.play()


## Troca a musica de fundo pela tensa (ligar = true) ou volta a normal, com uma troca suave de
## MUSICA_TROCA_S (na_hora: sem troca, ex. ao comecar uma fase). A normal continua tocando baixinho
## por baixo e volta do ponto em que estava; a tensa recomeca do inicio a cada vez.
func musica_tensa(ligar: bool, na_hora := false) -> void:
	if ligar == musica_tensa_ligada and not na_hora:
		return
	musica_tensa_ligada = ligar
	if _music_tensa == null and not ligar:
		_aplica_mix_musica(0.0)
		return
	if _music_tensa == null:
		_music_tensa = _novo_tocador("Music")
		_music_tensa.stream = MusicaTensa.stream()
	if _musica_tween != null and _musica_tween.is_valid():
		_musica_tween.kill()
	if ligar and not _music_tensa.playing:
		_aplica_mix_musica(_musica_mix)
		_music_tensa.play()
	var alvo := 1.0 if ligar else 0.0
	if na_hora:
		_aplica_mix_musica(alvo)
		return
	_musica_tween = create_tween()
	_musica_tween.tween_method(_aplica_mix_musica, _musica_mix, alvo, MUSICA_TROCA_S)


func _novo_tocador(bus_name: String) -> AudioStreamPlayer:
	var tocador := AudioStreamPlayer.new()
	tocador.bus = bus_name
	add_child(tocador)
	return tocador


func _aplica_mix_musica(mix: float) -> void:
	_musica_mix = clampf(mix, 0.0, 1.0)
	if _music != null:
		_music.volume_db = linear_to_db(maxf(VOLUME_MINIMO_LINEAR, MUSICA_VOLUME * (1.0 - _musica_mix)))
	if _music_tensa == null:
		return
	_music_tensa.volume_db = linear_to_db(maxf(VOLUME_MINIMO_LINEAR, MUSICA_VOLUME * _musica_mix))
	if _musica_mix <= 0.0 and _music_tensa.playing:
		_music_tensa.stop()


static func _aplicar_volume_do_barramento(bus_name: String, level: int) -> void:
	var idx := AudioServer.get_bus_index(bus_name)
	if idx < 0:
		return
	AudioServer.set_bus_mute(idx, level == 0)
	if level > 0:
		AudioServer.set_bus_volume_db(idx, linear_to_db(level / 10.0))
