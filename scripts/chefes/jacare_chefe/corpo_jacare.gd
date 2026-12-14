class_name CorpoJacare
extends CorpoChefe
## Estado do jacare gigante (jacare_chefe.gd) dividido pelos modulos de
## scripts/chefes/jacare_chefe/: o lago em que vive, saltos que faltam, alvo do nado, velocidade
## vertical, abertura da boca e as medidas do corpo e da agua.
##
## state: espera | nadando | aviso | salto | mordida_aviso | mordida | preso | rabada | mergulho |
## investida | tonto | ferido | desmaio | desmaiado

## Na superficie a barriga fica SURFACE_DEPTH px abaixo da linha d'agua. Pedido 2026-12-13: com 8
## so as costas apareciam (no verde do brejo ele sumia); com 4 a cabeca e os olhos ficam de fora.
const SURFACE_DEPTH := 4.0
const DEEP := 26.0  # submerso
const HALF_W := 30.0  # 60 px de colisao (a arte tem 88: a ponta da cauda e o focinho ficam de fora)
const HEIGHT := 16.0  # corpo de ~16 px acima da barriga (cabeca e cristas mais altas)
const LEAP_GRAVITY := 0.25
## Do pivo ate o comeco da cabeca e ate a ponta do focinho (colunas 56 e 85 da arte).
const CABECA_X := 12.0
const FOCINHO_X := 41.0
## Fora do salto (e do preso), a mascara nao sobe mais que TOPO_RENTE px acima da linha d'agua.
## O pe do pato parado num tronco fica 6 px acima da superficie (TOPO do tronco_boiando.gd),
## afundando ate 2 px com ele em cima: com o topo em -4 a mascara do jacare na superficie (aviso
## do bote, bote, nadando rente) nunca encosta em quem esta em pe num tronco, nem no VIZINHO do
## tronco mordido (o corpo de 60 px passa por baixo dele). Quem pula do tronco para o lado na hora
## certa nao leva dano por esquivar. O pisao continua valendo (o topo ainda fica acima da agua).
const TOPO_RENTE := 4.0
## Fases de vida (pedido 2026-12-13, 5 golpes em 3 fases): com hp >= FASE2_HP ainda e a fase 1
## (saltos e mordida); de FASE2_HP para baixo entra a rabada com a onda; com FASE3_HP, o mergulho
## fundo e a investida pela superficie.
const FASE2_HP := 3
const FASE3_HP := 1

## Agua da arena em que ele nada; null = sem lago (o chefe fica parado).
var water: AguaFase = null
var leaps_left: int = 2
var target_x: float = 0.0
var vy: float = 0.0
var vy0: float = 0.0  # velocidade de saida do salto (escolhe o quadro pela fase do arco)
var mouth: float = 0.0
var pos0: Vector2 = Vector2.ZERO  # posicao inicial (reiniciar_luta)
var y_boia: float = 0.0  # altura (barriga) em que boia desmaiado
var caindo_ferido: bool = false  # pisado no ar (salto): cai com gravidade ate a agua antes de mergulhar
var carencia: int = 0  # quadros sem machucar depois de soltar o tronco (MordidaJacare.SOLTOU_TIME)


func _init(no_do_chefe: Enemy, agua: AguaFase) -> void:
	super(no_do_chefe)
	water = agua


## Linha da barriga nadando na superficie.
func surface() -> float:
	return water.surface_y() + SURFACE_DEPTH


## Fase de vida atual: 1, 2 ou 3.
func fase_de_vida() -> int:
	if hp <= FASE3_HP:
		return 3
	if hp <= FASE2_HP:
		return 2
	return 1


## Golpes ja levados (0..4): escolhe a linha de dano da tira e deixa o bicho mais lento.
func dano() -> int:
	return clampi(max_hp - hp, 0, max_hp - 1)


## x do pivo dentro do lago, com o corpo inteiro na agua (sem entrar nos portoes).
func clamp_x(x: float) -> float:
	var r := water.get_rect()
	return clampf(x, r.position.x + HALF_W + 4.0, r.end.x - HALF_W - 4.0)


## Mascara do Enemy: o corpo acima da barriga; no bote e preso, a bocarra para a frente.
func mascara() -> Rect2:
	var r := Rect2(roundf(posicao.x) - HALF_W, roundf(posicao.y) - HEIGHT, HALF_W * 2.0, HEIGHT)
	if state == "mordida" or state == "preso":
		# a bocarra avanca para a frente (no preso, a cabeca por cima da ponta do tronco: pisar
		# nela tambem vale)
		var reach_x := roundf(posicao.x) + FOCINHO_X * dir
		r = r.expand(Vector2(reach_x, r.position.y))
	if state == "salto" or state == "preso" or water == null:
		return r
	# rente a superficie a mascara fica abaixo do pe de quem esta em pe nos troncos
	var topo := water.surface_y() - TOPO_RENTE
	if r.position.y < topo:
		r = Rect2(r.position.x, topo, r.size.x, maxf(r.end.y - topo, 0.0))
	return r
