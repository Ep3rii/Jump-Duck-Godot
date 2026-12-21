extends RefCounted
## Efeitos sonoros: o WAV de assets/audio/efeitos/<nome>.wav (tools/audio/efeitos.py, em camadas)
## quando existe; senao a sintese simples daqui (RECEITAS), que fica de reserva. Um som gravado
## a mao com o mesmo nome substitui o gerado.
## Uso: Game.audio.play_sfx("jump")

const RATE := 22050
const EFEITOS_DIR := "res://assets/audio/efeitos/%s.wav"

## Todos os sons que _make sabe fazer (aquecer() sintetiza cada um). Cada som: [trechos, onda,
## volume]; cada trecho e [freq_inicial, freq_final, duracao_s].
const RECEITAS := {
	"jump": [[[300.0, 620.0, 0.11]], "square", 0.22],
	"flower": [[[880.0, 880.0, 0.05], [1175.0, 1175.0, 0.05], [1568.0, 1568.0, 0.09]], "square", 0.18],
	"stomp": [[[320.0, 70.0, 0.14]], "square", 0.3],
	"hurt": [[[520.0, 120.0, 0.22]], "noise_square", 0.3],
	"death": [[[523.0, 523.0, 0.10], [392.0, 392.0, 0.10], [262.0, 110.0, 0.40]], "triangle", 0.4],
	"checkpoint": [[[523.0, 523.0, 0.07], [659.0, 659.0, 0.07], [784.0, 784.0, 0.12]], "square", 0.18],
	"life": [[[784.0, 784.0, 0.06], [988.0, 988.0, 0.06], [1319.0, 1319.0, 0.12]], "triangle", 0.35],
	"complete": [[[523.0, 523.0, 0.10], [659.0, 659.0, 0.10], [784.0, 784.0, 0.10],
		[1047.0, 1047.0, 0.28]], "square", 0.2],
	"select": [[[700.0, 700.0, 0.03]], "square", 0.12],
	"confirm": [[[660.0, 660.0, 0.04], [990.0, 990.0, 0.06]], "square", 0.16],
	"denied": [[[200.0, 160.0, 0.12]], "square", 0.18],
	"pickup": [[[400.0, 520.0, 0.06]], "triangle", 0.3],
	"throw": [[[600.0, 250.0, 0.10]], "noise_square", 0.2],
	"thud": [[[140.0, 60.0, 0.08]], "noise_square", 0.3],
	"plate": [[[220.0, 220.0, 0.03], [330.0, 330.0, 0.04]], "square", 0.15],
	"door": [[[120.0, 90.0, 0.18]], "noise_square", 0.22],
	"splash": [[[700.0, 200.0, 0.16]], "noise_square", 0.22],
	"dive": [[[500.0, 300.0, 0.08]], "triangle", 0.2],
	"bite": [[[180.0, 120.0, 0.05], [260.0, 90.0, 0.07]], "noise_square", 0.3],
	"key": [[[988.0, 988.0, 0.05], [1319.0, 1319.0, 0.05], [1976.0, 1976.0, 0.10]], "triangle", 0.35],
	"unlock": [[[300.0, 300.0, 0.04], [200.0, 200.0, 0.04], [660.0, 990.0, 0.12]], "square", 0.18],
	"screech": [[[1400.0, 2200.0, 0.10], [2200.0, 1200.0, 0.14]], "noise_square", 0.16],
	"swoop": [[[900.0, 300.0, 0.22]], "noise_square", 0.12],
	"wind": [[[300.0, 700.0, 0.25], [700.0, 400.0, 0.25]], "noise_square", 0.1],
	"crack": [[[160.0, 160.0, 0.03], [220.0, 120.0, 0.06], [140.0, 90.0, 0.05]], "noise_square", 0.28],
	"fall": [[[400.0, 80.0, 0.30]], "noise_square", 0.2],
}

## Sons que so existem gravados (pedido 2026-12-21, tools/audio/efeitos_partes/): o "voltar" do
## menu, os passos por tipo de chao e as vozes dos chefes. Sem sintese de reserva.
const SO_GRAVADOS: Array[String] = ["back",
	"passo_grama_1", "passo_grama_2", "passo_lama_1", "passo_lama_2", "passo_pedra_1", "passo_pedra_2",
	"passo_madeira_1", "passo_madeira_2", "passo_tapete_1", "passo_tapete_2",
	"jacare_rugido", "jacare_bolhas", "jacare_rosnado", "jacare_rabo", "jacare_mergulho", "jacare_dor",
	"jacare_gemido", "rei_grito", "rei_aviso", "rei_garras", "rei_dor", "barril_aviso", "barril_quebra",
	"sino"]

static var _cache: Dictionary = {}


## Carrega ou sintetiza todos os sons de uma vez (Game._ready), para o primeiro de cada um nao travar o jogo.
static func aquecer() -> void:
	for n: String in RECEITAS:
		get_stream(n)
	for n in SO_GRAVADOS:
		get_stream(n)


static func get_stream(sfx_name: String) -> AudioStreamWAV:
	if not _cache.has(sfx_name):
		_cache[sfx_name] = _make(sfx_name)
	return _cache[sfx_name]


static func caminho_do_efeito(sfx_name: String) -> String:
	return EFEITOS_DIR % sfx_name


static func _make(sfx_name: String) -> AudioStreamWAV:
	var caminho := caminho_do_efeito(sfx_name)
	if ResourceLoader.exists(caminho):
		return load(caminho) as AudioStreamWAV
	if not RECEITAS.has(sfx_name):
		push_warning("Sfx: som desconhecido '%s' (esperado uma chave de RECEITAS ou um WAV em assets/audio/efeitos)" % sfx_name)
		return _build([[440.0, 440.0, 0.05]], "square", 0.1)
	var receita: Array = RECEITAS[sfx_name]
	return _build(receita[0], receita[1], receita[2])


static func _build(segments: Array, wave: String, volume: float) -> AudioStreamWAV:
	var total := 0
	for seg: Array in segments:
		total += int(seg[2] * RATE)
	var pcm := PackedByteArray()
	pcm.resize(total * 2)

	var rng := RandomNumberGenerator.new()
	rng.seed = 1234  # mesmo "ruido" sempre
	var i := 0
	var phase := 0.0
	for seg: Array in segments:
		var n := int(seg[2] * RATE)
		var dur: float = seg[2]
		for k in n:
			var t := float(k) / RATE
			var freq := lerpf(seg[0], seg[1], float(k) / n)
			phase = fmod(phase + freq / RATE, 1.0)
			var s := _onda(wave, phase, rng)
			# Ataque e soltura curtos em cada trecho (sem estalos).
			var env := minf(1.0, t / 0.004) * minf(1.0, (dur - t) / 0.02)
			pcm.encode_s16(i * 2, int(clampf(s * env * volume, -1.0, 1.0) * 32767.0))
			i += 1

	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = RATE
	stream.stereo = false
	stream.data = pcm
	return stream


## Amostra (-1..1) da onda 'wave' na fase 0..1 ("noise_square" sorteia o ruido em rng).
static func _onda(wave: String, phase: float, rng: RandomNumberGenerator) -> float:
	match wave:
		"square":
			return 1.0 if phase < 0.5 else -1.0
		"triangle":
			return 4.0 * absf(phase - 0.5) - 1.0
		"noise_square":
			return (0.6 if phase < 0.5 else -0.6) + rng.randf_range(-0.4, 0.4)
	return 0.0
