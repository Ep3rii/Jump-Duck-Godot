extends Enemy
## Mini-chefe jacare gigante (Fase 3). Vive na agua da arena (agua.tscn), entre os troncos
## boiando (tronco_boiando.gd, grupo "tronco_boiando").
##
## Ciclo (vale para os 5 golpes):
## 1. nadando: submerso, vai para baixo do pato;
## 2. aviso: bolhas na superficie marcam o ponto; salto: pula da agua contra as plataformas
##    (de 2 a 4 saltos por ciclo, mais saltos com menos vida);
## 3. MORDIDA PRESA NO TRONCO: ele escolhe o tronco do pato (o tronco em que o pato esta, ou o
##    mais perto dele) e a ponta desse tronco do lado do pato, nada submerso ate ali e faz o aviso
##    (mordida_aviso, BITE_WARN_TIME = 0,9 s): bolhas em cima da cabeca, sobe ate a superficie com
##    a boca abrindo. Entao da o bote (mordida): avanca BITE_REACH e fecha a boca na ponta do
##    tronco. Se o pato ainda esta no tronco (ou encostado na bocarra), leva dano normal e o
##    jacare solta e mergulha (recomeca o ciclo). Se o pato pulou fora a tempo, a boca CRAVA NA
##    MADEIRA: preso (PRESO_TIME, ~4 s) se debatendo, puxando o tronco (tronco.mordido(true): ele
##    afunda e treme), com estrelinhas de atordoado. Preso ele NAO machuca quem encosta: a hora
##    facil do pisao (o pato pode pisar no dorso ou na cabeca, por cima do tronco). Acabou o tempo,
##    solta o tronco e recomeca o ciclo (SOLTOU_TIME quadros sem machucar enquanto mergulha).
## Rente a superficie (fora do salto) a mascara para TOPO_RENTE px acima da agua, abaixo do pe de
## quem esta em pe num tronco: pular do tronco mordido para o vizinho e a esquiva certa e nunca
## machuca, mesmo com o corpo de 60 px passando por baixo do tronco vizinho.
## O PISAO VALE SEMPRE que o corpo esta fora d'agua (pode_levar_golpe): no salto, no aviso da
## mordida ja na superficie, no bote, preso e ate nadando rente a superficie. Pisou: perde 1 de
## vida, o ataque e interrompido (solta o tronco) e ele mergulha (ferido: a animacao de dano,
## piscando e sem machucar); depois recomeca o ciclo. Submerso fundo (nadando, aviso) ninguem
## alcanca. Encostar nele pelos lados/de baixo machuca, menos preso e ferido. 5 golpes derrotam.
## O lago da arena vai de portao a portao (sem margem seca para se esconder): o salto alcanca as
## pontas (salto so vertical ate o pato colado na borda).
## Derrotado ele NAO some: desmaia (desmaio, 16 quadros) e fica boiando no lugar (desmaiado,
## laco com olhos em X e estrelinhas), sem machucar, como plataforma de mao unica (get_rect no
## grupo "solid" so enquanto o pe do pato esta acima do dorso). A arena libera a saida pelo
## sinal defeated, como antes.
## Sem barra de vida: cada golpe deixa uma marca que fica ate o fim da luta (linha da tira =
## golpes levados: galo, crista lascada e dente a menos, olho roxo, verde apagado e suor) e ele
## fica mais lento para nadar e se mexer. A luta comeca pela arena (arena_chefe.gd,
## Mecanicas/ArenaChefe da fase 3): quando os portoes fecham ela chama comecar_luta(); se o pato
## reaparece fora, reiniciar_luta().

