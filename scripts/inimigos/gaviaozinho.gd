extends Enemy
## Gaviaozinho (fase4, fase5, fase6, fase7, fase8 e fase_final.tscn): ave de rapina pequena.
## Patrulha BAIXO e DEVAGAR (altura_voo px acima do chao/patamar embaixo dele, de um lado para o
## outro dentro do alcance). Tem a vista CURTA e so para a frente: o pato tem de ficar no campo
## de visao por tempo_avistar quadros (um "!" vai surgindo em cima dele; sair da vista faz o
## "!" murchar). Avistou: da a INVESTIDA na hora, com a animacao inteira (preparo, investida e
## recuperacao: os 16 quadros de cada parte tocados do primeiro ao ultimo, nada pulado) e depois
## volta devagar para a patrulha. Pisao ou caixa arremessada derrota (1 golpe), em qualquer
## estado. Nunca entra em solido: a investida segue o trajeto medido antes de sair (a mesma
## conta de altura na medida e no movimento); a recuperacao e a volta conferem cada passo e,
## se ficarem presas, voltam pelo rastro ja percorrido.
## Origem = meio do corpo.
## Arte: assets/sprites/arte/gaviaozinho.png (quadros de 27x29: voo 0-15, rasante 16-31 (sem
## uso desde a investida), grito 32-47, derrota 48-63; tools/arte/revisao_02_inimigos.py),
## gaviaozinho_ataque.png (mesma janela e pivo: preparo 0-15, investida 16-31, recuperacao
## 32-47; tools/arte/revisao_33_gaviaozinho.py) e exclamacao.png (o "!": surge 0-3, treme
## 4-11, some 12-15; tools/arte/revisao_08_cutscene.py).

const Solids := preload("res://scripts/nucleo/solids.gd")
const Sprites := preload("res://scripts/nucleo/sprites.gd")
const QUADROS := 64  # voo 0..15, rasante 16..31, grito 32..47, derrota 48..63
## Quadro da arte nova (27x29: cabe a asa no alto, as garras e o rodopio sem cortar);
## o numero de quadros sai da largura da tira. A arte antiga tinha 32 quadros de 23x19.
const QUADRO_W := 27.0
const QUADRO_H := 29
const QUADRO_W_ANTIGO := 23.0
const RASANTE := 16
const GRITO := 32
const DERROTA := 48
const PIVO := Vector2(13, 14)  # meio do corpo, no quadro (px do jogo)
const PIVO_ANTIGO := Vector2(10, 10)
## Tira do ataque (revisao_33): 48 quadros na mesma janela 27x29 e com o mesmo PIVO.
const ARTE_ATAQUE := "gaviaozinho_ataque"
const ATAQUE_QUADROS := 48
const PREPARO := 0
const INVESTIDA := 16
const RECUPERACAO := 32

## Duracao (quadros de fisica) de cada parte do ataque. Cada uma tem pelo menos 16 quadros de
## fisica, entao os 16 desenhos aparecem todos (quadro do desenho = tempo * 16 / duracao).
const PREPARO_T := 28  # ~0,47 s: recua, ergue as asas, grita e da o bote
const RECUPERA_T := 32  # ~0,53 s: freia empinando e volta a bater as asas
const INVESTIDA_VEL := 3.0  # px por quadro na investida (o pato corre a 2)
const INVESTIDA_MIN := 48.0
const INVESTIDA_MAX := 120.0
const INVESTIDA_ALEM := 32.0  # a investida passa do ponto onde o pato estava
const COOLDOWN := 120  # depois de voltar a patrulha, quadros sem poder avistar de novo
## Campo de visao (a partir do meio do corpo): so para a frente, ate 'visao' px; na vertical
## vai do meio do pato ate VISAO_CIMA px acima e VISAO_BAIXO px abaixo do gaviao.
const VISAO_CIMA := 24.0
const VISAO_BAIXO := 40.0
## Procura o chao ate esta distancia abaixo da posicao da cena (sem chao: fica na altura dela).
const BUSCA_CHAO := 112.0
## O chao do trecho da patrulha e conferido a cada AMOSTRA px; so desce se for todo nivelado.
const AMOSTRA := 8.0
## Folga da faixa da patrulha nova contra correntes de ar para cima (o pato boia no topo delas).
const FOLGA_CORRENTE := 16.0
const BALANCO := 1.0  # sobe e desce 1 px no voo (2 px tocava a cabeca do pato andando embaixo)


