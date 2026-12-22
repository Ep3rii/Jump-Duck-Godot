class_name AvesSoltasCutscene
extends RefCounted
## As aves que o pato soltou na fase 10 passam ao fundo da cena final, atras da torre e do casal (decisao do
## dono, 2026-12-22). So desenho: a cena continua igual.

const Roteiro := preload("res://scripts/cutscenes/cutscene_final/roteiro_final.gd")

const ARTES: Array[String] = ["ave_branca", "ave_azul"]
const QUANTAS := 14
const BANDO := Vector2(120.0, 40.0)  # px que o bando ocupa
const VELOCIDADE := 60.0  # px/s
## Cada passagem: (segundo em que entra, px abaixo do alto da tela). Sempre para a direita, como a arte olha.
const PASSAGENS: Array[Vector2] = [Vector2(5.0, 18.0), Vector2(12.5, 30.0)]

var _relogio: RelogioCutscene


func _init(relogio: RelogioCutscene) -> void:
	_relogio = relogio


## Quantas passagens ja comecaram.
func passagens_vistas() -> int:
	return PASSAGENS.filter(func(passagem: Vector2) -> bool: return _relogio.t >= passagem.x).size()


func desenhar(ci: CanvasItem) -> void:
	for passagem: Vector2 in PASSAGENS:
		var t := _relogio.t - passagem.x
		if t < 0.0:
			continue
		var area := Rect2(Vector2(Roteiro.ESQ - BANDO.x, Roteiro.CAM_POS.y + passagem.y), BANDO)
		Revoada.desenhar(ci, ARTES, area, QUANTAS, Vector2(VELOCIDADE, -1.5), t)
