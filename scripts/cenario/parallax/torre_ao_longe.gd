extends RefCounted
## Torre do gaviao ao fundo (fases do caminho ate a torre). Ela cresce de fase em fase conforme o
## pato chega perto (fazenda = muito longe, caminho = longe, lago = media, pantano do jacare =
## perto; no fim do pantano o portal da saida ja e a base da torre).


const TORRES: Array[String] = ["fundo/torre_muito_longe", "fundo/torre_longe", "fundo/torre_media",
	"fundo/torre_perto"]
## Quanto da base da torre fica escondido atras das colinas (px acima da base do cenario).
const TORRE_BASE: Array[float] = [96.0, 92.0, 82.0, 62.0]
## Px da borda direita da primeira tela ate o meio da torre.
const DA_BORDA := 79.0
