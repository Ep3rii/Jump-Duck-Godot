class_name CeuPoenteCutscene
extends RefCounted
## O fundo da cutscene final: o ceu do por do sol, as estrelas acendendo, o sol descendo, as
## montanhas e as nuvens, cada camada no degrau de luz da hora (LuzPoente).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Roteiro := preload("res://scripts/cutscenes/cutscene_final/roteiro_final.gd")

## Ceu de reserva (sem fundo/ceu_poente.png): faixas chapadas da Endesga 32 por degrau de luz.
const CEU_FAIXAS := [
	["#d77643", "#e4a672", "#feae34", "#fee761", "#ead4aa"],
	["#be4a2f", "#d77643", "#f77622", "#feae34", "#fee761"],
	["#b55088", "#e43b44", "#f77622", "#feae34", "#fee761"],
	["#68386c", "#b55088", "#e43b44", "#f6757a", "#feae34"],
	["#3a4466", "#68386c", "#b55088", "#e43b44", "#f6757a"],
	["#181425", "#262b44", "#3a4466", "#68386c", "#b55088"],
]
const ESTRELAS := 24
const ESTRELA := Color("#ffffff")
const ESTRELA_FRACA := Color("#8b9bb4")

var _relogio: RelogioCutscene


func _init(relogio: RelogioCutscene) -> void:
	_relogio = relogio


## Quanto o sol ja se pos (0 = alto, 1 = atras das montanhas).
func sunset() -> float:
	return _relogio.fase(Roteiro.T_PATA_ANDA, Roteiro.T_SOL_POSTO)


## sol: sunset() (o sol desce liso); k: o tom em degraus; d: o indice do degrau.
func desenhar(ci: CanvasItem, sol: float, k: float, d: int) -> void:
	var t := _relogio.t
	_desenhar_ceu(ci, d)
	_desenhar_estrelas(ci, k)
	_desenhar_sol(ci, sol)
	LuzPoente.desenhar_camada(ci, "fundo/montanhas", -96.0, 24.0, d)
	# nuvens opacas: nada do ceu ou das estrelas aparece atraves delas
	LuzPoente.desenhar_camada(ci, "fundo/nuvem_grande", floorf(-40.0 + t * 2.0), 14.0, d)
	LuzPoente.desenhar_camada(ci, "fundo/nuvem_media", floorf(150.0 + t * 1.2), 38.0, d)


## Ceu do degrau d: a coluna d de fundo/ceu_poente.png (1 px de largura, altura da tela) esticada
## na horizontal; sem ela, 5 faixas chapadas de CEU_FAIXAS.
func _desenhar_ceu(ci: CanvasItem, d: int) -> void:
	var largura := Roteiro.DIR - Roteiro.ESQ
	var topo := Roteiro.CAM_POS.y
	if Sprites.has_art("fundo/ceu_poente"):
		var tex := Sprites.art("fundo/ceu_poente")
		ci.draw_texture_rect_region(tex, Rect2(Roteiro.ESQ, topo, largura, tex.get_height()),
			Rect2(d, 0, 1, tex.get_height()))
		return
	var faixas: Array = CEU_FAIXAS[d]
	var alto := float(TelaJanela.TELA.y) / faixas.size()
	for i in faixas.size():
		ci.draw_rect(Rect2(Roteiro.ESQ, topo + i * alto, largura, ceilf(alto)), Color(faixas[i]))


## Estrelas opacas: com a noite chegando acendem mais delas (e nao mais forte); cada uma pisca
## entre branco e cinza-azulado da paleta, e no apagar some de vez.
func _desenhar_estrelas(ci: CanvasItem, k: float) -> void:
	var a := clampf((k - 0.5) * 2.0, 0.0, 1.0)
	if a <= 0.0:
		return
	for i in ESTRELAS:
		if a <= float((i * 7) % ESTRELAS) / float(ESTRELAS):
			continue
		var x := Roteiro.ESQ + fposmod(i * 67.0 + 13.0, Roteiro.DIR - Roteiro.ESQ)
		var y := Roteiro.CAM_POS.y + fposmod(i * 29.0 + 7.0, 90.0 - Roteiro.CAM_POS.y)
		var brilho := sin(_relogio.t * 3.0 + i)
		if brilho > -0.6:
			ci.draw_rect(Rect2(floorf(x), floorf(y), 1, 1), ESTRELA if brilho > 0.2 else ESTRELA_FRACA)


## Sol da arte dos fundos (16 quadros), descendo, sempre com as cores do proprio sprite.
func _desenhar_sol(ci: CanvasItem, k: float) -> void:
	var c := Vector2(252, floorf(lerpf(62.0, 132.0, k)))
	Sprites.draw_art(ci, "fundo/sol", c.x - 24.0, c.y - 24.0, int(_relogio.t * 4.5) % 16, 16)
