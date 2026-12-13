class_name CasalCutsceneFinal
extends RefCounted
## O casal de bico encostado no fim da cutscene final (casal_final.png: 16 quadros de 36x16, o
## pato tirado de pato_parado). O pato tem os pes em x = 8 e a Pata em x = 26 do quadro, os mesmos
## 18 px de DUCK_STOP_X a PATA_STOP_X. Entra quando os dois se viram um para o outro.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Roteiro := preload("res://scripts/cutscenes/cutscene_final/roteiro_final.gd")
const ARTE := "casal_final"

var _relogio: RelogioCutscene


func _init(relogio: RelogioCutscene) -> void:
	_relogio = relogio


func visivel() -> bool:
	return _relogio.t >= Roteiro.T_CASAL and Sprites.has_art(ARTE)


## O pato com os pes em x = 8 do quadro, no lugar dele (pivo zero: o canto de cima/esquerda do
## quadro de 36x16 fica em 'pos').
func desenhar(ci: CanvasItem, d: int) -> void:
	var q := int((_relogio.t - Roteiro.T_CASAL) * 10.0) % 16
	var pos := Vector2(floorf(Roteiro.DUCK_STOP_X) - 8.0, Roteiro.FLOOR_Y - 15.0)
	LuzPoente.desenhar_tira(ci, ARTE, q, 16, Vector2.ZERO, false, pos, d)
