extends RefCounted
## Torre do gaviao ao fundo (fases do caminho ate a torre). Ela cresce de fase em fase conforme o
## pato chega perto (fazenda = muito longe, caminho = longe, lago = media, pantano do jacare =
## perto; no fim do pantano o portal da saida ja e a base da torre).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")
const CamadasMorro := preload("res://scripts/cenario/parallax/camadas_morro.gd")

const TORRES: Array[String] = ["fundo/torre_muito_longe", "fundo/torre_longe", "fundo/torre_media",
	"fundo/torre_perto"]
## Quanto da base da torre fica escondido atras das colinas (px acima da base da tela).
const TORRE_BASE: Array[float] = [96.0, 92.0, 82.0, 62.0]


## Perto da borda direita no inicio da fase, 90 px mais para o meio no fim.
static func desenhar(v: Vista, distancia: int, cor: Color) -> void:
	var arte: String = TORRES[distancia]
	if not Sprites.has_art(arte):
		return
	var tam := Sprites.art_size(arte)
	var progresso := clampf(v.x / maxf(1.0, v.sala_largura - v.largura), 0.0, 1.0)
	var cx := floorf(v.x + v.largura - 34.0 - 90.0 * progresso)
	var base := v.base_da_camada(CamadasMorro.COLINAS_LONGE[2], TORRE_BASE[distancia])
	Sprites.draw_art(v.canvas, arte, cx - tam.x * 0.5, Vista.grade(base - tam.y), 0, 1, cor)
