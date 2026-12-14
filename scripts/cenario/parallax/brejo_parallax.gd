extends RefCounted
## Ar do brejo (tools/arte/revisao_24_brejo_fundo.py): faixas de nevoa baixa em quadriculado
## (fundo/nevoa, sem alfa) e vaga-lumes piscando, presos as camadas do brejo.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")

## Faixas de nevoa (fundo/nevoa.png, 128x16 que emenda dos lados): [fator x, fator y, px acima da
## base da tela (meio da faixa), vento (px/s)]. A de perto passa na frente do pe da margem.
const NEVOA_ARTE := "fundo/nevoa"
const NEVOA_LONGE := [0.1, 0.15, 92.0, 2.0]
const NEVOA_MEIO := [0.3, 0.35, 52.0, 4.0]
const NEVOA_PERTO := [0.5, 0.6, 12.0, 7.0]
## Vaga-lumes do fundo: [fator x, fator y, faixa de altura (px acima da base da tela: de, ate),
## quantos por periodo de 384 px]. Piscam trocando entre duas cores da paleta e somem (sem alfa).
const VAGALUMES_LONGE := [0.3, 0.35, 40.0, 90.0, 7]
const VAGALUMES_PERTO := [0.5, 0.6, 10.0, 60.0, 9]
const VAGALUME_CORES: Array[Color] = [Color("#fee761"), Color("#feae34")]
const VAGALUMES_PERIODO := 384.0


## Faixa de nevoa em quadriculado rolando com o vento. faixa = [fator x, fator y, acima, vento].
static func desenhar_nevoa(v: Vista, faixa: Array, cor: Color) -> void:
	if not Sprites.has_art(NEVOA_ARTE):
		return
	var tam := Sprites.art_size(NEVOA_ARTE)
	var meio := v.base_da_camada(faixa[1], faixa[2])
	var y := Vista.grade(meio - tam.y * 0.5)
	if y > v.y + v.altura or y + tam.y < v.y:
		return
	var x := v.x - fposmod(v.rolagem_x(float(faixa[0])) + v.tempo_ms * 0.001 * float(faixa[3]), tam.x)
	while x < v.x + v.largura:
		Sprites.draw_art(v.canvas, NEVOA_ARTE, Vista.grade(x), y, 0, 1, cor)
		x += tam.x


## Vaga-lumes piscando no ar do brejo (1 px, cores da paleta, presos a camada).
## bando = [fator x, fator y, de, ate, quantos por periodo].
static func desenhar_vagalumes(v: Vista, bando: Array) -> void:
	var base := v.base_da_camada(bando[1], 0.0)
	var x0 := v.x - fposmod(v.rolagem_x(float(bando[0])), VAGALUMES_PERIODO)
	var quantos: int = bando[4]
	while x0 < v.x + v.largura:
		for i in quantos:
			_desenhar_vagalume(v, bando, x0, base, i)
		x0 += VAGALUMES_PERIODO


static func _desenhar_vagalume(v: Vista, bando: Array, x0: float, base: float, i: int) -> void:
	var semente := i * 7 + 3
	var t := v.tempo_ms * 0.001 + semente * 1.3
	var pisca := sin(t * 2.1 + semente)
	if pisca < -0.2:
		return
	var px := x0 + fposmod(semente * 53.0 + sin(t * 0.4) * 10.0, VAGALUMES_PERIODO)
	var alto := lerpf(float(bando[2]), float(bando[3]), fposmod(semente * 0.37, 1.0))
	var py := base - alto + sin(t * 0.9) * 4.0
	if px < v.x or px >= v.x + v.largura:
		return
	var cor: Color = VAGALUME_CORES[0] if pisca > 0.4 else VAGALUME_CORES[1]
	v.canvas.draw_rect(Rect2(Vista.grade(px), Vista.grade(py), 1.0, 1.0), cor)
