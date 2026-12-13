class_name HudCoracoesUi
extends RefCounted
## Coracoes (vida) no canto de cima/esquerda do HUD. coracao_hud.png (do lote dos itens): 3
## linhas de 16 quadros de 16x16: 0 ganhar, 1 perder, 2 pulsar (ultima vida). Ganhar/perder
## tocam uma vez quando a vida muda; a ultima vida pulsa em laco. coracao.png (2 quadros) fica
## como estado parado.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const CORACAO_HUD := "coracao_hud"
const CORACAO_FPS := 24.0
const LINHA_GANHAR := 0
const LINHA_PERDER := 1
const LINHA_PULSAR := 2

var _ci: CanvasItem
var _partida: Partida
var _vidas_antes := -1
var _coracao_anim: Dictionary = {}  # coracao -> [linha de coracao_hud, inicio em ms]


func _init(ci: CanvasItem, partida: Partida) -> void:
	_ci = ci
	_partida = partida


func desenha(now: int) -> void:
	_atualiza(now)
	var hud_ok := _arte_ok()
	for heart in _partida.max_lives:
		var cheio := heart < _partida.player_lives
		var dst := Rect2(4 + heart * 17, 3, 16, 16)
		var quadro := _quadro_animado(heart, cheio, now) if hud_ok else Vector2i(-1, 0)
		if quadro.x >= 0:
			var origem := Rect2(quadro.y * 16.0, quadro.x * 16.0, 16.0, 16.0)
			_ci.draw_texture_rect_region(Sprites.art(CORACAO_HUD), dst, origem)
			continue
		Sprites.draw_frame(_ci, "coracao", dst, 0 if cheio else 1)


## coracao_hud.png gravado com as 3 linhas (ganhar, perder, pulsar)?
func _arte_ok() -> bool:
	return Sprites.has_art(CORACAO_HUD) and Sprites.art(CORACAO_HUD).get_height() >= 48


## (linha, quadro) de coracao_hud.png para este coracao agora; linha -1 = coracao parado.
func _quadro_animado(heart: int, cheio: bool, now: int) -> Vector2i:
	var linha := -1
	var q := 0
	if _coracao_anim.has(heart):
		var a: Array = _coracao_anim[heart]
		q = int((now - int(a[1])) / 1000.0 * CORACAO_FPS)
		if q < 16:
			linha = a[0]
		else:
			_coracao_anim.erase(heart)
	if linha < 0 and cheio and _partida.player_lives == 1:
		linha = LINHA_PULSAR
		q = int(now / 1000.0 * CORACAO_FPS) % 16
	return Vector2i(linha, q)


## Compara a vida com a do quadro anterior e dispara ganhar/perder nos coracoes que mudaram.
func _atualiza(now: int) -> void:
	var v: int = _partida.player_lives
	if _vidas_antes < 0:
		_vidas_antes = v
	if v < _vidas_antes:
		for i in range(v, _vidas_antes):
			_coracao_anim[i] = [LINHA_PERDER, now]
	elif v > _vidas_antes:
		for i in range(_vidas_antes, v):
			_coracao_anim[i] = [LINHA_GANHAR, now]
	_vidas_antes = v
