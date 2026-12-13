@tool
class_name EstiloAgua
extends RefCounted
## Cores e pecas de arte de cada estilo de agua (AguaFase.estilo): "lago" (agua azul do lago) ou
## "brejo" (agua turva verde-oliva com lentilha-d'agua, bolhas e folhas boiando:
## tools/arte/revisao_20_brejo_agua.py e revisao_23_brejo_decoracao.py). So muda o desenho.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

## Fundo opaco do lago: Endesga 32 0099db (agua perto da superficie) e 124e89 (agua funda).
const COL_BACK := Color("#0099db")
const COL_BACK_DEEP := Color("#124e89")
## Brejo: 265c42 (agua perto da superficie / lodo) e 193c3e (agua funda); o raio de luz e um
## verde so um pouco mais claro e mais ralo (agua turva).
const COL_BACK_BREJO := Color("#265c42")
const COL_BACK_DEEP_BREJO := Color("#193c3e")
const RAIO_BREJO := Color("#265c42")
const RAIO_COBERTURA_BREJO := 2.0 / 16.0
## Raio do lago: um azul so um pouco mais claro que a agua; quanto se ve dele e a fracao de
## pixels acesos no dither (3/16).
const RAIO := Color("#0099db")
const RAIO_COBERTURA := 3.0 / 16.0
## Pecas de cada estilo: [superficie, corpo].
const ARTES := {"lago": ["agua", "agua_corpo"], "brejo": ["agua_brejo", "agua_brejo_corpo"]}
## Folhas boiando do brejo (16 quadros de 16x6).
const FOLHAS := "folhas_agua"
## Espuma da superficie: 16 quadros por segundo no lago (uma volta da crista); a agua parada do
## brejo anda mais devagar (a lentilha anda 1 px/quadro).
const ESPUMA_FPS := 16.0
const ESPUMA_FPS_BREJO := 8.0

var col_back: Color = COL_BACK
var col_deep: Color = COL_BACK_DEEP
var arte_superficie: String = "agua"
var arte_corpo: String = "agua_corpo"
var folhas: bool = false
var fps_superficie: float = ESPUMA_FPS
var raio: Color = RAIO
var raio_cobertura: float = RAIO_COBERTURA


## Estilo pelo nome; o brejo cai no lago se a arte dele faltar.
static func do_nome(nome: String) -> EstiloAgua:
	var e := EstiloAgua.new()
	var brejo := nome == "brejo" and Sprites.has_art(ARTES["brejo"][1])
	if not brejo:
		return e
	e.col_back = COL_BACK_BREJO
	e.col_deep = COL_BACK_DEEP_BREJO
	e.arte_superficie = ARTES["brejo"][0]
	e.arte_corpo = ARTES["brejo"][1]
	e.folhas = Sprites.has_art(FOLHAS)
	e.fps_superficie = ESPUMA_FPS_BREJO
	e.raio = RAIO_BREJO
	e.raio_cobertura = RAIO_COBERTURA_BREJO
	return e