const DISPLAY_NAME := "JACARÉ GIGANTE"
const SWIM_SPEED := 2.5
const WARN_TIME := 45
const BITE_WARN_TIME := 54  # 0,9 s de aviso antes do bote (bolhas + boca abrindo)
const BITE_TIME := 10  # bote: avanca e fecha a boca
const MORDEU_TIME := 18  # acertou o pato: segura a boca fechada um instante e mergulha
const PRESO_TIME := 240  # boca cravada no tronco (4 s; menos 15 quadros a cada golpe levado)
const HURT_TIME := 50
const LEAP_GRAVITY := 0.25
const SURFACE_DEPTH := 8.0  # na superficie a barriga fica 8 px abaixo da linha d'agua
## Preso: a barriga fica PRESO_DEPTH px abaixo da origem do tronco (a superficie dele); com isso
## a maxila passa por cima da madeira e a mandibula por baixo (arte: VAO_PRESO / LIFT_PRESO em
## tools/arte/revisao_32_jacare.py).
const PRESO_DEPTH := 8.0
const DEEP := 26.0  # submerso
const HALF_W := 30.0  # 60 px de colisao (a arte tem 88: a ponta da cauda e o focinho ficam de fora)
const HEIGHT := 16.0  # corpo de ~16 px acima da barriga (cabeca e cristas mais altas)
const BITE_REACH := 10.0  # o bote avanca ate 10 px
const BITE_SPEED := 4.0
## Do pivo ate a coluna da arte em que fica a ponta do tronco mordido (VAO_PRESO - PIVO.x).
const PRESO_ALCANCE := 27.0
## Do pivo ate o comeco da cabeca e ate a ponta do focinho (colunas 56 e 85 da arte).
const CABECA_X := 12.0
const FOCINHO_X := 41.0
const DESMAIO_TIME := 60  # quadros do desmaio (16 quadros da tira, tocados 1 vez)
const DESMAIADO_FPS := 12.0
const PRESO_FPS := 20.0
## Plataforma do jacare desmaiado: o dorso achatado (colunas 28..59 do quadro, topo 12 px acima
## da barriga), com a barriga na altura do nado (SURFACE_DEPTH): 4 px de dorso fora d'agua.
const PLAT_MEIA := 16.0
const PLAT_TOPO := 12.0
const PLAT_ALTURA := 6.0
const Z_SALTO := -470  # absoluto: na frente do Jogador (-500) e da Agua (-480), atras das Dicas
const Z_BOLHAS := -479  # absoluto: logo na frente da Agua (-480), que cobriria as bolhas do aviso
## Preso: _frente redesenha a cabeca na frente do tronco (-475), para os dentes de cima ficarem
## cravados POR CIMA da madeira; o corpo continua atras dele. O pato (Jogador -500) ja fica atras
## do tronco, entao nao existe z "na frente do tronco e atras do pato": por isso _frente so
## desenha as linhas da cabeca ENTRE a linha do pe do pato no tronco (o topo do tronco) e a linha
## d'agua (os dentes sobre a madeira). Maxila, olhos e estrelinhas, acima do topo do tronco, ficam
## com o no principal (z das Entidades, atras do pato): o pato parado na ponta do tronco ou que
## pousa na cabeca nunca fica coberto. So um pato nadando colado no focinho pode ter ate 3 linhas
## cobertas pelos dentes (e encostar no preso nao machuca).
const Z_PRESO := -474
## Fora do salto (e do preso), a mascara nao sobe mais que TOPO_RENTE px acima da linha d'agua.
## O pe do pato parado num tronco fica 6 px acima da superficie (TOPO do tronco_boiando.gd),
## afundando ate 2 px com ele em cima: com o topo em -4 a mascara do jacare na superficie (aviso
## do bote, bote, nadando rente) nunca encosta em quem esta em pe num tronco, nem no VIZINHO do
## tronco mordido (o corpo de 60 px passa por baixo dele). Quem pula do tronco para o lado na hora
## certa nao leva dano por esquivar. O pisao continua valendo (o topo ainda fica acima da agua).
const TOPO_RENTE := 4.0
## Depois de soltar o tronco (fim do preso), quadros sem machucar enquanto ele mergulha: o pivo
## esta a 27 px da ponta e a mascara (HALF_W 30) entra 3 px no tronco em que o pato pode estar.
const SOLTOU_TIME := 20
const Sprites := preload("res://scripts/nucleo/sprites.gd")
## chefe_jacare.png (tools/arte/revisao_32_jacare.py): quadros de 88x36, 16 por estado:
## 0..15 nado, 16..31 salto (um quadro por fase do arco: 16 saindo da agua .. 31 caindo),
## 32..47 mordida (abertura: 32 fechada, tambem o estalo da mordida que acerta; 47 escancarada),
## 48..63 preso (boca cravada no tronco, se debatendo; laco), 64..79 dano (pisao, tocado 1 vez
## no estado ferido), 80..95 desmaio (tocado 1 vez), 96..111 desmaiado (laco).
const QUADROS := 112
const QUADRO_W := 88.0
const Q_NADO := 0
const Q_SALTO := 16
const Q_MORDIDA := 32
const Q_PRESO := 48
const Q_DANO := 64
const Q_DESMAIO := 80
const Q_DESMAIADO := 96
## Cada linha da tira (36 px de altura) e um estagio de dano: linha 0 inteiro, 1..4 = golpes
## levados. Uma tira de 1 linha so tambem funciona.
const LINHA_H := 36.0
## Ponto da barriga no quadro de 88x36 px (PX e B em revisao_32_jacare.py). O X e recalculado
## pela largura real do quadro (_pivo), entao uma tira de outra largura nao desalinha.
const PIVO := Vector2(44, 30)
## Coluna da arte em que comeca a cabeca (o que _frente redesenha na frente do tronco).
const COLUNA_CABECA := 56.0


var state := "espera"  # espera | nadando | aviso | salto | mordida_aviso | mordida | preso | ferido | desmaio | desmaiado
var water: Node2D = null
var dir := -1
var leaps_left := 2
var _timer := 0
var _target_x := 0.0
var _vy := 0.0
var _mouth := 0.0
var _anim := 0.0
var _bolhas: Node2D = null  # filho que desenha as bolhas do aviso na frente da agua
var _pos0 := Vector2.ZERO  # posicao inicial (reiniciar_luta)
var _vy0 := 0.0  # velocidade de saida do salto (escolhe o quadro pela fase do arco)
## No salto o chefe vai para a frente da agua (Z_SALTO); a parte ainda debaixo da linha d'agua e
## desenhada por este filho no z das Entidades (atras da agua), onde o veu em quadriculado do
## lago a cobre como cobre o resto do corpo submerso (sem alfa e sem tinta).
var _debaixo: Node2D = null
var _frente: Node2D = null  # preso: a cabeca acima da agua na frente do tronco (Z_PRESO)
var _z_base := 0  # z absoluto do chefe fora do salto (o das Entidades)
var _y_boia := 0.0  # altura (barriga) em que boia desmaiado
var _caindo_ferido := false  # pisado no ar (salto): cai com gravidade ate a agua antes de mergulhar
## Mordida: o tronco escolhido (null = sem tronco na agua: morde a agua do lado do pato), o x
## final do bote (pivo com a boca na ponta do tronco) e se o bote pegou o pato.
var _tronco: Node2D = null
var _bite_x := 0.0
var _bite_dir := 1  # para onde ele olha no bote (para a ponta do tronco)
var _acertou := false
var _carencia := 0  # quadros sem machucar depois de soltar o tronco (SOLTOU_TIME)


