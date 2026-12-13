class_name DesenhoBichosAmbiente
extends RefCounted
## Desenho dos bichinhos do Ambiente (BichosAmbiente) com a arte 1:1 de
## tools/arte/revisao_12_ambiente.py (borboleta, libelula, vagalume: tiras de 16 quadros de 8x8,
## centro (4,4)); sem a arte, o desenho em codigo de reserva. A poeira da torre e so em codigo.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

## borboleta: linha 0 amarela, 1 laranja; libelula olha para a direita.
const ART_BORBOLETA := "ambiente/borboleta"
const ART_LIBELULA := "ambiente/libelula"
const ART_VAGALUME := "ambiente/vagalume"
## Ritmo dos lacos (quadros por segundo): asas mais rapidas que a luz do vaga-lume.
const FPS_BORBOLETA := 16.0
const FPS_LIBELULA := 32.0
const FPS_VAGALUME := 10.0
## Do centro do bicho ao canto do quadro de 8x8.
const CENTRO := Vector2(4, 4)

## Borboletas amarelas e laranjas (a branca sumia nas nuvens): asa e ponta da asa, corpo escuro.
const BUTTERFLY: Array = [[Color("#fee761"), Color("#feae34")], [Color("#feae34"), Color("#f77622")]]
const BUTTERFLY_BODY := Color("#3e2731")
## Borboleta em "V" (corpo em x = 0): asas abertas e fechadas (as duas para cima); as pontas
## das asas (BUTTERFLY_TIP_*) sao do tom mais forte, para ler como bicho ate em cima da nuvem.
const BUTTERFLY_OPEN: Array[Vector2i] = [Vector2i(-2, -1), Vector2i(2, -1), Vector2i(-2, 0),
	Vector2i(-1, 0), Vector2i(1, 0), Vector2i(2, 0), Vector2i(-1, 1), Vector2i(1, 1)]
const BUTTERFLY_TIP_OPEN: Array[Vector2i] = [Vector2i(-2, -2), Vector2i(2, -2), Vector2i(-1, -1),
	Vector2i(1, -1)]
const BUTTERFLY_SHUT: Array[Vector2i] = [Vector2i(-1, -1), Vector2i(1, -1)]
const BUTTERFLY_TIP_SHUT: Array[Vector2i] = [Vector2i(-1, -2), Vector2i(1, -2)]
const DRAGONFLY := Color("#0099db")
const DRAGONFLY_WING := Color("#c0cbdc")
## Cabeca (2 px de altura na frente do corpo de 5 px): da a forma de bicho, e nao de tracinho.
const DRAGONFLY_HEAD := Color("#124e89")
## Dois pares de asas (x para quem voa para a direita; espelha em x): erguidas e abertas.
const DRAGONFLY_WINGS_UP: Array[Vector2i] = [Vector2i(-2, -1), Vector2i(-2, -2), Vector2i(0, -1),
	Vector2i(0, -2)]
const DRAGONFLY_WINGS_OPEN: Array[Vector2i] = [Vector2i(-3, -1), Vector2i(-2, -1), Vector2i(0, -1),
	Vector2i(1, -1)]
## Poeira na luz da torre: pisca em degraus (clara -> apagada -> sumida), opaca e da paleta.
const DUST := Color("#ead4aa")
const DUST_DIM := Color("#c28569")
## Cores do vaga-lume de reserva (sem a arte): luz acesa e apagada, da paleta.
const VAGALUME := Color("#fee761")
const VAGALUME_FRACO := Color("#feae34")

var _arte_borboleta := false
var _arte_libelula := false
var _arte_vagalume := false


func _init() -> void:
	_arte_borboleta = Sprites.has_art(ART_BORBOLETA)
	_arte_libelula = Sprites.has_art(ART_LIBELULA)
	_arte_vagalume = Sprites.has_art(ART_VAGALUME)


## Desenha no 'canvas' os bichos de 'lista' (BichosAmbiente.lista) que estao no ar.
func desenhar(canvas: CanvasItem, lista: Array[Array], tempo: float, mapa: MapaSolidoAmbiente) -> void:
	for b in lista:
		var p: Vector2 = (b[BichosAmbiente.POS] as Vector2).floor()
		if p.x < -9999.0 or mapa.solido(p):
			continue
		_desenhar_bicho(canvas, p, b, tempo)