## Quanto voa para cada lado da posicao inicial (px).
@export var alcance := 64.0:
	set(v):
		alcance = v
		queue_redraw()
## Velocidade da patrulha e da volta (px por quadro).
@export var velocidade := 0.45
## Altura do voo acima do chao embaixo do ponto da cena (px, medida ate o meio do corpo).
## 20 = a barriga passa 1 px acima da cabeca do pato andando e o pulo simples alcanca o pisao.
## 0 = voa na altura em que foi posto na cena. So desce se o chao for NIVELADO em todo o trecho
## (start_x +- alcance) e a faixa nova nao cruzar corrente de ar para cima; senao fica na
## altura da cena (escadaria, lances diagonais, saida de poco).
@export var altura_voo := 20.0
## Alcance da vista para a frente (px).
@export var visao := 80.0
## Quadros vendo o pato ate avistar (36 = 0,6 s).
@export var tempo_avistar := 36

var state := "voo"  # voo | preparo | investida | recuperacao | volta
var dir := -1
var start_x := 0.0
var cruise_y := 0.0
var _timer := 0
var _cooldown := 30
var _anim := 0.0
var _avistar := 0.0  # quadros vendo o pato (cai devagar quando o perde)
var _aim := Vector2.ZERO  # onde o pato estava no fim do preparo (o pe)
var _sx := 0.0
var _sy := 0.0
var _span := 0.0  # distancia livre da investida (px inteiros)
var _quer := INVESTIDA_MIN  # distancia pedida (a altura da investida e medida sobre ela)
var _dur := 16  # quadros da investida
var _alvo_y := 0.0
var _vel := 0.0  # sobra de velocidade na recuperacao
## Posicoes ja percorridas (todas livres) desde o comeco da investida: a volta refaz o caminho
## de tras para a frente quando o trajeto direto esta fechado.
var _rastro: Array[Vector2] = []
var _refaz := false  # voltando pelo rastro


func _enemy_ready() -> void:
	add_to_group("ave")
	start_x = position.x
	cruise_y = position.y
	effect_offset = Vector2.ZERO
	particula_derrota = "pena"
	derrota_gravidade = 420.0  # cai rodopiando (e para no piso)
	derrota_fundo = 4.0  # o rodopio desce ate ~8 px abaixo da origem
	_assenta.call_deferred()  # os TileMapLayer e os ventos da fase ja estao prontos


## Desce a patrulha para altura_voo px acima do chao/patamar embaixo do ponto da cena, so se o
## chao for o mesmo (nivelado, sem vao) em todo o trecho da patrulha e a faixa nova ficar fora
## das correntes de ar para cima. Escada, lance diagonal ou vao no trecho: fica onde a cena pos.
func _assenta() -> void:
	if derrotado or altura_voo <= 0.0 or not is_inside_tree():
		return
	var snap := Solids.snapshot(get_tree())
	var y0 := roundf(position.y)
	if Solids.hits(snap, Rect2(position.x - 6.0, y0, 12.0, 1.0)):
		return  # posto dentro de um solido: nao mexe
	var n := maxi(1, int(2.0 * alcance / AMOSTRA))
	var chao := NAN
	for i in n + 1:
		var x := start_x - alcance + 2.0 * alcance * float(i) / float(n)
		var c := _chao_em(snap, x, y0)
		if is_nan(c):
			return  # vao no trecho
		if is_nan(chao):
			chao = c
		elif absf(c - chao) > 0.5:
			return  # chao desnivelado (escada, lance, degrau)
	var novo := chao - altura_voo
	var faixa := Rect2(start_x - alcance - 8.0, novo - 6.0 - FOLGA_CORRENTE,
		2.0 * alcance + 16.0, 10.0 + 2.0 * FOLGA_CORRENTE)
	for v in get_tree().get_nodes_in_group("vento"):
		var d: Variant = v.get("direcao")
		if d is int and d == 2 and v.has_method("get_rect") and faixa.intersects(v.get_rect()):
			return  # corrente para cima: o pato subiria boiando atraves da patrulha
	cruise_y = novo
	position.y = cruise_y


