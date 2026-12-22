class_name ArenaFinalTeste
extends RefCounted
## Fase 10: a arena e a da luta final de antes, deslocada (tools/fases/topo_longo_partes/arena.py).
## ponto() converte uma coordenada da arena antiga para a da fase final.

const OX := 7856.0
const OY := 160.0


static func ponto(x: float, y: float) -> Vector2:
	return Vector2(x + OX, y + OY)
