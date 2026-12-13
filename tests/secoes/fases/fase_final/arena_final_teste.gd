class_name ArenaFinalTeste
extends RefCounted
## Fase 10: a arena e a da luta final de antes, deslocada (tools/fases/fases_torre.py).
## ponto() converte uma coordenada da arena antiga para a da fase final.

const OX := 1328.0
const OY := 32.0


static func ponto(x: float, y: float) -> Vector2:
	return Vector2(x + OX, y + OY)