## Primeiro chao (solido ou degrau fino) abaixo de y0 na coluna x, ate BUSCA_CHAO; NAN se nao ha.
func _chao_em(snap: Array, x: float, y0: float) -> float:
	for d in int(BUSCA_CHAO):
		var y := y0 + d
		if Solids.hits_pe(snap, Rect2(x - 6.0, y, 12.0, 1.0), y):
			return y
	return NAN


func get_mask() -> Rect2:
	return _mask_em(position)


## Mascara com o meio do corpo em p (a mesma conta de get_mask, para conferir um passo antes).
func _mask_em(p: Vector2) -> Rect2:
	return Rect2(roundf(p.x) - 8.0, roundf(p.y) - 6.0, 16.0, 10.0)


func _livre(snap: Array, p: Vector2) -> bool:
	return not Solids.hits(snap, _mask_em(p))


func stomp_line_y() -> float:
	return position.y - 2.0


func _physics_process(_delta: float) -> void:
	if Game.estado.game_state != "playing":
		return
	_anim += 1.0
	_cooldown -= 1
	var p := get_tree().get_first_node_in_group("player") as Player
	match state:
		"voo":
			_patrulha(p)
		"preparo":
			_timer += 1
			if _timer >= PREPARO_T:
				_comeca_investida(p)
		"investida":
			_timer += 1
			var t := minf(float(_timer) / _dur, 1.0)
			# x em px inteiros do trajeto medido: os mesmos pontos conferidos em _mede_investida
			var nx := _span if _timer >= _dur else floorf(_span * t)
			var alvo := Vector2(_sx + dir * nx, _altura_investida(nx))
			if _livre(Solids.snapshot(get_tree()), alvo):
				position = alvo
				_anota()
			else:
				_timer = _dur  # algo fechou o caminho depois da medida (porta, caixa): para ali
			if _timer >= _dur:
				state = "recuperacao"
				_timer = 0
				_sy = position.y
				_vel = INVESTIDA_VEL if _span >= INVESTIDA_MIN else 0.0
		"recuperacao":
			_timer += 1
			# a sobra da investida freia ate parar e sobe de volta, sem entrar em solido
			var snap := Solids.snapshot(get_tree())
			_vel = move_toward(_vel, 0.0, INVESTIDA_VEL / (RECUPERA_T * 0.6))
			if _vel > 0.0:
				var px := position + Vector2(dir * _vel, 0.0)
				if _livre(snap, px):
					position = px
				else:
					_vel = 0.0
			var t := minf(float(_timer) / RECUPERA_T, 1.0)
			var py := Vector2(position.x, lerpf(_sy, cruise_y, _suave(t)))
			if _livre(snap, py):
				position = py
			_anota()
			if _timer >= RECUPERA_T:
				state = "volta"
				_refaz = false
				dir = 1 if start_x >= position.x else -1
		"volta":
			_volta()
	queue_redraw()


## Devagar de volta ao trecho da patrulha e a altura do voo, passo a passo (x e depois y, cada
## um so se o lugar estiver livre). Se nenhum dos dois anda, refaz o rastro de tras para a
## frente (todo ele ja foi percorrido, entao esta livre) ate o ponto onde a investida comecou,
## que fica dentro da patrulha.
func _volta() -> void:
	if not _refaz:
		var snap := Solids.snapshot(get_tree())
		var alvo_x := clampf(position.x, start_x - alcance, start_x + alcance)
		var antes := position
		var px := Vector2(move_toward(position.x, alvo_x, velocidade), position.y)
		if _livre(snap, px):
			position = px
		var py := Vector2(position.x, move_toward(position.y, cruise_y, 0.5))
		if _livre(snap, py):
			position = py
		if position.x != antes.x:
			dir = 1 if position.x > antes.x else -1
		_anota()
		if is_equal_approx(position.x, alvo_x) and absf(position.y - cruise_y) < 0.5:
			_fim_da_volta()
		elif position == antes:
			_refaz = true  # preso (teto, lance ou parede no caminho): volta pelo caminho feito
		return
	if _rastro.is_empty():
		_fim_da_volta()
		return
	var alvo: Vector2 = _rastro.back()
	var prox := position.move_toward(alvo, velocidade)
	if not _livre(Solids.snapshot(get_tree()), prox):
		prox = alvo  # quina entre dois pontos do rastro: pula para o ponto (livre, <= 3 px)
	if absf(prox.x - position.x) > 0.01:
		dir = 1 if prox.x > position.x else -1
	position = prox
	if position.distance_to(alvo) < 0.01:
		_rastro.pop_back()