func sombra_largura() -> float:
	return 0.0


func _enemy_ready() -> void:
	add_to_group("chefe")
	max_hp = 5
	hp = max_hp
	hurt_frames = HURT_TIME
	effect_offset = Vector2(0, -10)
	particula_derrota = "respingo"
	particulas_qtd = 30
	_bolhas = Node2D.new()
	_bolhas.z_as_relative = false
	_bolhas.z_index = Z_BOLHAS
	_bolhas.visible = false
	_bolhas.draw.connect(_draw_bubbles)
	add_child(_bolhas)
	_z_base = _z_absoluto()
	_debaixo = Node2D.new()
	_debaixo.name = "Debaixo"
	_debaixo.z_as_relative = false
	_debaixo.z_index = _z_base
	_debaixo.visible = false
	_debaixo.draw.connect(func() -> void: _draw_cortado(_debaixo, _quadro(), false, true))
	add_child(_debaixo)
	_frente = Node2D.new()
	_frente.name = "Frente"
	_frente.z_as_relative = false
	_frente.z_index = Z_PRESO
	_frente.visible = false
	_frente.draw.connect(func() -> void:
		_draw_cortado(_frente, _quadro(), true, false, COLUNA_CABECA, _y_pe_tronco()))
	add_child(_frente)
	for w in get_tree().get_nodes_in_group("agua"):
		if w.get_rect().has_point(position + Vector2(0, -2)):
			water = w
			break
	if water != null:
		position.y = _surface() + DEEP
	_pos0 = position


## Golpes ja levados (0..4): escolhe a linha de dano da tira e deixa o bicho mais lento.
func dano() -> int:
	return clampi(max_hp - hp, 0, max_hp - 1)


## Chamado pela arena quando os portoes terminam de fechar.
func comecar_luta(_arena: Node = null) -> void:
	if state != "espera" or water == null:
		return
	state = "nadando"
	leaps_left = 2
	_pick_leap_target(_player())
	Game.partida.set_boss(DISPLAY_NAME, hp, max_hp)  # so os valores: o HUD nao desenha mais barra
	Game.audio.play_sfx("splash")


## Chamado pela arena quando o pato reaparece fora dela (checkpoint): tudo como no inicio.
func reiniciar_luta() -> void:
	if derrotado:
		return  # desmaiado fica boiando ate o fim da fase
	_solta_tronco()
	state = "espera"
	hp = max_hp
	_hurt_until = -1
	modulate.a = 1.0
	position = _pos0
	if water != null:
		position.y = _surface() + DEEP
	dir = -1
	_timer = 0
	_vy = 0.0
	_mouth = 0.0
	_acertou = false
	_carencia = 0
	_caindo_ferido = false
	leaps_left = 2
	Game.partida.clear_boss()
	queue_redraw()


func _surface() -> float:
	return water.surface_y() + SURFACE_DEPTH


## Altura da barriga presa no tronco (acompanha o tronco afundando e tremendo).
func _preso_y() -> float:
	if _tronco != null and is_instance_valid(_tronco):
		return _tronco.position.y + PRESO_DEPTH
	return _surface()


func get_mask() -> Rect2:
	var r := Rect2(roundf(position.x) - HALF_W, roundf(position.y) - HEIGHT, HALF_W * 2.0, HEIGHT)
	if state == "mordida" or state == "preso":
		# a bocarra avanca para a frente (no preso, a cabeca por cima da ponta do tronco: pisar
		# nela tambem vale)
		var reach_x := roundf(position.x) + FOCINHO_X * dir
		r = r.expand(Vector2(reach_x, r.position.y))
	if state != "salto" and state != "preso" and water != null:
		# rente a superficie a mascara fica abaixo do pe de quem esta em pe nos troncos
		var topo: float = water.surface_y() - TOPO_RENTE
		if r.position.y < topo:
			r = Rect2(r.position.x, topo, r.size.x, maxf(r.end.y - topo, 0.0))
	return r


func stomp_line_y() -> float:
	return position.y - 11.0


func harmful() -> bool:
	return hp > 0 and not is_hurt() and _carencia <= 0 \
		and not (state in ["preso", "ferido", "espera", "desmaio", "desmaiado"])


## Pode levar golpe (pisao ou caixa) agora? Em qualquer estado da luta, desde que o corpo esteja
## para fora d'agua (topo da mascara acima da linha d'agua): submerso fundo ninguem alcanca. Fora
## da luta (espera), ainda piscando (ferido) e desmaiado nao conta.
func pode_levar_golpe() -> bool:
	if hp <= 0 or derrotado or water == null:
		return false
	if state in ["espera", "ferido", "desmaio", "desmaiado"]:
		return false
	return get_mask().position.y < water.surface_y()


func hit(damage: int = 1) -> void:
	if not pode_levar_golpe() or is_hurt():
		return
	var estava := state
	super(damage)
	if hp > 0:
		_ferir(estava)


## Levou golpe e ainda tem vida: o ataque em curso acaba (boca fecha, solta o tronco) e ele
## mergulha ferido (HURT_TIME, animacao de dano piscando e sem machucar); depois recomeca o
## ciclo. Pisado no ar (salto), primeiro cai com gravidade ate a agua.
func _ferir(estava: String) -> void:
	_solta_tronco()
	state = "ferido"
	_timer = HURT_TIME
	_mouth = 0.0
	_caindo_ferido = estava == "salto" and position.y < _surface()
	_vy = maxf(_vy, 1.0) if _caindo_ferido else 0.0
	Game.partida.boss_hp = hp


