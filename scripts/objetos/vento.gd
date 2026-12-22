@tool
class_name AreaVento
extends Node2D
## Vento (fase6, fase7 e fase8.tscn): area que empurra o pato (e as caixas paradas) numa direcao.
## - Direita / Esquerda: soma na velocidade horizontal do pato, mas com SUAVIDADE: o empurrao
##   cresce aos poucos (aceleracao px/quadro a cada quadro) ate 'forca' e, quando a rajada para
##   ou o pato sai da area, diminui do mesmo jeito. Nada de tranco no meio do pulo. O total de
##   varias areas juntas tambem tem teto (LIMITE_H). Caixas no chao sao arrastadas.
## - Cima: corrente de ar que levanta o pato (sobe ate o topo da area e fica "boiando" ali);
##   dentro dela cair nao machuca. Use para subir de um andar para outro. A corrente pega na
##   hora (sem rampa) e o pato limita a subida a LIFT_MAX (andar_pular_pato.gd).
## Com "rajada" liga e desliga (no intervalo nao ha riscos; um pouco antes da rajada voltam
## poucos riscos bem apagados, avisando). Origem no canto INFERIOR esquerdo, tamanho em tiles
## de 16 px.
## Com "vendaval" (muralha da fase 8) o empurrao passa do passo do pato: so se avanca de abrigo em
## abrigo. Quem protege do vento horizontal entra no grupo "abrigo_vento" e implementa
## abriga(mascara, sentido): a ameia (ameia_abrigo.gd) e o cesto (cesto_vento.gd).
## Visual: riscos finos de 1 px (vento_fino.png), esparsos e em quadriculado transparente
## (PixelFx.material_dither): o vento se ve sem cobrir a tela.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")

@export var tiles_w: int = 4:
	set(v):
		tiles_w = v
		queue_redraw()
@export var tiles_h: int = 4:
	set(v):
		tiles_h = v
		queue_redraw()
@export_enum("Direita", "Esquerda", "Cima") var direcao := 0:
	set(v):
		direcao = v
		queue_redraw()
## Empurrao maximo em px por quadro (o pato anda a 2): 0,5 = contra o vento ele anda a 1,5.
## Na corrente para cima, quanto levanta por quadro (a gravidade puxa 0,25).
@export var forca := 0.5
## Quanto o empurrao horizontal cresce (ou cai) por quadro: 0,025 = 20 quadros (1/3 s) de 0
## ate 0,5.
@export var aceleracao := 0.025
## Liga e desliga sozinho.
@export var rajada := false
@export var tempo_ligado := 150
@export var tempo_desligado := 120
## Frames de atraso no ciclo (para varias areas nao soprarem juntas).
@export var atraso := 0

## Vento mais forte que o passo do pato (teto LIMITE_VENDAVAL em vez de LIMITE_H).
@export var vendaval := false
## Uma veneziana fechada (veneziana.gd) corta o vento.
@export var ligado := true

const LIMITE_VENDAVAL := 3.0
const WARN := 40  # frames de aviso antes da rajada
## Teto do empurrao horizontal (de uma area e da soma de todas): cenas antigas com forca 1,0
## ficam em 0,7 ate o lote das cenas trocar o valor.
const LIMITE_H := 0.7
## Fora da area o empurrao que sobrou continua (diminuindo) so ate esta distancia; mais longe
## (o pato voltou ao checkpoint, foi teleportado) zera na hora.
const SOBRA := 24.0
## Largura de cada faixa de riscos (px) e distancia entre dois riscos da mesma faixa: uma faixa
## a cada 2 linhas de tile e ~1 risco a cada 160 px dela.
const FAIXA := 32.0
const ESPACO := 160.0
## Transparencia (alfa do quadriculado): soprando e no aviso.
const ALFA := 0.5
const ALFA_AVISO := 0.25
## Velocidade dos riscos (px por quadro) soprando e no aviso.
const VEL_RISCO := 2.0
const VEL_AVISO := 0.75

## vento_fino.png (tools/arte/revisao_33_gaviaozinho.py): 2 linhas de 16 quadros de 16x16
## (linha 0 horizontal apontando para a direita, linha 1 vertical para cima); risco de 1 px que
## nasce, corre e se desfaz enquanto atravessa a faixa: o quadro vem da fase d / comp do risco.
## Sem ela, vento.png (tools/arte/revisao_06_mecanismos.py, quadros de 12x12) continua valendo.
const ARTE := "vento_fino"
const RISCO := 16.0
const RISCO_ANTIGO := 12.0
const RISCO_QUADROS := 16

