class_name AudioJogo
extends Node
## Som do jogo: barramentos Music/SFX/Menu e seus volumes, a musica de fundo em laco (uma por fase
## e situacao, trocada com fade: tocar_musica), a troca suave para a musica tensa, o rodizio de
## tocadores de efeitos e o blip da caixa de texto. A musica em camadas da luta (CamadasLuta), o
## som abafado do mergulho (AbafadorAgua) e os passos (SomPassos) sao modulos daqui.
## Filho do Game (roda tambem com a arvore pausada, como ele).

const Sfx := preload("res://scripts/nucleo/sfx.gd")
const MusicaTensa := preload("res://scripts/nucleo/musica_tensa.gd")

## Trilhas sintetizadas (tools/audio/musica.py), uma por ambiente (ListaFases.MUSICAS) e situacao.
const MUSICAS_DIR := "res://assets/audio/musica/%s.wav"
const MUSICA_DA_LUTA := "chefe"  # a unica em camadas (CamadasLuta)
const MUSICA_INICIAL := "menu"
const MUSICA_FADE_S := 0.5  # segundos para sair a trilha velha (e outro tanto para entrar a nova)
## Som ambiente (tools/audio/ambiente.py): fazenda, brejo, torre e vento, baixinho no SFX.
const AMBIENTES_DIR := "res://assets/audio/ambiente/%s.wav"
const AMBIENTE_VOLUME := 0.45
const MUSICA_VOLUME := 0.6
const MUSICA_TROCA_S := 0.8  # segundos da troca entre as duas musicas
## Efeitos que podem tocar ao mesmo tempo (cada play_sfx usa o proximo tocador da roda).
const TOCADORES_SFX := 6
const VOLUME_MINIMO_LINEAR := 0.0001  # linear_to_db(0) da -inf: usa quase-silencio
const PITCH_VOZ_GRAVE := 0.75
## Barramentos: os sons do menu tem o seu para nao abafarem debaixo d'agua (mesmo volume do SFX).
const BARRAMENTOS: Array[String] = ["Music", "SFX", "Menu"]

## Musica tensa (scripts/nucleo/musica_tensa.gd, sintetizada): toca no lugar da normal no climax
## do fim da fase 9 (rei_passagem.gd liga; chegar ao tapete da saida, morrer e comecar uma fase desligam).
var musica_tensa_ligada := false
## Trilha pedida por ultimo (tocar_musica); "" antes da primeira.
var musica_atual := ""
## Som ambiente tocando ("" = nenhum: menu e cutscenes).
var ambiente_atual := ""
var luta := CamadasLuta.new()
var agua := AbafadorAgua.new()
var passos := SomPassos.new()

var _music: AudioStreamPlayer
var _music_tensa: AudioStreamPlayer
var _musica_mix := 0.0  # 0 = so a normal, 1 = so a tensa
var _musica_tween: Tween
var _fade := 1.0  # 0..1: volume da trilha normal durante a troca (tocar_musica)
var _fade_tween: Tween
var _sfx_players: Array[AudioStreamPlayer] = []
var _sfx_next := 0
var _blip: AudioStreamPlayer  # blip das letras da caixa de texto (BlipLetras)
var _ambiente: AudioStreamPlayer
var _menu: AudioStreamPlayer


func _ready() -> void:
	_music = _novo_tocador("Music")
	_music.volume_db = linear_to_db(MUSICA_VOLUME)
	tocar_musica(MUSICA_INICIAL)
	for i in TOCADORES_SFX:
		_sfx_players.append(_novo_tocador("SFX"))
	_blip = _novo_tocador("SFX")
	_blip.stream = BlipLetras.stream()
	_ambiente = _novo_tocador("SFX")
	_ambiente.volume_db = linear_to_db(AMBIENTE_VOLUME)
	_menu = _novo_tocador("Menu")
	passos.ligar(_novo_tocador("SFX"))
	agua.preparar()


func _process(delta: float) -> void:
	luta.passo(delta)
	agua.passo(delta)


## Cria os barramentos (se ainda nao existem), mandando para o Master.
static func criar_barramentos() -> void:
	for bus_name in BARRAMENTOS:
		if AudioServer.get_bus_index(bus_name) >= 0:
			continue
		AudioServer.add_bus()
		var idx := AudioServer.bus_count - 1
		AudioServer.set_bus_name(idx, bus_name)
		AudioServer.set_bus_send(idx, "Master")
	# musica da luta no nivel 3 + rugido passam de 0 dB: o limitador so age perto do maximo
	if AudioServer.get_bus_effect_count(0) == 0:
		AudioServer.add_bus_effect(0, AudioEffectHardLimiter.new())


## Volumes de 0 a 10 (0 = mudo).
func aplicar_volumes(musica: int, sons: int) -> void:
	_aplicar_volume_do_barramento("Music", musica)
	_aplicar_volume_do_barramento("SFX", sons)
	_aplicar_volume_do_barramento("Menu", sons)


