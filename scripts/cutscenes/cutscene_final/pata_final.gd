class_name PataCutsceneFinal
extends RefCounted
## A Pata na cutscene final (pata.png, TiraPata): parada, pulo alegre quando ve o pato, andando,
## feliz, recebe o buque (abraca e fica balancando) e parada olhando o sol. Com a tira antiga (48
## quadros) usa so parada/andando/feliz e o pulinho por codigo.

const Roteiro := preload("res://scripts/cutscenes/cutscene_final/roteiro_final.gd")
## Pulinhos pintados: quantos px o quadro sobe em cada quadro do bloco (revisao_08_cutscene.py).
const SALTO_FELIZ := [0, 0, 1, 2, 4, 5, 4, 2, 1, 0, 0, 1, 3, 4, 2, 0]
const SALTO_PULO := [0, 0, 0, 0, 2, 5, 8, 10, 10, 9, 7, 4, 1, 0, 0, 0]

var _relogio: RelogioCutscene


func _init(relogio: RelogioCutscene) -> void:
	_relogio = relogio


func x() -> float:
	return lerpf(Roteiro.PATA_START_X, Roteiro.PATA_STOP_X, _relogio.fase(Roteiro.T_PATA_ANDA, Roteiro.T_PATA_CHEGA))


## Olha para o pato; depois para o sol.
func olha_esquerda() -> bool:
	return _relogio.t < Roteiro.T_OLHAM_O_SOL


## x = quadro, y = px que o quadro sobe (pulos pintados).
func quadro() -> Vector2i:
	var t := _relogio.t
	var nova := TiraPata.tira_nova()
	var q := TiraPata.PARADA + int(t * 8.0) % 16
	if t > Roteiro.T_PATA_PULA and t < Roteiro.T_PATA_PULA_FIM:
		return _quadro_pulo(nova, q)
	if t > Roteiro.T_PATA_ANDA and t < Roteiro.T_PATA_CHEGA:
		return Vector2i(TiraPata.ANDANDO + int(t * 20.0) % 16, 0)
	if nova and t >= Roteiro.T_ENTREGA and t < Roteiro.T_OLHAM_O_SOL:
		return Vector2i(TiraPata.quadro_recebe(t - Roteiro.T_ENTREGA), 0)
	if t > Roteiro.T_PATA_CHEGA and t < Roteiro.T_FELIZ_FIM:
		var f := int(t * 16.0) % 16
		return Vector2i(TiraPata.FELIZ + f, SALTO_FELIZ[f] if nova else 0)
	return Vector2i(q, 0)


## A pata desenhada pelos pes (draw_bicho poe o pivo no ponto do deslocamento).
func desenhar(ci: CanvasItem, d: int) -> void:
	var pq := quadro()
	var pos := Vector2(floorf(x()), Roteiro.FLOOR_Y - pq.y)
	LuzPoente.desenhar_tira(ci, TiraPata.ARTE, pq.x, TiraPata.n_quadros(), TiraPata.PIVO, olha_esquerda(), pos, d)


## Pulo alegre ao ver o pato: pintado na tira nova, por codigo na antiga (parada subindo).
func _quadro_pulo(nova: bool, parada: int) -> Vector2i:
	var k := _relogio.fase(Roteiro.T_PATA_PULA, Roteiro.T_PATA_PULA_FIM)
	if nova:
		var i := clampi(int(k * 16.0), 0, 15)
		return Vector2i(TiraPata.PULO + i, SALTO_PULO[i])
	return Vector2i(parada, int(floorf(sin(k * PI) * 8.0)))