var _t := 0
var _anim := 0.0
## Empurrao horizontal atual no pato (0..forca), suavizado.
var _empurra := 0.0


func _ready() -> void:
	add_to_group("vento")
	_t = atraso
	# (so no jogo: no editor o material iria parar no .tscn ao salvar a cena)
	if material == null and not Engine.is_editor_hint():
		material = PixelFx.material_dither()


func get_rect() -> Rect2:
	return Rect2(global_position.x, global_position.y - 16.0 * tiles_h,
		16.0 * tiles_w, 16.0 * tiles_h)


func _cycle() -> int:
	return tempo_ligado + tempo_desligado


func is_blowing() -> bool:
	if not ligado:
		return false
	if not rajada:
		return true
	return posmod(_t, _cycle()) < tempo_ligado


## Falta pouco para a rajada (as listras aparecem antes do empurrao).
func is_warning() -> bool:
	if not ligado or not rajada or is_blowing():
		return false
	return posmod(_t, _cycle()) >= _cycle() - WARN


## Empurrao maximo desta area (px/quadro): forca, com o teto da area na horizontal.
func forca_h() -> float:
	return minf(forca, LIMITE_VENDAVAL if vendaval else LIMITE_H)


## Empurrao para o pato com a mascara r (Vector2.ZERO sem vento). Na horizontal vale o
## empurrao suavizado (_empurra), que continua um pouco depois de o pato sair da area.
func push_for(r: Rect2) -> Vector2:
	if direcao == 2:
		if is_blowing() and r.intersects(get_rect()):
			return Vector2(0, -forca)
		return Vector2.ZERO
	if _empurra <= 0.0 or not r.intersects(get_rect().grow(SOBRA)):
		return Vector2.ZERO
	return Vector2(_empurra if direcao == 0 else -_empurra, 0)


## Soma o vento de todas as areas sobre o retangulo r (horizontal comum limitada a LIMITE_H; o
## vendaval tem o teto dele).
static func total(tree: SceneTree, r: Rect2) -> Vector2:
	var sum := Vector2.ZERO
	var vendavais := 0.0
	for v: AreaVento in tree.get_nodes_in_group("vento"):
		var empurrao := v.push_for(r)
		if v.vendaval:
			vendavais += empurrao.x
			empurrao.x = 0.0
		sum += empurrao
	sum.x = clampf(sum.x, -LIMITE_H, LIMITE_H) + clampf(vendavais, -LIMITE_VENDAVAL, LIMITE_VENDAVAL)
	return sum


## Algo segura o vento horizontal antes de ele chegar ao retangulo r?
func _abrigado(r: Rect2) -> bool:
	var sentido := 1 if direcao == 0 else -1
	return get_tree().get_nodes_in_group("abrigo_vento").any(
		func(abrigo: Node2D) -> bool: return abrigo.abriga(r, sentido))


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	var was := is_blowing()
	_t += 1
	_anim += 1.0
	var p := get_tree().get_first_node_in_group("player") as Player
	if rajada and is_blowing() and not was and p != null and get_rect().grow(96.0).has_point(p.position):
		Game.audio.play_sfx("wind")
	if direcao != 2:
		_atualiza_empurrao(p)
		_arrasta_caixas(p)
	queue_redraw()


## Empurrao no pato: sobe aos poucos ate forca com ele dentro e soprando; senao cai aos poucos
## (e zera de vez se ele esta longe ou abrigado).
func _atualiza_empurrao(p: Player) -> void:
	var dentro := false
	var longe := true
	if p != null:
		var m: Rect2 = p.get_mask()
		dentro = m.intersects(get_rect())
		longe = not m.intersects(get_rect().grow(SOBRA)) or _abrigado(m)
	var alvo := forca_h() if dentro and is_blowing() else 0.0
	_empurra = 0.0 if longe else move_toward(_empurra, alvo, aceleracao)


## Caixas paradas no chao sao arrastadas pelo vento horizontal.
func _arrasta_caixas(p: Player) -> void:
	if not is_blowing():
		return
	var dx := forca_h() if direcao == 0 else -forca_h()
	for box: Caixa in get_tree().get_nodes_in_group("caixa"):
		if _pode_arrastar(box, dx, p):
			box.push(dx)