## Derrotado: nao some (nem chama o enemy.defeat(), que tiraria o no da arvore). Desmaia no
## lugar e fica boiando como plataforma; a arena recebe o sinal defeated e libera a saida.
func defeat() -> void:
	# pisado no ar (salto): cai com gravidade ate a agua antes de boiar (ver "desmaio")
	var no_ar := state == "salto" and position.y < _surface() - 4.0
	_solta_tronco()
	hp = 0
	derrotado = true
	stompable = false
	state = "desmaio"
	_timer = DESMAIO_TIME
	_mouth = 0.0
	_vy = 1.0 if no_ar else 0.0
	_caindo_ferido = false
	_y_boia = roundf(_surface())
	remove_from_group("enemy")  # o pato nao se machuca nem pisa mais nele
	remove_from_group("sombra")
	if _pisca != null and _pisca.is_valid():
		_pisca.kill()
	modulate.a = 1.0
	Game.partida.boss_hp = 0
	Game.partida.clear_boss()
	Game.audio.play_sfx("stomp")
	Game.audio.play_sfx("complete")
	for path in alvos_ao_derrotar:
		var alvo := get_node_or_null(path)
		if alvo != null and alvo.has_method("set_active"):
			alvo.set_active(true)
	Particulas.emit(get_tree(), particula_derrota, position + effect_offset, 12)
	defeated.emit()


## Dorso do jacare desmaiado (plataforma de mao unica, ver _atualiza_plataforma).
func get_rect() -> Rect2:
	return Rect2(roundf(position.x) - PLAT_MEIA, _y_boia - PLAT_TOPO, PLAT_MEIA * 2.0, PLAT_ALTURA)


## Mao unica: so e solido enquanto o pe do pato esta no dorso ou acima dele. Nadando por baixo
## ou pulando de dentro d'agua o pato atravessa; caindo de cima, pousa e anda nele.
func _atualiza_plataforma() -> void:
	var p := _player()
	var por_cima := false
	if p != null and not p.is_queued_for_deletion() and p.has_method("get_mask") \
			and not ("player_state" in p and p.player_state == "dead"):
		var m: Rect2 = p.get_mask()
		por_cima = m.end.y <= get_rect().position.y + 0.01
	if por_cima and not is_in_group("solid"):
		add_to_group("solid")
	elif not por_cima and is_in_group("solid"):
		remove_from_group("solid")


## Usado pelos testes para pular direto para um estado. "mordida_aviso", "mordida" e "preso"
## escolhem antes o tronco mais perto do pato (como no ciclo). "mordida_aviso" fica onde ele
## emerge (_target_x, BITE_REACH antes da ponta); "mordida" e "preso" ja ficam no fim do bote
## (_bite_x), com a boca na ponta do tronco ("mordida" fecha no proximo quadro, "preso" crava).
func force_state(s: String, frames := 999) -> void:
	if s == "dor":
		s = "preso"  # nome antigo (o estado "dor de dente" virou a mordida presa no tronco)
	_carencia = 0
	_solta_tronco()  # saindo de um preso: o tronco mordido volta a boiar
	if s in ["mordida_aviso", "mordida", "preso"]:
		_pick_bite_spot(_player())
		dir = _bite_dir
		position.x = _target_x if s == "mordida_aviso" else _bite_x
	state = s
	_timer = frames
	if s == "mordida_aviso" or s == "mordida":
		position.y = _surface()
		_acertou = false
		if s == "mordida":
			_mouth = 1.0
	elif s == "preso":
		_prende()
		_timer = frames


func _player() -> Node2D:
	return get_tree().get_first_node_in_group("player")


func _clamp_x(x: float) -> float:
	var r: Rect2 = water.get_rect()
	return clampf(x, r.position.x + HALF_W + 4.0, r.end.x - HALF_W - 4.0)


