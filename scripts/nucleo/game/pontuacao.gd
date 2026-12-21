class_name Pontuacao
extends RefCounted
## Regras de pontuacao: pontos de uma fase, estrelas, flores colhidas e o buque da cutscene final.
## So contas puras (sem estado): o Game guarda o historico e o progresso.

## Fora da lista (fase de testes, laboratorio): ate TEMPO_CHEIO_S a fase vale os 50 pontos de
## tempo inteiros; depois perde aos poucos e chega a 0 em TEMPO_CHEIO_S + TEMPO_PERDA_S.
const TEMPO_CHEIO_S := 30.0
const TEMPO_PERDA_S := 270.0
## Tempo-alvo de cada fase (pedido 2026-12-13: os 30 s de antes eram impossiveis nas fases
## longas): o tempo de quem joga bem, sem pressa e sem morrer. Pontos de tempo cheios ate ele;
## depois caem ate 0 em 3x o alvo (perde em 2x o alvo).
const TEMPOS_ALVO := {"tutorial": 130.0, "fase1": 180.0, "fase2": 210.0, "fase3": 230.0,
	"fase4": 150.0, "fase5": 320.0, "fase6": 270.0, "fase7": 140.0, "fase8": 150.0,
	"fase_final": 150.0}
const PONTOS_TEMPO := 50.0
const PONTOS_FLORES := 50.0


## Resultado de uma fase concluida (uma entrada de Game.partida.level_history). "medalha":
## terminou ate o tempo-alvo (medalha de tempo, pedido 2026-12-13).
static func resultado_fase(level_name: String, segundos: float, flores: int,
		flores_total: int) -> Dictionary:
	var cheio: float = TEMPOS_ALVO.get(level_name, TEMPO_CHEIO_S)
	var perda: float = cheio * 2.0 if TEMPOS_ALVO.has(level_name) else TEMPO_PERDA_S
	var time_points := roundi(clampf(PONTOS_TEMPO * (1.0 - maxf(0.0, segundos - cheio) / perda),
		0.0, PONTOS_TEMPO))
	var collectible_points := floori(PONTOS_FLORES * flores / maxf(1.0, float(flores_total)))
	return {
		"level_name": level_name,
		"time_seconds": segundos,
		"collectibles": flores,
		"collectible_total": flores_total,
		"time_points": time_points,
		"collectible_points": collectible_points,
		"score": time_points + collectible_points,
		"medalha": TEMPOS_ALVO.has(level_name) and segundos <= TEMPOS_ALVO[level_name],
	}


## Soma das pontuacoes das fases desta partida.
static func total(level_history: Array) -> int:
	var soma := 0
	for entry: Dictionary in level_history:
		soma += entry["score"]
	return soma


## Estrelas de uma pontuacao de fase (0..100).
static func stars_for(score: int) -> int:
	if score >= 90:
		return 3
	if score >= 60:
		return 2
	return 1


## Flores colhidas (o melhor de cada fase) e o total das fases ja jogadas: [colhidas, total].
static func flores_colhidas(levels: Array, best: Dictionary) -> Vector2i:
	var out := Vector2i.ZERO
	for lv: Dictionary in levels:
		var reg: Dictionary = best.get(lv["id"], {})
		var flores_total := int(reg.get("flores_total", 0))
		out.x += mini(int(reg.get("flores", 0)), flores_total)
		out.y += flores_total
	return out


## O que o pato entrega a Pata na cutscene final, pelas flores colhidas na aventura:
## 0 = nenhuma flor, 1 = uma flor so (poucas), 2 = buque pequeno (metade ou mais),
## 3 = buque grande (todas).
static func buque_nivel(colhidas: int, flores_total: int) -> int:
	if colhidas <= 0 or flores_total <= 0:
		return 0
	if colhidas >= flores_total:
		return 3
	if colhidas * 2 >= flores_total:
		return 2
	return 1