func _desenhar_bicho(canvas: CanvasItem, p: Vector2, b: Array, tempo: float) -> void:
	var t: float = b[BichosAmbiente.FASE]
	var para_esquerda := (b[BichosAmbiente.VEL] as Vector2).x < 0.0
	match b[BichosAmbiente.TIPO]:
		TipoAmbiente.Tipo.FAZENDA:
			_borboleta(canvas, p, t, tempo)
		TipoAmbiente.Tipo.BREJO:
			_vagalume(canvas, p, t, tempo, para_esquerda)
		TipoAmbiente.Tipo.LAGO:
			_libelula(canvas, p, t, tempo, para_esquerda)
		TipoAmbiente.Tipo.TORRE:
			_poeira(canvas, p, t, tempo)


func _borboleta(canvas: CanvasItem, p: Vector2, t: float, tempo: float) -> void:
	if _arte_borboleta:
		# 16 fases da batida de asa, cor por bicho (linha 0 ou 1)
		QuadroAmbiente.desenhar(canvas, ART_BORBOLETA, int(t) % 2, int(tempo * FPS_BORBOLETA + t * 5.0),
			p - CENTRO)
		return
	var aberta := int(tempo * 8.0 + t) % 2 == 0
	var cores: Array = BUTTERFLY[int(t) % 2]
	for a in (BUTTERFLY_OPEN if aberta else BUTTERFLY_SHUT):
		canvas.draw_rect(Rect2(p.x + a.x, p.y + a.y, 1, 1), cores[0])
	for a in (BUTTERFLY_TIP_OPEN if aberta else BUTTERFLY_TIP_SHUT):
		canvas.draw_rect(Rect2(p.x + a.x, p.y + a.y, 1, 1), cores[1])
	canvas.draw_rect(Rect2(p.x, p.y - (0 if aberta else 1), 1, 2 if aberta else 3), BUTTERFLY_BODY)


## A luz pulsa no tempo de cada bicho (com a arte, a tira de 16 quadros).
func _vagalume(canvas: CanvasItem, p: Vector2, t: float, tempo: float, para_esquerda: bool) -> void:
	if _arte_vagalume:
		QuadroAmbiente.desenhar(canvas, ART_VAGALUME, 0, int(tempo * FPS_VAGALUME + t * 7.0), p - CENTRO,
			para_esquerda)
		return
	var s := sin(tempo * 3.0 + t * 2.0)
	if s > 0.3:
		canvas.draw_rect(Rect2(p.x, p.y, 1, 1), VAGALUME)
	elif s > -0.2:
		canvas.draw_rect(Rect2(p.x, p.y, 1, 1), VAGALUME_FRACO)


## Libelula azul, olhando para onde voa (a arte olha para a direita).
func _libelula(canvas: CanvasItem, p: Vector2, t: float, tempo: float, para_esquerda: bool) -> void:
	if _arte_libelula:
		QuadroAmbiente.desenhar(canvas, ART_LIBELULA, 0, int(tempo * FPS_LIBELULA + t * 5.0), p - CENTRO,
			para_esquerda)
		return
	var flick := int(tempo * 20.0 + t) % 2 == 0
	var s := -1.0 if para_esquerda else 1.0
	for a in (DRAGONFLY_WINGS_UP if flick else DRAGONFLY_WINGS_OPEN):
		canvas.draw_rect(Rect2(p.x + a.x * s, p.y + a.y, 1, 1), DRAGONFLY_WING)
	canvas.draw_rect(Rect2(p.x - 3.0 if s > 0.0 else p.x - 1.0, p.y, 5, 1), DRAGONFLY)
	canvas.draw_rect(Rect2(p.x + 2.0 * s, p.y - 1.0, 1, 2), DRAGONFLY_HEAD)


## Poeira na luz: dois tons opacos e um tempo sumida, sem alfa.
static func _poeira(canvas: CanvasItem, p: Vector2, t: float, tempo: float) -> void:
	var s := sin(tempo * 2.0 + t * 3.0)
	if s > 0.2:
		canvas.draw_rect(Rect2(p.x, p.y, 1, 1), DUST)
	elif s > -0.5:
		canvas.draw_rect(Rect2(p.x, p.y, 1, 1), DUST_DIM)
