class_name BichosFazendaCutscene
extends RefCounted
## Bichos da fazenda na cutscene inicial: pastam tranquilos; com a sombra do gaviao levam um susto
## e a galinha foge correndo. <bicho>.png e so o parado (16 quadros); o susto e a corrida sao
## tiras proprias (<bicho>_susto.png, galinha_corre.png: 16 quadros do mesmo tamanho). Reserva:
## tiras antigas com os blocos susto 32-47 e corre 48-63 na tira principal; sem nada disso, um
## pulinho por codigo.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Roteiro := preload("res://scripts/cutscenes/cutscene_inicial/roteiro_inicial.gd")

## [arte, x, largura do quadro, olha para a esquerda, foge correndo]
const BICHOS := [
	["galinha", 46.0, 16, false, true],
	["porco", 78.0, 24, false, false],
	["ovelha", 232.0, 24, true, false],
	["vaca", 340.0, 32, true, false],
]
const ARTE := 0
const X := 1
const LARGURA := 2
const OLHA_ESQUERDA := 3
const FOGE := 4

const BICHO_SUSTO := 32
const BICHO_CORRE := 48

## Pose de cada bicho, na ordem de preferencia: 1o as tiras proprias, depois os blocos 32-63 da
## tira principal (reserva), por fim o pulinho por codigo.
enum Pose { PARADO, CORRE_TIRA, CORRE_BLOCO, SUSTO_TIRA, SUSTO_BLOCO, PULINHO }
const FPS_POSE := {
	Pose.PARADO: 8.0, Pose.CORRE_TIRA: 20.0, Pose.CORRE_BLOCO: 20.0,
	Pose.SUSTO_TIRA: 16.0, Pose.SUSTO_BLOCO: 16.0, Pose.PULINHO: 20.0,
}
const BLOCO_POSE := {Pose.CORRE_BLOCO: BICHO_CORRE, Pose.SUSTO_BLOCO: BICHO_SUSTO}
const SUFIXO_POSE := {Pose.CORRE_TIRA: "_corre", Pose.SUSTO_TIRA: "_susto"}

var _relogio: RelogioCutscene


func _init(relogio: RelogioCutscene) -> void:
	_relogio = relogio


func desenhar(ci: CanvasItem) -> void:
	var t := _relogio.t
	var susto := t > Roteiro.T_SOMBRA + 0.6 and t < Roteiro.T_AGARRA + 1.0
	for bicho: Array in BICHOS:
		if not Sprites.has_art(bicho[ARTE]):
			continue
		_desenhar_bicho(ci, bicho, susto)


func _desenhar_bicho(ci: CanvasItem, bicho: Array, susto: bool) -> void:
	var t := _relogio.t
	var nome: String = bicho[ARTE]
	var fw: float = bicho[LARGURA]
	var x: float = bicho[X]
	var esquerda: bool = bicho[OLHA_ESQUERDA]
	var foge: bool = bicho[FOGE] and t > Roteiro.T_SOMBRA + 0.6
	var n := maxi(1, int(Sprites.art(nome).get_width() / fw))
	var pose := _pose(nome, n, foge, susto)
	var arte: String = nome + String(SUFIXO_POSE.get(pose, ""))
	var y := Roteiro.FLOOR_Y
	if pose == Pose.PULINHO:
		y -= floorf(absf(sin((t + x) * 9.0)) * 4.0)
	if arte != nome:
		n = maxi(1, int(Sprites.art(arte).get_width() / fw))
	var fh := float(Sprites.art(arte).get_height())
	if foge:
		x -= 90.0 * _relogio.fase(Roteiro.T_SOMBRA + 0.6, Roteiro.T_SOMBRA + 2.2)  # a galinha foge correndo
		esquerda = true
	var q := int(BLOCO_POSE.get(pose, 0)) + int(t * float(FPS_POSE[pose]) + x) % 16
	Sprites.draw_bicho(ci, arte, q, n, Vector2(floorf(fw * 0.5), fh - 1.0), esquerda,
		Color.WHITE, Vector2(floorf(x), y))


static func _pose(nome: String, n: int, foge: bool, susto: bool) -> Pose:
	if foge and Sprites.has_art(nome + "_corre"):
		return Pose.CORRE_TIRA
	if foge and n >= BICHO_CORRE + 16:
		return Pose.CORRE_BLOCO
	if susto and Sprites.has_art(nome + "_susto"):
		return Pose.SUSTO_TIRA
	if susto and n >= BICHO_SUSTO + 16:
		return Pose.SUSTO_BLOCO
	if susto:
		return Pose.PULINHO
	return Pose.PARADO