func play_sfx(sfx_name: String) -> void:
	if _sfx_players.is_empty():
		return
	var p := _sfx_players[_sfx_next]
	_sfx_next = (_sfx_next + 1) % _sfx_players.size()
	p.stream = Sfx.get_stream(sfx_name)
	p.play()


## Som dos menus: "select" (mover), "confirm", "back" (voltar) e "denied".
func tocar_menu(sfx_name: String) -> void:
	if _menu == null:
		return
	_menu.stream = Sfx.get_stream(sfx_name)
	_menu.play()


static func caminho_da_musica(nome: String) -> String:
	return MUSICAS_DIR % nome


static func caminho_do_ambiente(nome: String) -> String:
	return AMBIENTES_DIR % nome


## Musica e som ambiente da fase 'id' (ListaFases): chamado quando a fase comeca (tambem ao
## recomecar ou morrer de vez: a musica volta a normal).
func som_da_fase(id: String) -> void:
	_tirar_efeitos_da_fase()
	tocar_musica(ListaFases.musica_da_fase(id))
	tocar_ambiente(ListaFases.ambiente_da_fase(id))


## Fora de fase (menu, cutscenes): sem ambiente, sem musica tensa e sem o filtro do mergulho.
func sair_da_fase() -> void:
	_tirar_efeitos_da_fase()
	tocar_ambiente("")


## Para todos os sons na hora, sem fade (SaidaJogo, antes de fechar).
func silenciar() -> void:
	for tween: Tween in [_fade_tween, _musica_tween]:
		if tween != null:
			tween.kill()
	musica_atual = ""
	ambiente_atual = ""
	for tocador: AudioStreamPlayer in find_children("*", "AudioStreamPlayer", false, false):
		tocador.stop()


## Troca o som ambiente ("" para). O mesmo que ja toca continua de onde estava.
func tocar_ambiente(nome: String) -> void:
	if nome == ambiente_atual:
		return
	ambiente_atual = nome
	_ambiente.stop()
	if nome.is_empty():
		return
	var stream := _laco_wav(caminho_do_ambiente(nome))
	if stream == null:
		return
	_ambiente.stream = stream
	_ambiente.play()


## Troca a trilha de fundo por 'nome': a velha some em MUSICA_FADE_S e a nova entra do comeco no
## mesmo tempo. Pedir a que ja toca nao faz nada (ela continua de onde estava).
func tocar_musica(nome: String) -> void:
	if nome == musica_atual:
		return
	var stream := _carregar_musica(nome)
	if stream == null:
		return
	musica_atual = nome
	if _fade_tween != null and _fade_tween.is_valid():
		_fade_tween.kill()
	_fade_tween = create_tween()
	if _music.playing:
		_fade_tween.tween_method(_aplica_fade, _fade, 0.0, MUSICA_FADE_S)
	_fade_tween.tween_callback(_comeca_trilha.bind(stream))
	_fade_tween.tween_method(_aplica_fade, 0.0, 1.0, MUSICA_FADE_S)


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


func _tirar_efeitos_da_fase() -> void:
	musica_tensa(false, true)
	agua.abafar(false, true)


func _carregar_musica(nome: String) -> AudioStream:
	if nome == MUSICA_DA_LUTA:
		return luta.montar(func(camada: String) -> AudioStreamWAV: return _laco_wav(caminho_da_musica(camada)))
	return _laco_wav(caminho_da_musica(nome))


## WAV em laco do comeco ao fim (os de tools/audio ja emendam: o laco e o arquivo inteiro).
func _laco_wav(caminho: String) -> AudioStreamWAV:
	var stream := load(caminho) as AudioStreamWAV if ResourceLoader.exists(caminho) else null
	if stream == null:
		push_warning("som em laco nao encontrado: %s (esperado um WAV gerado por tools/audio/)" % caminho)
		return null
	stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
	stream.loop_begin = 0
	stream.loop_end = int(stream.get_length() * stream.mix_rate)
	return stream


func _comeca_trilha(stream: AudioStream) -> void:
	_music.stream = stream
	_music.play()


func _aplica_fade(valor: float) -> void:
	_fade = valor
	_aplica_mix_musica(_musica_mix)


func _novo_tocador(bus_name: String) -> AudioStreamPlayer:
	var tocador := AudioStreamPlayer.new()
	tocador.bus = bus_name
	add_child(tocador)
	return tocador


func _aplica_mix_musica(mix: float) -> void:
	_musica_mix = clampf(mix, 0.0, 1.0)
	if _music != null:
		_music.volume_db = linear_to_db(maxf(VOLUME_MINIMO_LINEAR, MUSICA_VOLUME * _fade * (1.0 - _musica_mix)))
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
