class_name BolhasJacare
extends Node2D
## Bolhas dos avisos do jacare gigante (salto e bote), num no filho dele na frente da agua
## (Z_BOLHAS): no proprio chefe elas ficariam atras do corpo e debaixo da agua, que as apagava.
## Em pixel art (cores da ENDESGA 32): aneis brancos de 5x5 e 3x3 com contorno escuro de 1 px
## (leem contra o ciano da superficie e o azul da agua), presos a grade, que sobem na frente do
## jacare e estouram na linha da agua (nunca passam dela). Na superficie, meias-bolhas que brotam
## e somem no ponto do salto. Com bolhas.png usa os quadros dela (mesmo caminho e mesmo ritmo).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const Z_BOLHAS := -479  # absoluto: logo na frente da Agua (-480), que cobriria as bolhas do aviso
const COR_BOLHA := Color("#2ce8f5")
const COR_BRILHO := Color("#ffffff")
const COR_CONTORNO_BOLHA := Color("#124e89")
const BOLHA_GRANDE: Array[Vector2i] = [Vector2i(1, 0), Vector2i(2, 0), Vector2i(3, 0), Vector2i(0, 1),
	Vector2i(4, 1), Vector2i(0, 2), Vector2i(4, 2), Vector2i(0, 3), Vector2i(4, 3), Vector2i(1, 4),
	Vector2i(2, 4), Vector2i(3, 4)]
const BOLHA_GRANDE_CONTORNO: Array[Vector2i] = [Vector2i(1, -1), Vector2i(2, -1), Vector2i(3, -1),
	Vector2i(0, 0), Vector2i(4, 0), Vector2i(-1, 1), Vector2i(5, 1), Vector2i(-1, 2), Vector2i(5, 2),
	Vector2i(-1, 3), Vector2i(5, 3), Vector2i(0, 4), Vector2i(4, 4), Vector2i(1, 5), Vector2i(2, 5),
	Vector2i(3, 5)]
const BOLHA_PEQUENA: Array[Vector2i] = [Vector2i(1, 0), Vector2i(0, 1), Vector2i(2, 1), Vector2i(1, 2)]
const BOLHA_PEQUENA_CONTORNO: Array[Vector2i] = [Vector2i(1, -1), Vector2i(0, 0), Vector2i(2, 0),
	Vector2i(-1, 1), Vector2i(3, 1), Vector2i(0, 2), Vector2i(2, 2), Vector2i(1, 3)]
## meia-bolha na linha da agua (base em y = 0, que fica na linha da agua): miolo ciano
const DOMO: Array[Vector2i] = [Vector2i(1, -2), Vector2i(0, -1), Vector2i(2, -1)]
const DOMO_MIOLO: Array[Vector2i] = [Vector2i(1, -1)]
const DOMO_CONTORNO: Array[Vector2i] = [Vector2i(1, -3), Vector2i(0, -2), Vector2i(2, -2),
	Vector2i(-1, -1), Vector2i(3, -1)]
## bolhas.png (lote de ambiente/particulas): linhas de 8 px de altura -- 0 pequena, 1 media,
## 2 grande, 16 quadros de 8x8 (subindo/balancando e, nos ultimos 4, estourando) -- e a linha 3
## com o domo de aviso em quadros de 16x8. Sem a peca (ou com outro formato), as listas de
## pixels acima continuam como reserva.
const BOLHAS := "bolhas"
const BOLHA_Q := 8.0

## Px abaixo da superficie a partir dos quais a cabeca subindo ja aparece (some a bolha).
const CABECA_FORA := 6.0

var _corpo: CorpoJacare


func _init(corpo: CorpoJacare) -> void:
	_corpo = corpo
	z_as_relative = false
	z_index = Z_BOLHAS
	visible = false


## Mostra as bolhas nos avisos; no aviso do bote elas sobem em cima da cabeca (a boca que vai
## abrir) so enquanto ela ainda esta debaixo d'agua: com a cabeca de fora, as bolhas ficavam
## desenhadas dentro da boca aberta.
func atualizar() -> void:
	var cabeca_submersa := _corpo.posicao.y > _corpo.surface() + CABECA_FORA
	visible = _corpo.state == "aviso" or (_corpo.state == "mordida_aviso" and cabeca_submersa)
	if not visible:
		return
	var meio_da_cabeca := roundf((CorpoJacare.CABECA_X + CorpoJacare.FOCINHO_X) * 0.5) * _corpo.dir
	position.x = meio_da_cabeca if _corpo.state == "mordida_aviso" else 0.0
	queue_redraw()


func _draw() -> void:
	var aviso := MordidaJacare.BITE_WARN_TIME if _corpo.state == "mordida_aviso" else NadoJacare.WARN_TIME
	var t := aviso - _corpo.timer
	var top := roundf(_corpo.water.surface_y() - _corpo.posicao.y)
	var arte := _bolhas_arte()
	if arte != null:
		_desenhar_com_arte(arte, t, top)
		return
	for i in 4:
		_bolha_reserva(i, t, top)
	# meias-bolhas na linha da agua, juntas no ponto do salto: cada uma brota e some por vez
	for j in 3:
		if int((t + j * 5) / 6.0) % 3 == 0:
			continue
		var o := Vector2(-9.0 + j * 7.0, top)
		_pixels(o, DOMO_CONTORNO, COR_CONTORNO_BOLHA)
		_pixels(o, DOMO, COR_BRILHO)
		_pixels(o, DOMO_MIOLO, COR_BOLHA)


