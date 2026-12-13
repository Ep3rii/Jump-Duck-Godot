class_name CoracoesCutsceneFinal
extends RefCounted
## Coracoes da cutscene final, na camada de cima: o coracaozinho quando a Pata ve o pato e o
## coracao grande quando os dois se encontram (cresce, bate e desbota em quadriculado).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Roteiro := preload("res://scripts/cutscenes/cutscene_final/roteiro_final.gd")
## Depois de crescido o coracao grande bate trocando de tamanho, nunca ampliando por codigo.
const BATIDA := [15, 15, 13, 14, 15, 15, 15, 15]

var _relogio: RelogioCutscene
var _pata: PataCutsceneFinal


func _init(relogio: RelogioCutscene, pata: PataCutsceneFinal) -> void:
	_relogio = relogio
	_pata = pata


func desenhar(ci: CanvasItem) -> void:
	var t := _relogio.t
	if t > Roteiro.T_CORACAOZINHO and t < Roteiro.T_CORACAOZINHO_FIM:
		var p := _relogio.fase(Roteiro.T_CORACAOZINHO, Roteiro.T_CORACAOZINHO_FIM)
		_coracaozinho(ci, Vector2(_pata.x(), Roteiro.FLOOR_Y - 30 - p * 14.0), 1.0 - p)
	if t <= Roteiro.T_PATA_CHEGA:
		return
	var cresce := _relogio.fase(Roteiro.T_PATA_CHEGA, Roteiro.T_OLHAM_O_SOL)
	var meio := (Roteiro.DUCK_STOP_X + Roteiro.PATA_STOP_X) * 0.5
	var alfa := 1.0 if t < Roteiro.T_CORACAO_SOME else 1.0 - _relogio.fase(Roteiro.T_CORACAO_SOME, Roteiro.T_SOL_POSTO)
	var batida := t - Roteiro.T_OLHAM_O_SOL if cresce >= 1.0 else -1.0
	_coracao_grande(ci, Vector2(meio, Roteiro.FLOOR_Y - 34 - cresce * 10.0), cresce, alfa, batida)


## Coracaozinho (a mesma arte do HUD, 16x16, 1:1) centrado em c.
static func _coracaozinho(ci: CanvasItem, c: Vector2, alfa: float) -> void:
	Sprites.draw_frame(ci, "coracao", Rect2(floorf(c.x - 8.0), floorf(c.y - 8.0), 16, 16), 0,
		Color(1, 1, 1, alfa))


## Coracao grande crescendo (p de 0 a 1): o sprite coracao_grande (16 tamanhos de 32x32, sempre
## 1:1), quadro = p * 15. Depois de crescido (batida >= 0, em segundos) bate pela tabela BATIDA.
static func _coracao_grande(ci: CanvasItem, c: Vector2, p: float, alfa: float, batida: float) -> void:
	var q := clampi(int(p * 15.0), 0, 15)
	if batida >= 0.0:
		q = BATIDA[int(batida * 8.0) % BATIDA.size()]
	Sprites.draw_coracao_grande(ci, c.floor(), q, Color(1, 1, 1, alfa))