## Guarda a posicao no rastro (so se mudou).
func _anota() -> void:
	if _rastro.is_empty() or _rastro.back() != position:
		_rastro.append(position)


func _fim_da_volta() -> void:
	state = "voo"
	_refaz = false
	_rastro.clear()
	_cooldown = COOLDOWN
	_avistar = 0.0


func _suave(t: float) -> float:
	return 0.5 - 0.5 * cos(PI * clampf(t, 0.0, 1.0))


func _patrulha(p: Node2D) -> void:
	var vendo := _cooldown <= 0 and _sees(p)
	if vendo:
		_avistar += 1.0
	else:
		_avistar = maxf(0.0, _avistar - 0.5)
	# com o pato na vista quase para no ar (olhando); senao segue o trajeto
	var v := velocidade * (0.25 if _avistar > 0.0 else 1.0)
	if _parede_a_frente(v):
		dir = -dir
	position.x += dir * v
	if position.x <= start_x - alcance:
		dir = 1
	elif position.x >= start_x + alcance:
		dir = -1
	# o balanco (e a volta a altura do voo) so anda se nao encostar em solido
	var py := Vector2(position.x, move_toward(position.y, cruise_y + sin(_anim * 0.06) * BALANCO, 0.5))
	if _livre(Solids.snapshot(get_tree()), py):
		position = py
	if _avistar >= tempo_avistar and p != null:
		state = "preparo"
		_timer = 0
		dir = 1 if p.position.x >= position.x else -1
		Game.audio.play_sfx("screech")


## Parede logo a frente na altura do corpo. So conta se ele ja nao esta dentro de uma (posto
## dentro de um solido na cena, segue o trajeto para sair dele); o voo e o ataque nunca entram.
func _parede_a_frente(passo: float) -> bool:
	var snap := Solids.snapshot(get_tree())
	var m := get_mask()
	if Solids.hits(snap, m):
		return false
	return Solids.hits(snap, Rect2(m.position + Vector2(dir * maxf(1.0, ceilf(passo)), 0.0), m.size))


## O pato esta no campo de visao: a frente, perto e sem parede no meio.
func _sees(p: Player) -> bool:
	if p == null or p.corpo.player_state != "alive":
		return false
	var meio := p.position + Vector2(0.0, -8.0)
	var dx: float = (meio.x - position.x) * dir
	var dy: float = meio.y - position.y
	if dx < 0.0 or dx > visao or dy < -VISAO_CIMA or dy > VISAO_BAIXO:
		return false
	return Solids.line_clear(Solids.snapshot(get_tree()), position, meio, 2.0)


## Mira onde o pato esta agora e mede o trajeto livre (reto na horizontal, descendo ate a altura
## do meio do pato no primeiro terco de _quer). O movimento usa os mesmos pontos (x em px
## inteiros a partir de _sx e _altura_investida), entao o trajeto feito e o conferido. A
## investida sempre toca os 16 quadros, mesmo curta.
func _comeca_investida(p: Node2D) -> void:
	state = "investida"
	_timer = 0
	_sx = position.x
	_sy = position.y
	_rastro.clear()
	_rastro.append(position)
	_aim = p.position if p != null else position + Vector2(dir * INVESTIDA_MIN, 8.0)
	_alvo_y = clampf(_aim.y - 8.0, cruise_y - 16.0, cruise_y + VISAO_BAIXO)
	_quer = clampf(absf(_aim.x - position.x) + INVESTIDA_ALEM, INVESTIDA_MIN, INVESTIDA_MAX)
	var snap := Solids.snapshot(get_tree())
	_span = _mede_investida(snap)
	if _span < _quer * 0.34:
		_alvo_y = _sy  # parede logo ali: nem desce (e mede de novo, agora reto)
		_span = _mede_investida(snap)
	_dur = maxi(16, ceili(_span / INVESTIDA_VEL))
	Game.audio.play_sfx("swoop")


