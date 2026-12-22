class_name HudChavesUi
extends RefCounted
## Chaves do HUD, embaixo dos coracoes: a dourada do Rei e uma de prata por chave no bolso (cabem 4).
## Icones proprios, menores que as chaves da fase (pedido do dono de 2026-12-22): ui/chaves_hud.png,
## tools/arte/revisao_61_chaves_hud.py.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const ARTE := "ui/chaves_hud"
const TAMANHO := Vector2(7.0, 10.0)
const PRATA := 0
const OURO := 1
const MARGEM_X := 5.0
const PASSO_X := 9.0
const PASSO_Y := 12.0
const VISIVEIS := 4

var _ci: CanvasItem
var _partida: Partida
var _progresso: ProgressoSalvo
var _estado: EstadoJogo


func _init(ci: CanvasItem, partida: Partida, progresso: ProgressoSalvo, estado: EstadoJogo) -> void:
	_ci = ci
	_partida = partida
	_progresso = progresso
	_estado = estado


## Devolve a proxima linha livre.
func desenha(row_y: float) -> float:
	var livre := row_y
	if mostra_chave_do_rei():
		_icone(OURO, Vector2(MARGEM_X, livre))
		livre += PASSO_Y
	if _partida.keys <= 0:
		return livre
	for i in mini(_partida.keys, VISIVEIS):
		_icone(PRATA, Vector2(MARGEM_X + i * PASSO_X, livre))
	return livre + PASSO_Y


## A chave dourada do Rei aparece so na Sala do Trono, a fase cuja saida ela libera (saida.gd).
func mostra_chave_do_rei() -> bool:
	return _progresso.chave_rei and _estado.current_level_name == ListaFases.FASE_DA_CHAVE_DOURADA


func _icone(quadro: int, canto: Vector2) -> void:
	_ci.draw_texture_rect_region(Sprites.art(ARTE), Rect2(canto, TAMANHO), Rect2(Vector2(quadro * TAMANHO.x, 0.0), TAMANHO))
