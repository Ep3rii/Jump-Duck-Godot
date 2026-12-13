extends RefCounted
## Musica tensa do climax do fim da fase 9 (o Rei passa e o portao do topo), sintetizada em
## codigo como os efeitos (sfx.gd): laco de 4 compassos a 128 bpm (7,5 s) em re menor.
##   - baixo (triangulo) em colcheias, rondando o re com meio tom acima e abaixo (re-mib, re-fa,
##     sib-la, la-do#-re-mib) e voltando sem emenda;
##   - melodia (quadrada fina, 25%) em notas longas com vibrato: re, do#, mib, re, fa, mi, do#;
##   - bumbo de "coracao" (tum-tum) no 1 e no "e" do 2, caixa de ruido no 2 e no 4.
## Uso: Game.audio.musica_tensa(true) (game.gd toca num AudioStreamPlayer proprio, em laco).

const RATE := 22050
const BPM := 128.0
const COMPASSOS := 4
const VOLUME := 0.55

## Baixo: 8 colcheias por compasso, semitons a partir do re2 (73,42 Hz).
const BAIXO := [
	[0, 0, 0, 0, 1, 1, 0, 0],
	[0, 0, 0, 0, 3, 3, 1, 1],
	[-4, -4, -4, -4, -5, -5, -4, -4],
	[-5, -5, -5, -5, -1, -1, 0, 1],
]
## Melodia: [semitom a partir do re5 (587,33 Hz), batidas] em sequencia (16 batidas no total).
const MELODIA := [[0, 2], [-1, 2], [1, 2], [0, 2], [3, 3], [2, 1], [-1, 4]]

static var _stream: AudioStreamWAV = null


static func stream() -> AudioStreamWAV:
	if _stream == null:
		_stream = _gera()
	return _stream


static func _semitom(base: float, s: int) -> float:
	return base * pow(2.0, s / 12.0)


static func _gera() -> AudioStreamWAV:
	var batida := 60.0 / BPM
	var total := int(round(batida * 4.0 * COMPASSOS * RATE))
	var colcheia := batida * 0.5
	var mix := PackedFloat32Array()
	mix.resize(total)
	# baixo (triangulo), nota a nota
	var fase := 0.0
	for c in COMPASSOS:
		for k in 8:
			var f := _semitom(73.42, BAIXO[c][k])
			var i0 := int((c * 8 + k) * colcheia * RATE)
			var n := int(colcheia * RATE)
			for j in n:
				if i0 + j >= total:
					break
				var t := float(j) / RATE
				var env := minf(1.0, t / 0.004) * (1.0 - 0.35 * float(j) / n)
				env *= minf(1.0, (colcheia - t) / 0.02)
				fase = fmod(fase + f / RATE, 1.0)
				var tri := 4.0 * absf(fase - 0.5) - 1.0
				mix[i0 + j] += tri * env * 0.42
	# melodia (quadrada 25% com vibrato), notas ligadas
	var b0 := 0.0
	var fase2 := 0.0
	for nota: Array in MELODIA:
		var f2 := _semitom(587.33, nota[0])
		var dur: float = nota[1] * batida
		var i1 := int(b0 * batida * RATE)
		var n2 := int(dur * RATE)
		for j in n2:
			if i1 + j >= total:
				break
			var t2 := float(j) / RATE
			var vib := 1.0 + 0.006 * sin(TAU * 5.5 * t2) * minf(1.0, t2 / 0.4)
			fase2 = fmod(fase2 + f2 * vib / RATE, 1.0)
			var q := 1.0 if fase2 < 0.25 else -1.0
			var env2 := minf(1.0, t2 / 0.03) * minf(1.0, (dur - t2) / 0.06)
			env2 *= 0.8 + 0.2 * sin(TAU * 3.0 * t2)  # tremulo leve
			mix[i1 + j] += q * env2 * 0.075
		b0 += float(nota[1])
	# percussao
	var rng := RandomNumberGenerator.new()
	rng.seed = 1977
	for b in 4 * COMPASSOS:
		var ib := int(b * batida * RATE)
		var no_compasso := b % 4
		if no_compasso == 0:
			_bumbo(mix, ib, 1.0)
		elif no_compasso == 1:
			_bumbo(mix, ib + int(colcheia * RATE), 0.75)  # tum-tum do coracao
			_caixa(mix, ib, rng)
		elif no_compasso == 3:
			_caixa(mix, ib, rng)
		# chimbal bem baixinho nos contratempos
		_chimbal(mix, ib + int(colcheia * RATE), rng)
	var data := PackedByteArray()
	data.resize(total * 2)
	for i in total:
		data.encode_s16(i * 2, int(clampf(mix[i] * VOLUME, -1.0, 1.0) * 32767.0))
	var s := AudioStreamWAV.new()
	s.format = AudioStreamWAV.FORMAT_16_BITS
	s.mix_rate = RATE
	s.stereo = false
	s.data = data
	s.loop_mode = AudioStreamWAV.LOOP_FORWARD
	s.loop_begin = 0
	s.loop_end = total
	return s


## Bumbo: seno caindo de 110 para 40 Hz em 0,14 s.
static func _bumbo(mix: PackedFloat32Array, i0: int, forca: float) -> void:
	var n := int(0.14 * RATE)
	var fase := 0.0
	for j in n:
		if i0 + j >= mix.size():
			return
		var k := float(j) / n
		fase += lerpf(110.0, 40.0, k) / RATE
		mix[i0 + j] += sin(TAU * fase) * (1.0 - k) * (1.0 - k) * 0.55 * forca


## Caixa: ruido curto com corpo de 180 Hz.
static func _caixa(mix: PackedFloat32Array, i0: int, rng: RandomNumberGenerator) -> void:
	var n := int(0.09 * RATE)
	for j in n:
		if i0 + j >= mix.size():
			return
		var k := float(j) / n
		var corpo := sin(TAU * 180.0 * j / RATE) * 0.4
		mix[i0 + j] += (rng.randf_range(-1.0, 1.0) * 0.6 + corpo) * (1.0 - k) * 0.16


static func _chimbal(mix: PackedFloat32Array, i0: int, rng: RandomNumberGenerator) -> void:
	var n := int(0.025 * RATE)
	for j in n:
		if i0 + j >= mix.size():
			return
		mix[i0 + j] += rng.randf_range(-1.0, 1.0) * (1.0 - float(j) / n) * 0.05