func _physics_process(_delta: float) -> void:
	if Game.estado.game_state != "playing" or water == null:
		return
	_anim += 1.0
	var p := _player()
	# pisao vale em qualquer ataque com o corpo fora d'agua (pode_levar_golpe)
	stompable = pode_levar_golpe()
	if state != "espera":
		_timer -= 1
	if _carencia > 0:
		_carencia -= 1

	match state:
		"espera":
			pass  # quem acorda o chefe e a arena (comecar_luta)
		"desmaio":
			if _vy > 0.0:
				# derrotado no ar: cai como no fim do salto ate a linha em que vai boiar
				_vy += LEAP_GRAVITY
				position.y = minf(position.y + _vy, _y_boia)
				if position.y >= _y_boia:
					_vy = 0.0
					Game.audio.play_sfx("splash")
					Particulas.emit(get_tree(), "respingo", Vector2(position.x, water.surface_y()), 10)
			else:
				position.y = move_toward(position.y, _y_boia, 0.5)
			if _timer <= 0:
				state = "desmaiado"
				position.y = _y_boia
		"desmaiado":
			position.y = _y_boia
		"nadando":
			position.y = move_toward(position.y, _surface() + DEEP, 1.5)
			var dx := _target_x - position.x
			var vel := SWIM_SPEED - 0.25 * dano()  # cansado: nada mais devagar a cada golpe
			if absf(dx) > 1.0:
				dir = 1 if dx > 0 else -1
				position.x += clampf(dx, -vel, vel)
			elif absf(position.y - (_surface() + DEEP)) < 1.0:
				if leaps_left > 0:
					state = "aviso"
					_timer = WARN_TIME
				else:
					# chegou do lado da ponta do tronco: vira para ela e comeca o aviso do bote
					dir = _bite_dir
					state = "mordida_aviso"
					_timer = BITE_WARN_TIME
					_acertou = false
		"aviso":
			if _timer <= 0:
				_start_leap(p)
		"salto":
			_vy += LEAP_GRAVITY
			position.y += _vy
			if _vy > 0.0 and position.y >= _surface():
				Game.audio.play_sfx("splash")
				leaps_left -= 1
				state = "nadando"
				if leaps_left > 0:
					_pick_leap_target(p)
				else:
					_pick_bite_spot(p)
		"mordida_aviso":
			# sobe ate a superficie com a boca abrindo (bolhas em cima da cabeca)
			position.y = move_toward(position.y, _surface(), 0.6)
			_mouth = clampf(1.0 - float(_timer) / BITE_WARN_TIME, 0.0, 1.0)
			if _timer <= 0:
				position.y = _surface()
				state = "mordida"
				_timer = BITE_TIME
				_mouth = 1.0
				Game.audio.play_sfx("bite")
		"mordida":
			if _acertou:
				# pegou o pato: segura a boca fechada e depois mergulha
				_mouth = 0.0
				if _timer <= 0:
					_restart_cycle(p)
			else:
				position.x = move_toward(position.x, _bite_x, BITE_SPEED)
				if absf(position.x - _bite_x) < 0.5 or _timer <= 0:
					_fecha_boca(p)
		"preso":
			position.y = _preso_y()
			if _timer <= 0:
				_solta_tronco()
				Particulas.emit(get_tree(), "respingo", Vector2(position.x + FOCINHO_X * 0.5 * dir, water.surface_y()), 6)
				_restart_cycle(p)
				_carencia = SOLTOU_TIME  # mergulhando: nao machuca quem ficou na ponta do tronco
		"ferido":
			if _caindo_ferido:
				# pisado no meio do salto: termina a queda (mesma gravidade do salto) e so entao
				# afunda
				_vy += LEAP_GRAVITY
				position.y = minf(position.y + _vy, _surface())
				if position.y >= _surface():
					_caindo_ferido = false
					_vy = 0.0
					Game.audio.play_sfx("splash")
			else:
				position.y = move_toward(position.y, _surface() + DEEP, 1.0)
			if _timer <= 0 and not _caindo_ferido:
				_restart_cycle(p)
	# no salto o chefe passa na frente do pato (Jogador -500) e da agua (-480), para o ataque ficar
	# legivel; nos outros estados volta para o z das Entidades (o pato fica na frente e a agua
	# cobre o que esta submerso)
	z_as_relative = state != "salto"
	z_index = Z_SALTO if state == "salto" else 0
	_bolhas.visible = state == "aviso" or state == "mordida_aviso"
	if _bolhas.visible:
		# no aviso do bote as bolhas sobem em cima da cabeca (a boca que vai abrir)
		_bolhas.position.x = roundf((CABECA_X + FOCINHO_X) * 0.5) * dir if state == "mordida_aviso" else 0.0
		_bolhas.queue_redraw()
	_debaixo.visible = state == "salto"
	if _debaixo.visible:
		_debaixo.queue_redraw()
	_frente.visible = state == "preso"
	if _frente.visible:
		_frente.queue_redraw()
	if derrotado:
		_atualiza_plataforma()
	queue_redraw()


## Fim do bote: a boca fecha na ponta do tronco. Pegou o pato (ainda no tronco ou encostado na
## bocarra): dano normal e ele solta. Senao crava na madeira e fica preso.
func _fecha_boca(p: Node2D) -> void:
	position.x = _bite_x
	var pegou := false
	if p != null and is_instance_valid(p) and p.has_method("get_mask") \
			and "player_state" in p and p.player_state == "alive":
		if _tronco != null and is_instance_valid(_tronco) and _tronco.has_method("pato_em_cima") \
				and _tronco.pato_em_cima():
			pegou = true
		elif _boca_rect().intersects(p.get_mask()):
			pegou = true
	Particulas.emit(get_tree(), "respingo", Vector2(position.x + FOCINHO_X * 0.7 * dir, water.surface_y()), 8)
	if pegou:
		_acertou = true
		_timer = MORDEU_TIME
		_mouth = 0.0
		if p.has_method("take_damage"):
			p.take_damage(position.x)
		return
	state = "preso"
	_prende()


## Crava a boca no tronco escolhido (preso).
func _prende() -> void:
	state = "preso"
	_timer = PRESO_TIME - 15 * dano()
	_mouth = 1.0
	if _tronco != null and is_instance_valid(_tronco):
		if _tronco.has_method("mordido"):
			_tronco.mordido(true)
		position.y = _preso_y()
	else:
		position.y = _surface()
	Game.audio.play_sfx("stomp")


func _solta_tronco() -> void:
	if _tronco != null and is_instance_valid(_tronco) and _tronco.has_method("mordido"):
		_tronco.mordido(false)


## Retangulo da bocarra fechando (do comeco da cabeca ate a ponta do focinho).
func _boca_rect() -> Rect2:
	var x0 := position.x + CABECA_X * dir
	var x1 := position.x + FOCINHO_X * dir
	var y0: float = water.surface_y() - 16.0
	return Rect2(minf(x0, x1), y0, absf(x1 - x0), 22.0)