func _pixels(o: Vector2, forma: Array[Vector2i], cor: Color) -> void:
	for c: Vector2i in forma:
		draw_rect(Rect2(o.x + c.x, o.y + c.y, 1, 1), cor)


## Bolha i da reserva em pixels: subindo, ou estourando na linha da agua.
func _bolha_reserva(i: int, t: int, top: float) -> void:
	var k := fposmod(t * 0.6 + i * 9.0, 30.0)
	var bx := roundf(-10.0 + i * 6.0 + sin((t + i * 7) * 0.3) * 1.0)
	var by := roundf(top + 22.0 - k)
	if by >= top + 3.0:
		_bolha_subindo(i % 2 == 1, bx, by)
	elif k < 26.0:
		_estouro(k, bx, top)


func _bolha_subindo(grande: bool, bx: float, by: float) -> void:
	var lado := 5.0 if grande else 3.0
	var o := Vector2(bx - floorf(lado * 0.5), by - lado)
	_pixels(o, BOLHA_GRANDE_CONTORNO if grande else BOLHA_PEQUENA_CONTORNO, COR_CONTORNO_BOLHA)
	_pixels(o, BOLHA_GRANDE if grande else BOLHA_PEQUENA, COR_BRILHO)
	if grande:
		draw_rect(Rect2(o.x + 1, o.y + 1, 1, 1), COR_BOLHA)


## Estouro na linha da agua: 4 pingos simetricos que se afastam e somem.
func _estouro(k: float, bx: float, top: float) -> void:
	var d := 2.0 if k < 24.0 else 3.0
	for v: Vector2 in [Vector2(-d, 0), Vector2(d, 0), Vector2(-1, -d + 1), Vector2(1, -d + 1)]:
		draw_rect(Rect2(bx + v.x, top - 1.0 + v.y, 1, 1), COR_BRILHO)


func _bolhas_arte() -> Texture2D:
	if not Sprites.has_art(BOLHAS):
		return null
	var t := Sprites.art(BOLHAS)
	if t == null or t.get_height() < BOLHA_Q * 2.0 or t.get_width() < BOLHA_Q * 16.0:
		return null
	return t


func _bolha_arte(t: Texture2D, linha: int, q: int, centro: Vector2) -> void:
	draw_texture_rect_region(t, Rect2(centro - Vector2(BOLHA_Q, BOLHA_Q) * 0.5, Vector2(BOLHA_Q, BOLHA_Q)),
		Rect2(posmod(q, 16) * BOLHA_Q, linha * BOLHA_Q, BOLHA_Q, BOLHA_Q))


## As mesmas bolhas do aviso com os quadros de bolhas.png (mesmo caminho e mesmo ritmo).
func _desenhar_com_arte(arte: Texture2D, t: int, top: float) -> void:
	for i in 4:
		var k := fposmod(t * 0.6 + i * 9.0, 30.0)
		var bx := roundf(-10.0 + i * 6.0 + sin((t + i * 7) * 0.3) * 1.0)
		var by := roundf(top + 22.0 - k)
		var linha := 1 if i % 2 == 1 else 0
		if by >= top + 3.0:
			# 2..11: subindo e balancando (0-1 = nascendo, so no fundo)
			var q := 2 + (int(t / 3.0) + i * 3) % 10 if k > 3.0 else int(k / 2.0)
			_bolha_arte(arte, linha, q, Vector2(bx, by - 3.0))
		elif k < 26.0:
			# estouro na linha da agua: os 4 ultimos quadros da tira
			_bolha_arte(arte, linha, 12 + clampi(int((k - 19.0) / 7.0 * 4.0), 0, 3), Vector2(bx, top - 2.0))
	_desenhar_domos_arte(arte, t, top)


## Meias-bolhas de bolhas.png (linha 3, quadros de 16x8): visivel 12 de cada 18 quadros (como a
## reserva); a vida do domo (brota, respira, estoura) acompanha essa janela.
func _desenhar_domos_arte(arte: Texture2D, t: int, top: float) -> void:
	var domos := int(arte.get_width() / (BOLHA_Q * 2.0))
	if arte.get_height() < BOLHA_Q * 4.0 or domos < 1:
		return
	for j in 3:
		var fase := fposmod(t + j * 5.0, 18.0) - 6.0
		if fase < 0.0:
			continue
		var o := Vector2(-9.0 + j * 7.0 - 6.0, top - BOLHA_Q)  # base do domo na linha da agua
		var q := mini(int(fase * 16.0 / 12.0), domos - 1)
		draw_texture_rect_region(arte, Rect2(o, Vector2(BOLHA_Q * 2.0, BOLHA_Q)),
			Rect2(q * BOLHA_Q * 2.0, BOLHA_Q * 3.0, BOLHA_Q * 2.0, BOLHA_Q))
