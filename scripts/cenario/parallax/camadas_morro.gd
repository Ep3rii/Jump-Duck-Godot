extends RefCounted
## Tiras de morro do ceu aberto (assets/sprites/arte/fundo/, de tools/arte/fundos.py): cada uma
## se repete na horizontal e anda numa velocidade (quanto mais longe, mais devagar), na
## horizontal e na vertical.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")
const ArteFundo := preload("res://scripts/cenario/parallax/arte_fundo.gd")

## Camadas de morro: [arte, velocidade x, velocidade y, px acima da base da tela].
const MONTANHAS := ["fundo/montanhas", 0.12, 0.15, 56.0]
const COLINAS_LONGE := ["fundo/colinas_longe", 0.25, 0.3, 54.0]
const COLINAS_PERTO := ["fundo/colinas_perto", 0.45, 0.55, 22.0]
## Brejo: tiras no lugar das colinas (mesmas velocidades e alturas delas, para a torre ao fundo
## continuar com o pe escondido).
const BREJO_LONGE := ["fundo/brejo_longe", 0.25, 0.3, 54.0]
const BREJO_PERTO := ["fundo/brejo_perto", 0.45, 0.55, 22.0]


## Tira de morros que se repete na horizontal. camada = [arte, fator x, fator y, altura].
static func desenhar_tira(v: Vista, camada: Array, cor: Color) -> void:
	var arte: String = camada[0]
	var tam := Sprites.art_size(arte)
	var base := v.base_da_camada(camada[2], camada[3])
	var x := v.x - fposmod(v.rolagem_x(camada[1]), tam.x)
	while x < v.x + v.largura:
		Sprites.draw_art(v.canvas, arte, Vista.grade(x), Vista.grade(base - tam.y), 0, 1, cor)
		x += tam.x
	# abaixo da tira, a cor da base dela (salas altas mostram mais do morro)
	var fundo := v.y + v.altura - base
	if fundo > 0.0:
		v.canvas.draw_rect(Rect2(v.x, Vista.grade(base), v.largura, fundo + 1.0),
			ArteFundo.cor_da_base(arte) * cor)


## Y do pico mais alto das montanhas na tela (o sol do dia fica sempre acima dele).
static func topo_das_montanhas(v: Vista) -> float:
	var arte: String = MONTANHAS[0]
	var tam := Sprites.art_size(arte)
	return v.base_da_camada(MONTANHAS[2], MONTANHAS[3]) - tam.y + ArteFundo.topo(arte)
