extends RefCounted
## O ceu de uma fase ao ar livre, separado do cenario: faixas da hora, estrelas, sol ou lua, nuvens e
## passaros. Tudo aqui e medido pela TELA (Vista sem prender_ao_nivel).
##
## O que as nuvens fazem quando a camera anda e uma escolha do dono (Parallax.ceu_modo, por fase):
## - FIXO_NA_TELA: so o vento as mexe, como algo longe demais (o de sempre, sem parallax);
## - PARALLAX_LENTO: andam um decimo da camera, para dar profundidade;
## - PRESO_AO_NIVEL: ficam no lugar, como o resto do cenario.

const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")
const HorasCeu := preload("res://scripts/cenario/parallax/horas_ceu.gd")
const CeuParallax := preload("res://scripts/cenario/parallax/ceu_parallax.gd")

enum Modo { FIXO_NA_TELA, PARALLAX_LENTO, PRESO_AO_NIVEL }

## Quanto da camera cada fileira de nuvens acompanha, por modo: [longe, perto].
const FATORES: Array[Vector2] = [Vector2(0.0, 0.0), Vector2(0.06, 0.12), Vector2(1.0, 1.0)]


static func desenhar(v: Vista, hora: int, modo: Modo, com_passaros: bool) -> void:
	var cores: Dictionary = HorasCeu.HORAS[hora]
	var nuvem: Color = cores["nuvem"]
	CeuParallax.desenhar_faixas(v, cores["ceu"])
	if cores["astro"] == "lua":
		CeuParallax.desenhar_estrelas(v)
	CeuParallax.desenhar_astro(v, cores)
	CeuParallax.desenhar_nuvens_longe(v, nuvem.lerp(cores["tinta"], 0.35), FATORES[modo].x)
	CeuParallax.desenhar_nuvens_perto(v, nuvem, FATORES[modo].y)
	if com_passaros:
		CeuParallax.desenhar_passaros(v, hora)
