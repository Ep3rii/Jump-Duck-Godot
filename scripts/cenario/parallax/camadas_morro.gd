extends RefCounted
## Tiras de morro do ar livre (assets/sprites/arte/fundo/, de tools/arte/fundos.py): cada uma emenda
## dos lados e o CenarioFixo a repete pela sala.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")
const ArteFundo := preload("res://scripts/cenario/parallax/arte_fundo.gd")

## Camadas de morro: [arte, px acima da base do cenario].
const MONTANHAS := ["fundo/montanhas", 56.0]
const COLINAS_LONGE := ["fundo/colinas_longe", 54.0]
const COLINAS_PERTO := ["fundo/colinas_perto", 22.0]
## Brejo: tiras no lugar das colinas (mesmas alturas delas, para a torre ao fundo
## continuar com o pe escondido).
const BREJO_LONGE := ["fundo/brejo_longe", 54.0]
const BREJO_PERTO := ["fundo/brejo_perto", 22.0]


## Y do pico mais alto das montanhas na tela (o sol do dia fica sempre acima dele).
static func topo_das_montanhas(v: Vista) -> float:
	var arte: String = MONTANHAS[0]
	var tam := Sprites.art_size(arte)
	return v.base_da_camada(MONTANHAS[1]) - tam.y + ArteFundo.topo(arte)