## Altura da investida a nx px do comeco (a mesma conta na medida e no movimento).
func _altura_investida(nx: float) -> float:
	return lerpf(_sy, _alvo_y, _suave(minf(nx / _quer * 3.0, 1.0)))


## Quantos px inteiros a investida anda, de 1 em 1, sem a mascara tocar solido (ate _quer).
func _mede_investida(snap: Array) -> float:
	var span := 0.0
	while span + 1.0 <= _quer:
		var nx := span + 1.0
		if not _livre(snap, Vector2(_sx + dir * nx, _altura_investida(nx))):
			break
		span = nx
	return span


# ---------------------------------------------------------------- desenho
func _quadros_tira() -> int:
	var t := Sprites.art("gaviaozinho")
	var w := QUADRO_W if t.get_height() >= QUADRO_H else QUADRO_W_ANTIGO
	return maxi(1, int(round(t.get_width() / w)))


func derrota_inicio() -> int:
	return DERROTA if _quadros_tira() >= DERROTA + 16 else -1


## Quadro (0..15) de uma parte do ataque que dura 'dur' quadros de fisica: cada desenho aparece
## pelo menos 1 quadro (dur >= 16) e o ultimo fica ate o fim.
static func _quadro_parte(tempo: int, dur: int) -> int:
	return clampi(int(float(tempo) * 16.0 / maxf(1.0, float(dur))), 0, 15)


func _draw() -> void:
	# voo/volta: 0..15 batendo as asas (devagar); ataque: tira gaviaozinho_ataque (preparo,
	# investida, recuperacao, 16 quadros cada); derrota: 48..63. Tudo pintado: nada de tingir.
	var n := _quadros_tira()
	var pivo := PIVO if n >= DERROTA + 16 else PIVO_ANTIGO
	var arte := "gaviaozinho"
	var q := int(_anim * 16.0 / 36.0) % 16
	var ataque := Sprites.has_art(ARTE_ATAQUE)
	var parte := -1
	var tq := 0
	match state:
		"preparo":
			parte = PREPARO
			tq = _quadro_parte(_timer, PREPARO_T)
		"investida":
			parte = INVESTIDA
			tq = _quadro_parte(_timer, _dur)
		"recuperacao":
			parte = RECUPERACAO
			tq = _quadro_parte(_timer, RECUPERA_T)
	if derrotado:
		q = DERROTA + derrota_quadro
	elif parte >= 0 and ataque:
		arte = ARTE_ATAQUE
		q = parte + tq
		n = ATAQUE_QUADROS
		pivo = PIVO
	elif parte >= 0:
		# sem a tira do ataque (arte antiga): grito no preparo, rasante na investida
		if parte == PREPARO and n >= GRITO + 16:
			q = GRITO + tq
		elif parte == INVESTIDA:
			q = RASANTE + tq
		else:
			q = tq
	Sprites.draw_bicho(self, arte, q, n, pivo, dir < 0)
	_desenha_alerta()


## O "!" em cima da cabeca: surge e treme enquanto ele vai avistando (0..11) e some no comeco
## do preparo (12..15).
func _desenha_alerta() -> void:
	if derrotado or not Sprites.has_art("exclamacao"):
		return
	var qe := -1
	if state == "voo" and _avistar > 0.0:
		qe = clampi(int(_avistar / maxf(1.0, float(tempo_avistar)) * 12.0), 0, 11)
	elif state == "preparo" and _timer < 12:
		qe = 12 + int(_timer / 3.0)
	if qe >= 0:
		Sprites.draw_art(self, "exclamacao", -8.0, -30.0, qe, 16)