func _restart_cycle(p: Node2D) -> void:
	_solta_tronco()
	state = "nadando"
	_mouth = 0.0
	_acertou = false
	leaps_left = 2 + int((max_hp - hp) / 2.0)  # mais saltos com menos vida
	_pick_leap_target(p)


func _pick_leap_target(p: Node2D) -> void:
	_target_x = _clamp_x(p.position.x if p != null else position.x)


## Troncos boiando neste lago.
func _troncos() -> Array:
	var r: Rect2 = water.get_rect()
	var out := []
	for t in get_tree().get_nodes_in_group("tronco_boiando"):
		if not t.has_method("get_rect"):
			continue
		var tr: Rect2 = t.get_rect()
		if tr.end.x > r.position.x and tr.position.x < r.end.x and absf(t.position.y - water.surface_y()) <= 8.0:
			out.append(t)
	return out


## Escolhe o tronco do bote (o do pato ou o mais perto dele) e a ponta do lado do pato: _bite_x
## e o pivo com a boca cravada na ponta; _target_x e onde ele emerge (BITE_REACH antes, para o
## bote). Uma ponta sem espaco na agua para o corpo (colada na margem) troca pela outra.
func _pick_bite_spot(p: Node2D) -> void:
	_tronco = null
	var px := p.position.x if p != null else position.x
	var melhor: Node2D = null
	var melhor_d := INF
	for t in _troncos():
		var tr: Rect2 = t.get_rect()
		var d := 0.0 if t.pato_em_cima() else absf(clampf(px, tr.position.x, tr.end.x) - px)
		if d < melhor_d:
			melhor_d = d
			melhor = t
	if melhor == null:
		# sem tronco: morde do lado do pato, como se houvesse uma ponta de tronco ali
		dir = 1 if px > position.x else -1
		_bite_dir = dir
		_bite_x = _clamp_x(px - (PRESO_ALCANCE + 6.0) * dir)
		_target_x = _clamp_x(_bite_x - BITE_REACH * dir)
		return
	_tronco = melhor
	var r: Rect2 = melhor.get_rect()
	# pontas: esquerda (jacare a esquerda olhando para a direita) e direita
	var opcoes := [[r.position.x, 1], [r.end.x, -1]]
	if absf(px - r.end.x) < absf(px - r.position.x):
		opcoes.reverse()
	var escolha: Array = opcoes[0]
	for o: Array in opcoes:
		var bx: float = o[0] - PRESO_ALCANCE * o[1]
		if is_equal_approx(_clamp_x(bx), bx):
			escolha = o
			break
	dir = escolha[1]
	_bite_dir = dir
	_bite_x = _clamp_x(escolha[0] - PRESO_ALCANCE * dir)
	_target_x = _clamp_x(_bite_x - BITE_REACH * dir)


## Salta ate a altura do pato (se ele esta acima da agua) ou um pouco acima da superficie.
func _start_leap(p: Node2D) -> void:
	var peak := _surface() - 48.0
	if p != null and p.position.y < water.surface_y():
		peak = p.position.y + 2.0
	peak = clampf(peak, _surface() - 130.0, _surface() - 32.0)
	position.y = _surface()
	_vy = -sqrt(2.0 * LEAP_GRAVITY * (position.y - peak))
	_vy0 = -_vy
	state = "salto"
	_mouth = 1.0
	Game.audio.play_sfx("splash")


# ---------------------------------------------------------------- desenho
## Quadros na tira gravada (112 na arte do lote 32).
static func _n_quadros(t: Texture2D) -> int:
	if t == null:
		return QUADROS
	return maxi(1, roundi(t.get_width() / QUADRO_W))


## z absoluto deste no agora (soma dos z relativos ate o primeiro absoluto).
func _z_absoluto() -> int:
	var z := 0
	var n: Node = self
	while n is CanvasItem:
		var ci := n as CanvasItem
		z += ci.z_index
		if not ci.z_as_relative:
			break
		n = n.get_parent()
	return clampi(z, RenderingServer.CANVAS_ITEM_Z_MIN, RenderingServer.CANVAS_ITEM_Z_MAX)


## Quadro da tira para o estado atual.
func _quadro() -> int:
	var q := Q_NADO + int(_anim * 16.0 / (36.0 + 6.0 * dano())) % 16  # nado (cansado: com mais calma)
	match state:
		"salto":
			# um quadro por fase do arco: saindo da agua (16) .. apice (~23) .. caindo (31)
			var v0 := maxf(_vy0, 0.01)
			q = Q_SALTO + clampi(int(remap(_vy, -v0, v0, 0.0, 15.0)), 0, 15)
		"mordida_aviso", "mordida":
			q = Q_MORDIDA + clampi(int(_mouth * 15.0), 0, 15)
		"preso":
			q = Q_PRESO + int(_anim * PRESO_FPS / 60.0) % 16
		"ferido":
			# pisao: amassado com o POW, grita de olhos apertados, sacode a cabeca e volta (1 vez)
			q = Q_DANO + clampi(int((HURT_TIME - _timer) * 16.0 / HURT_TIME), 0, 15)
		"desmaio":
			q = Q_DESMAIO + clampi(int((DESMAIO_TIME - _timer) * 16.0 / DESMAIO_TIME), 0, 15)
		"desmaiado":
			q = Q_DESMAIADO + int(_anim * DESMAIADO_FPS / 60.0) % 16
	return q


