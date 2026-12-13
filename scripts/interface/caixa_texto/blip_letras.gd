class_name BlipLetras
extends RefCounted
## "Blip" curto das letras da maquina de escrever (onda quadrada de 35 ms, caindo de tom),
## sintetizado uma vez e guardado (o AudioJogo toca).

static var _blip: AudioStreamWAV


static func stream() -> AudioStreamWAV:
	if _blip != null:
		return _blip
	var rate := 22050
	var dur := 0.035
	var n := int(rate * dur)
	var amostras := PackedByteArray()
	amostras.resize(n * 2)
	var fase := 0.0
	for k in n:
		var t := float(k) / rate
		var freq := lerpf(980.0, 720.0, float(k) / n)
		fase = fmod(fase + freq / rate, 1.0)
		var s := 1.0 if fase < 0.5 else -1.0
		var env := minf(1.0, t / 0.003) * minf(1.0, (dur - t) / 0.015)
		amostras.encode_s16(k * 2, int(clampf(s * env * 0.09, -1.0, 1.0) * 32767.0))
	_blip = AudioStreamWAV.new()
	_blip.format = AudioStreamWAV.FORMAT_16_BITS
	_blip.mix_rate = rate
	_blip.stereo = false
	_blip.data = amostras
	return _blip