## Caixa parada dentro da area, que o vento nao empurraria para dentro do pato.
func _pode_arrastar(box: Caixa, dx: float, p: Player) -> bool:
	if box.corpo.state != "idle" or not get_rect().intersects(box.get_rect()):
		return false
	var moved: Rect2 = box.get_rect()
	moved.position.x += signf(dx) * ceilf(absf(dx))
	return p == null or not moved.intersects(p.get_mask())


func _process(_delta: float) -> void:
	if Engine.is_editor_hint():
		return
	queue_redraw()


func _draw() -> void:
	var w := 16.0 * tiles_w
	var h := 16.0 * tiles_h
	if Engine.is_editor_hint():
		draw_rect(Rect2(0, -h, w, h), Color(0.7, 0.9, 1.0, 0.15))
		draw_rect(Rect2(0, -h, w, h), Color(0.7, 0.9, 1.0, 0.6), false)
	# riscos em faixas fixas (uma a cada FAIXA px, centradas), com a mesma velocidade e o mesmo
	# espacamento dentro da faixa: nunca um em cima do outro. Desenhados com alfa (o material
	# vira quadriculado de pixels cheios ou vazios); no intervalo da rajada somem e, no aviso,
	# volta so 1 risco a cada 3, mais apagado e devagar.
	if not is_blowing() and not is_warning():
		return
	var vertical := direcao == 2
	var lado := w if vertical else h  # largura das faixas lado a lado
	var comp := h if vertical else w  # comprimento de cada faixa
	var faixas := maxi(1, int(lado / FAIXA))
	for f in faixas:
		_riscos_da_faixa(f, floorf((f + 0.5) * lado / faixas), comp, w)


## Riscos da faixa f (centrada em 'centro'), espacados por igual ao longo de 'comp'.
func _riscos_da_faixa(f: int, centro: float, comp: float, w: float) -> void:
	var soprando := is_blowing()
	var speed := VEL_RISCO if soprando else VEL_AVISO
	var cor := Color(1, 1, 1, ALFA if soprando else ALFA_AVISO)
	var por_faixa := maxi(1, roundi(comp / ESPACO))
	var passo := comp / por_faixa
	# cada faixa comeca num ponto diferente (sem formar colunas de riscos)
	var inicio := fposmod(f * 53.0 + f * f * 29.0, passo)
	for k in por_faixa:
		if not soprando and (f + k) % 3 != 0:
			continue
		var d := floorf(fposmod(_anim * speed + inicio + k * passo, comp))
		var q := clampi(int(d / comp * RISCO_QUADROS), 0, RISCO_QUADROS - 1)
		_risco_no_sentido(centro, d, q, cor, w)


## Risco a d px do comeco da faixa, apontando no sentido do vento.
func _risco_no_sentido(centro: float, d: float, q: int, cor: Color, w: float) -> void:
	var r := _tam_risco()
	if direcao == 2:
		_risco(centro - r * 0.5, -d - r, q, true, cor)
		return
	if direcao == 0:
		_risco(d - r * 0.5, -centro - r * 0.5, q, false, cor)
		return
	# para a esquerda: o quadro horizontal aponta para a direita, entao e espelhado (o risco fica
	# no mesmo lugar, centrado em x)
	draw_set_transform(Vector2(w - d, 0.0), 0.0, Vector2(-1, 1))
	_risco(-r * 0.5, -centro - r * 0.5, q, false, cor)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## Lado do quadro do risco: 16 na arte fina, 12 na antiga.
func _tam_risco() -> float:
	return RISCO if Sprites.has_art(ARTE) else RISCO_ANTIGO


## Um risco de vento com o canto superior esquerdo em (x, y); q = fase (0..15).
func _risco(x: float, y: float, q: int, vertical: bool, cor: Color) -> void:
	if Sprites.has_art(ARTE):
		draw_texture_rect_region(Sprites.art(ARTE), Rect2(x, y, RISCO, RISCO),
			Rect2(q * RISCO, (RISCO if vertical else 0.0), RISCO, RISCO), cor)
		return
	var tex := Sprites.art("vento")
	if tex.get_height() < RISCO_ANTIGO * 2.0:
		Sprites.draw_art(self, "vento", x, y, 1 if vertical else 0, 2, cor)
		return
	draw_texture_rect_region(tex, Rect2(x, y, RISCO_ANTIGO, RISCO_ANTIGO),
		Rect2(q * RISCO_ANTIGO, (RISCO_ANTIGO if vertical else 0.0), RISCO_ANTIGO, RISCO_ANTIGO), cor)
