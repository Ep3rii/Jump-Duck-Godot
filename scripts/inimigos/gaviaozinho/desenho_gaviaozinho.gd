class_name DesenhoGaviaozinho
extends RefCounted
## Desenho do gaviaozinho: voo/volta batendo as asas (devagar), o ataque pela tira propria
## (preparo, investida, recuperacao, 16 quadros cada), a derrota e o "!" de quando ele vai
## avistando o pato. Tudo pintado: nada de tingir.
## Arte: gaviaozinho.png (quadros de 27x29: voo 0-15, rasante 16-31 (sem uso desde a investida),
## grito 32-47, derrota 48-63; tools/arte/revisao_02_inimigos.py), gaviaozinho_ataque.png (mesma
## janela e pivo: preparo 0-15, investida 16-31, recuperacao 32-47;
## tools/arte/revisao_33_gaviaozinho.py) e exclamacao.png (o "!": surge 0-3, treme 4-11, some
## 12-15; tools/arte/revisao_08_cutscene.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const ARTE := "gaviaozinho"
## Quadro da arte nova (27x29: cabe a asa no alto, as garras e o rodopio sem cortar); o numero de
## quadros sai da largura da tira. A arte antiga tinha 32 quadros de 23x19.
const QUADRO_W := 27.0
const QUADRO_H := 29
const QUADRO_W_ANTIGO := 23.0
const RASANTE := 16
const GRITO := 32
const DERROTA := 48
const PIVO := Vector2(13, 14)  # meio do corpo, no quadro (px do jogo)
const PIVO_ANTIGO := Vector2(10, 10)
## Tira do ataque (revisao_33): 48 quadros na mesma janela 27x29 e com o mesmo PIVO.
const ARTE_ATAQUE := "gaviaozinho_ataque"
const ATAQUE_QUADROS := 48
const PREPARO := 0
const INVESTIDA := 16
const RECUPERACAO := 32

var _corpo: CorpoGaviaozinho
var _ataque: AtaqueGaviaozinho


func _init(corpo: CorpoGaviaozinho, ataque: AtaqueGaviaozinho) -> void:
	_corpo = corpo
	_ataque = ataque


static func quadros_tira() -> int:
	var tira := Sprites.art(ARTE)
	var w := QUADRO_W if tira.get_height() >= QUADRO_H else QUADRO_W_ANTIGO
	return maxi(1, int(round(tira.get_width() / w)))


## Primeiro quadro do bloco de derrota (contrato do Enemy); -1 = arte antiga sem ele.
static func derrota_inicio() -> int:
	return DERROTA if quadros_tira() >= DERROTA + 16 else -1


## derrota_quadro: Enemy.derrota_quadro (0..15) enquanto a derrota toca.
func desenhar(ci: CanvasItem, derrota_quadro: int) -> void:
	var n := quadros_tira()
	var pivo := PIVO if n >= DERROTA + 16 else PIVO_ANTIGO
	var arte := ARTE
	var q := int(_corpo.anim * 16.0 / 36.0) % 16
	var parte := _parte_do_ataque()
	var tq := _quadro_da_parte()
	if _corpo.derrotado:
		q = DERROTA + derrota_quadro
	elif parte >= 0 and Sprites.has_art(ARTE_ATAQUE):
		arte = ARTE_ATAQUE
		q = parte + tq
		n = ATAQUE_QUADROS
		pivo = PIVO
	elif parte >= 0:
		q = _quadro_sem_tira_do_ataque(parte, tq, n)
	Sprites.draw_bicho(ci, arte, q, n, pivo, _corpo.dir < 0)
	_desenhar_alerta(ci)


## Primeiro quadro da parte do ataque na tira do ataque; -1 = fora do ataque.
func _parte_do_ataque() -> int:
	match _corpo.state:
		"preparo":
			return PREPARO
		"investida":
			return INVESTIDA
		"recuperacao":
			return RECUPERACAO
	return -1


## Quadro (0..15) dentro da parte do ataque atual.
func _quadro_da_parte() -> int:
	match _corpo.state:
		"preparo":
			return _quadro_parte(_corpo.timer, AtaqueGaviaozinho.PREPARO_T)
		"investida":
			return _quadro_parte(_corpo.timer, _ataque.duracao_investida)
		"recuperacao":
			return _quadro_parte(_corpo.timer, AtaqueGaviaozinho.RECUPERA_T)
	return 0


## Sem a tira do ataque (arte antiga): grito no preparo, rasante na investida.
static func _quadro_sem_tira_do_ataque(parte: int, tq: int, n: int) -> int:
	if parte == PREPARO and n >= GRITO + 16:
		return GRITO + tq
	if parte == INVESTIDA:
		return RASANTE + tq
	return tq


## Quadro (0..15) de uma parte do ataque que dura 'dur' quadros de fisica: cada desenho aparece
## pelo menos 1 quadro (dur >= 16) e o ultimo fica ate o fim.
static func _quadro_parte(tempo: int, dur: int) -> int:
	return clampi(int(float(tempo) * 16.0 / maxf(1.0, float(dur))), 0, 15)


## O "!" em cima da cabeca: surge e treme enquanto ele vai avistando (0..11) e some no comeco do
## preparo (12..15).
func _desenhar_alerta(ci: CanvasItem) -> void:
	if _corpo.derrotado or not Sprites.has_art("exclamacao"):
		return
	var qe := -1
	if _corpo.state == "voo" and _corpo.avistar > 0.0:
		qe = clampi(int(_corpo.avistar / maxf(1.0, float(_corpo.tempo_avistar)) * 12.0), 0, 11)
	elif _corpo.state == "preparo" and _corpo.timer < 12:
		qe = 12 + int(_corpo.timer / 3.0)
	if qe >= 0:
		Sprites.draw_art(ci, "exclamacao", -8.0, -30.0, qe, 16)
