class_name PuloUi
extends RefCounted
## O pulinho das pecas do HUD (flor do contador, pena da faixa): sobe, cai, afunda 1 px e
## assenta, em 16 quadros e sempre em pixels inteiros.

const ALTURAS: Array[int] = [0, -1, -2, -3, -3, -3, -2, -1, 0, 1, 1, 0, -1, -1, 0, 0]
const DURACAO_MS := 480


## Quadro do pulo (0..15) 'ms' depois de comecar; -1 = nao esta pulando.
static func quadro(ms: int) -> int:
	if ms < 0 or ms >= DURACAO_MS:
		return -1
	return floori(ms * ALTURAS.size() / float(DURACAO_MS))


## Deslocamento vertical (px) 'ms' depois de comecar.
static func altura(ms: int) -> int:
	var q := quadro(ms)
	return 0 if q < 0 else ALTURAS[q]
