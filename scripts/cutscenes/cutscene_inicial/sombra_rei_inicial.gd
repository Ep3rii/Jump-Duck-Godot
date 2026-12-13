class_name SombraReiCutscene
extends RefCounted
## A sombra do Rei Gaviao passando rapido pelo chao na cutscene inicial: sombra_gaviao.png (16
## quadros de 48x8, 193c3e em pontilhado, asas batendo); sem ela, faixas chapadas.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Roteiro := preload("res://scripts/cutscenes/cutscene_inicial/roteiro_inicial.gd")
const ARTE := "sombra_gaviao"
const DURACAO := 1.6
const COR_RESERVA := Color("#193c3e")
## Faixas da reserva: [linha abaixo do chao, largura].
const FAIXAS_RESERVA := [[-1.0, 30.0], [0.0, 52.0], [1.0, 70.0], [2.0, 70.0], [3.0, 50.0], [4.0, 26.0]]

var _relogio: RelogioCutscene


func _init(relogio: RelogioCutscene) -> void:
	_relogio = relogio


func desenhar(ci: CanvasItem) -> void:
	var t := _relogio.t
	if t < Roteiro.T_SOMBRA or t > Roteiro.T_SOMBRA + DURACAO:
		return
	var cx := floorf(lerpf(430.0, -110.0, _relogio.fase(Roteiro.T_SOMBRA, Roteiro.T_SOMBRA + DURACAO)))
	var chao_y := Roteiro.FLOOR_Y
	if Sprites.has_art(ARTE):
		Sprites.draw_art(ci, ARTE, cx - 24.0, chao_y, int(t * 16.0) % 16, 16)
		return
	for faixa: Array in FAIXAS_RESERVA:
		ci.draw_rect(Rect2(cx - faixa[1] * 0.5, chao_y + faixa[0], faixa[1], 1.0), COR_RESERVA)
