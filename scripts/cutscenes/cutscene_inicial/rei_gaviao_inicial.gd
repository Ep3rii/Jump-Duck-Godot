class_name ReiGaviaoCutsceneInicial
extends RefCounted
## O Rei Gaviao na cutscene inicial: mergulha, agarra a Pata pelas costas, sobe, paira provocando
## o pato e voa para a torre. Arte: chefe_gaviao.png, a mesma tira do chefe (TiraGaviao: 192
## quadros de 48 por linha, 5 linhas de dano; aqui so a linha 0). Blocos, tamanho do quadro e
## pivo vem de la (B_VOO, B_GRITO, B_MERGULHO, quadro_arte(), n_quadros(), pivo()): refazer a
## arte nao desalinha a cutscene.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Roteiro := preload("res://scripts/cutscenes/cutscene_inicial/roteiro_inicial.gd")

const ARTE := TiraGaviao.ARTE
const INICIO := Vector2(430, -40)
const PAIRA := Vector2(232, 92)  # pairando para provocar o pato
const SAIDA := Vector2(340, -60)  # para o alto, rumo a torre ao fundo (a direita)
## Ponto das garras (onde ele segura a Pata pelas costas), a partir do centro do gaviao olhando
## para a ESQUERDA (como na hora de agarrar); virado para a direita o x troca de sinal (garras()).
const GARRAS := Vector2(-4, 9)

var _relogio: RelogioCutscene


func _init(relogio: RelogioCutscene) -> void:
	_relogio = relogio


## Desce vindo da direita e paira olhando o pato (esquerda); sobe indo para a torre (direita).
func olha_esquerda() -> bool:
	return _relogio.t < Roteiro.T_VOA


func garras() -> Vector2:
	return GARRAS if olha_esquerda() else Vector2(-GARRAS.x, GARRAS.y)


func posicao() -> Vector2:
	var t := _relogio.t
	var alvo := _ponto_de_agarre()
	if t < Roteiro.T_AGARRA:
		var k := _relogio.fase(Roteiro.T_MERGULHO, Roteiro.T_AGARRA)
		return INICIO.lerp(alvo, k * k).floor()  # mergulho acelerando
	if t < Roteiro.T_SOBE:
		return alvo  # agarra (asas abertas, gritando)
	if t < Roteiro.T_VOA:
		var k2 := _relogio.fase(Roteiro.T_SOBE, Roteiro.T_PAIRA)
		var p := alvo.lerp(PAIRA, 1.0 - (1.0 - k2) * (1.0 - k2))
		p.y += sin(t * 5.0) * 2.0 * k2  # paira batendo as asas
		return p.floor()
	var s := _relogio.fase(Roteiro.T_VOA, Roteiro.T_VOA + 2.4)
	var q := PAIRA.lerp(SAIDA, s)
	q.y -= sin(s * PI) * 24.0  # sobe em arco
	return q.floor()


func desenhar(ci: CanvasItem) -> void:
	var t := _relogio.t
	if t < Roteiro.T_MERGULHO or t > Roteiro.T_VOA + 2.5:
		return
	var tex := Sprites.art(ARTE)
	if tex == null:
		return
	var tam := TiraGaviao.quadro_arte()
	var q := posmod(_quadro(), TiraGaviao.n_quadros())
	var pivo := TiraGaviao.pivo()
	ci.draw_set_transform(posicao(), 0.0, Vector2(-1, 1) if olha_esquerda() else Vector2.ONE)
	ci.draw_texture_rect_region(tex, Rect2(-pivo, Vector2(tam.x, tam.y)), Rect2(q * tam.x, 0, tam.x, tam.y))
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## Desce ate as garras ficarem nas costas da Pata (ela olha para a esquerda, para o pato).
func _ponto_de_agarre() -> Vector2:
	var pega := TiraPata.PIVO_AGARRADA - TiraPata.PIVO
	pega.x = -pega.x
	return Vector2(Roteiro.DUCK_STOP + Roteiro.PATA_GAP, Roteiro.FLOOR_Y) + pega - GARRAS


func _quadro() -> int:
	var t := _relogio.t
	if t < Roteiro.T_AGARRA:
		return TiraGaviao.B_MERGULHO + _quadro_mergulho()
	if t < Roteiro.T_SOBE or (t > Roteiro.T_PAIRA + 0.4 and t < Roteiro.T_PAIRA + 1.4):
		return TiraGaviao.B_GRITO + int(t * 16.0) % 16  # grito
	return TiraGaviao.B_VOO + int(t * 14.0) % 16  # voo


## Mergulho: a entrada (asa fechando) toca uma vez e o resto repete o laco, como em
## MergulhoGaviao.quadro_mergulho (entrada de 8 quadros na tira nova, 12 na antiga).
func _quadro_mergulho() -> int:
	var k := int(_relogio.fase(Roteiro.T_MERGULHO, Roteiro.T_AGARRA) * 12.0)
	var entrada := 8 if TiraGaviao.n_quadros() >= TiraGaviao.QUADROS else 12
	if k >= entrada:
		k = entrada + (k - entrada) % (16 - entrada)
	return k