func _draw() -> void:
	if not Sprites.has_art("chefe_jacare"):
		return
	var q := _quadro()
	if state == "salto":
		# na frente da agua (Z_SALTO) so as linhas acima da linha d'agua; as de baixo ficam com
		# _debaixo, atras da agua, sob o veu em quadriculado do lago
		_draw_cortado(self, q, true, false)
	else:
		# atras da agua (z das Entidades): o quadro inteiro opaco; a parte submersa recebe o veu
		# em quadriculado do lago (agua.gd), sem alfa nem tinta
		_draw_cortado(self, q, true, true)


## Pivo do quadro pela largura real da tira (centro em X, barriga em Y), em px inteiros.
func _pivo(fw: float) -> Vector2:
	return Vector2(floorf(fw * Sprites.ART_SCALE * 0.5), PIVO.y)


## Linha (y do mundo) do pe do pato em pe no tronco mordido (o topo do tronco): o _frente do
## preso so desenha dela para baixo. Sem tronco, a linha d'agua (o _frente nao desenha nada).
func _y_pe_tronco() -> float:
	if _tronco != null and is_instance_valid(_tronco) and _tronco.has_method("get_rect"):
		var tr: Rect2 = _tronco.get_rect()
		return tr.position.y
	return water.surface_y() if water != null else position.y


## Desenha em 'ci' o quadro q (na linha do dano acumulado) dividido na linha d'agua: as linhas
## de cima se 'cima', as de baixo se 'baixo'. 'col0' pula as colunas da arte antes dela e
## 'y_min' (y do mundo) pula as linhas acima dele (o _frente do preso so redesenha os dentes da
## cabeca, entre o topo do tronco e a agua).
func _draw_cortado(ci: CanvasItem, q: int, cima: bool, baixo: bool, col0 := 0.0, y_min := -INF) -> void:
	var t := Sprites.art("chefe_jacare")
	if t == null or water == null:
		return
	var n := _n_quadros(t)
	var fw := t.get_width() / float(n)
	var linhas := maxi(1, int(t.get_height() / LINHA_H))
	var fh := float(t.get_height()) / linhas
	var sy := fh * mini(dano(), linhas - 1)
	var esc := Sprites.ART_SCALE
	var pv := _pivo(fw)
	col0 = clampf(col0, 0.0, fw - 1.0)
	var w := fw - col0
	# linha do quadro (em px da textura) que fica na linha d'agua
	var corte := clampf(roundf((water.surface_y() - global_position.y + pv.y) / esc), 0.0, fh)
	var r0 := 0.0
	if y_min > -INF:
		r0 = clampf(roundf((y_min - global_position.y + pv.y) / esc), 0.0, fh)
	var sx := posmod(q, n) * fw + col0
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2(-1, 1) if dir < 0 else Vector2.ONE)
	if cima and corte > r0:
		ci.draw_texture_rect_region(t, Rect2(Vector2(-pv.x + col0 * esc, -pv.y + r0 * esc), Vector2(w, corte - r0) * esc),
			Rect2(sx, sy + r0, w, corte - r0))
	if baixo and corte < fh:
		ci.draw_texture_rect_region(t, Rect2(Vector2(-pv.x + col0 * esc, -pv.y + corte * esc), Vector2(w, fh - corte) * esc),
			Rect2(sx, sy + corte, w, fh - corte))
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## Bolhas do aviso em pixel art (cores da ENDESGA 32): aneis brancos de 5x5 e 3x3 com contorno
## escuro de 1 px (leem contra o ciano da superficie e o azul da agua), presos a grade, que sobem
## na frente do jacare e estouram na linha da agua (nunca passam dela). Na superficie, meias-bolhas
## que brotam e somem no ponto do salto. Quem desenha e o filho _bolhas (Z_BOLHAS): no proprio
## chefe elas ficariam atras do corpo e debaixo da agua, que as apagava.
const COR_BOLHA := Color("#2ce8f5")
const COR_BRILHO := Color("#ffffff")
const COR_CONTORNO_BOLHA := Color("#124e89")
const BOLHA_GRANDE := [Vector2i(1, 0), Vector2i(2, 0), Vector2i(3, 0), Vector2i(0, 1), Vector2i(4, 1),
	Vector2i(0, 2), Vector2i(4, 2), Vector2i(0, 3), Vector2i(4, 3), Vector2i(1, 4), Vector2i(2, 4),
	Vector2i(3, 4)]
const BOLHA_GRANDE_CONTORNO := [Vector2i(1, -1), Vector2i(2, -1), Vector2i(3, -1), Vector2i(0, 0),
	Vector2i(4, 0), Vector2i(-1, 1), Vector2i(5, 1), Vector2i(-1, 2), Vector2i(5, 2), Vector2i(-1, 3),
	Vector2i(5, 3), Vector2i(0, 4), Vector2i(4, 4), Vector2i(1, 5), Vector2i(2, 5), Vector2i(3, 5)]
const BOLHA_PEQUENA := [Vector2i(1, 0), Vector2i(0, 1), Vector2i(2, 1), Vector2i(1, 2)]
const BOLHA_PEQUENA_CONTORNO := [Vector2i(1, -1), Vector2i(0, 0), Vector2i(2, 0), Vector2i(-1, 1),
	Vector2i(3, 1), Vector2i(0, 2), Vector2i(2, 2), Vector2i(1, 3)]
## meia-bolha na linha da agua (base em y = 0, que fica na linha da agua): miolo ciano
const DOMO := [Vector2i(1, -2), Vector2i(0, -1), Vector2i(2, -1)]
const DOMO_MIOLO := [Vector2i(1, -1)]
const DOMO_CONTORNO := [Vector2i(1, -3), Vector2i(0, -2), Vector2i(2, -2), Vector2i(-1, -1), Vector2i(3, -1)]


func _pixels(o: Vector2, forma: Array, cor: Color) -> void:
	for c: Vector2i in forma:
		_bolhas.draw_rect(Rect2(o.x + c.x, o.y + c.y, 1, 1), cor)


## bolhas.png (lote de ambiente/particulas): linhas de 8 px de altura -- 0 pequena, 1 media,
## 2 grande, 16 quadros de 8x8 (subindo/balancando e, nos ultimos 4, estourando) -- e a linha 3
## com o domo de aviso em quadros de 16x8. Sem a peca (ou com outro formato), as listas de
## pixels acima continuam como reserva.
const BOLHAS := "bolhas"
const BOLHA_Q := 8.0


func _bolhas_arte() -> Texture2D:
	if not Sprites.has_art(BOLHAS):
		return null
	var t := Sprites.art(BOLHAS)
	if t == null or t.get_height() < BOLHA_Q * 2.0 or t.get_width() < BOLHA_Q * 16.0:
		return null
	return t


func _bolha_arte(t: Texture2D, linha: int, q: int, centro: Vector2) -> void:
	_bolhas.draw_texture_rect_region(t, Rect2(centro - Vector2(BOLHA_Q, BOLHA_Q) * 0.5, Vector2(BOLHA_Q, BOLHA_Q)),
		Rect2(posmod(q, 16) * BOLHA_Q, linha * BOLHA_Q, BOLHA_Q, BOLHA_Q))


func _draw_bubbles() -> void:
	var t := (BITE_WARN_TIME if state == "mordida_aviso" else WARN_TIME) - _timer
	var top := roundf(water.surface_y() - position.y)
	var arte := _bolhas_arte()
	if arte != null:
		_draw_bubbles_arte(arte, t, top)
		return
	for i in 4:
		var k := fposmod(t * 0.6 + i * 9.0, 30.0)
		var bx := roundf(-10.0 + i * 6.0 + sin((t + i * 7) * 0.3) * 1.0)
		var by := roundf(top + 22.0 - k)
		if by >= top + 3.0:
			var grande := i % 2 == 1
			var lado := 5.0 if grande else 3.0
			var o := Vector2(bx - floorf(lado * 0.5), by - lado)
			_pixels(o, BOLHA_GRANDE_CONTORNO if grande else BOLHA_PEQUENA_CONTORNO, COR_CONTORNO_BOLHA)
			_pixels(o, BOLHA_GRANDE if grande else BOLHA_PEQUENA, COR_BRILHO)
			if grande:
				_bolhas.draw_rect(Rect2(o.x + 1, o.y + 1, 1, 1), COR_BOLHA)
		elif k < 26.0:
			# estouro na linha da agua: 4 pingos simetricos que se afastam e somem
			var d := 2.0 if k < 24.0 else 3.0
			for v: Vector2 in [Vector2(-d, 0), Vector2(d, 0), Vector2(-1, -d + 1), Vector2(1, -d + 1)]:
				_bolhas.draw_rect(Rect2(bx + v.x, top - 1.0 + v.y, 1, 1), COR_BRILHO)
	# meias-bolhas na linha da agua, juntas no ponto do salto: cada uma brota e some por vez
	for j in 3:
		if int((t + j * 5) / 6.0) % 3 == 0:
			continue
		var o := Vector2(-9.0 + j * 7.0, top)
		_pixels(o, DOMO_CONTORNO, COR_CONTORNO_BOLHA)
		_pixels(o, DOMO, COR_BRILHO)
		_pixels(o, DOMO_MIOLO, COR_BOLHA)


## As mesmas bolhas do aviso com os quadros de bolhas.png (mesmo caminho e mesmo ritmo).
func _draw_bubbles_arte(arte: Texture2D, t: int, top: float) -> void:
	for i in 4:
		var k := fposmod(t * 0.6 + i * 9.0, 30.0)
		var bx := roundf(-10.0 + i * 6.0 + sin((t + i * 7) * 0.3) * 1.0)
		var by := roundf(top + 22.0 - k)
		var linha := 1 if i % 2 == 1 else 0
		if by >= top + 3.0:
			# 2..11: subindo e balancando (0-1 = nascendo, so no fundo)
			var q := 2 + (int(t / 3.0) + i * 3) % 10 if k > 3.0 else int(k / 2.0)
			_bolha_arte(arte, linha, q, Vector2(bx, by - 3.0))
		elif k < 26.0:
			# estouro na linha da agua: os 4 ultimos quadros da tira
			_bolha_arte(arte, linha, 12 + clampi(int((k - 19.0) / 7.0 * 4.0), 0, 3), Vector2(bx, top - 2.0))
	var domos := int(arte.get_width() / (BOLHA_Q * 2.0))
	if arte.get_height() < BOLHA_Q * 4.0 or domos < 1:
		return
	for j in 3:
		# visivel 12 de cada 18 quadros (como a reserva); a vida do domo (brota, respira,
		# estoura) acompanha essa janela
		var fase := fposmod(t + j * 5.0, 18.0) - 6.0
		if fase < 0.0:
			continue
		var o := Vector2(-9.0 + j * 7.0 - 6.0, top - BOLHA_Q)  # base do domo na linha da agua
		var q := mini(int(fase * 16.0 / 12.0), domos - 1)
		_bolhas.draw_texture_rect_region(arte, Rect2(o, Vector2(BOLHA_Q * 2.0, BOLHA_Q)),
			Rect2(q * BOLHA_Q * 2.0, BOLHA_Q * 3.0, BOLHA_Q * 2.0, BOLHA_Q))
