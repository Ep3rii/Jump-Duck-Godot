extends Node2D
## obj_player do GameMaker. A logica de movimento e colisao foi portada passo a passo
## (60 passos por segundo = _physics_process) para manter exatamente a mesma sensacao:
## gravidade 0.25, pulo duplo, buffer de pulo, dano por queda longa etc. O pulo foi baixado de
## -4 (o pe subia 34 px) para -3,75 (30 px; duplo 60 px) no pedido 2026-11-28d; alcances
## medidos em tools/fases/alcance_pulo.py (porte desta fisica).
##
## Colisao: o GameMaker usa a mascara de colisao do sprite. Aqui a mascara e um Rect2
## equivalente (bbox 9..23 x 8..22 do sprite 32x32 com origem 16,23), espelhada quando
## o jogador olha para a esquerda, e testada contra os solidos (ver solids.gd).

const Solids := preload("res://scripts/nucleo/solids.gd")
const Vento := preload("res://scripts/objetos/vento.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")
const Sprites := preload("res://scripts/nucleo/sprites.gd")

## Animacoes do pato (16x16 por quadro, 16 desenhos distintos cada, paleta Endesga 32,
## contorno #262b44). Desenhadas em tools/arte/revisao_01_pato.py (olhar: tools/arte/pato16.py).
const ART_ANIMS := {
	# fps escolhido para cada ciclo durar o mesmo que antes (correr 0,5 s, cair 0,75 s,
	# parado 2 s); o dano dura o HURT_TIME (0,5 s) e a morte o DEATH_TIME (1 s), sem laco
	"idle": ["res://assets/sprites/arte/pato_parado.png", 16, 8.0],
	"run": ["res://assets/sprites/arte/pato_correndo.png", 16, 32.0],
	"jump": ["res://assets/sprites/arte/pato_pulando.png", 16, 32.0, false],
	"apex": ["res://assets/sprites/arte/pato_apice.png", 16, 48.0, false],
	"fall": ["res://assets/sprites/arte/pato_caindo.png", 16, 21.0],
	"hurt": ["res://assets/sprites/arte/pato_dano.png", 16, 32.0, false],
	"dead": ["res://assets/sprites/arte/pato_morte.png", 16, 16.0, false],
	# olhar para cima / para baixo: vira a cabeca, segura a pose e pisca; para no ultimo quadro
	"look_up": ["res://assets/sprites/arte/pato_olhando_cima.png", 16, 16.0, false],
	"look_down": ["res://assets/sprites/arte/pato_olhando_baixo.png", 16, 16.0, false],
}
## Olhar: quadros segurando CIMA/BAIXO parado no chao antes de a camera deslizar, e quantos px
## ela mostra a mais acima/abaixo (camera.gd soma Game.sala.camera_olhar ao enquadramento).
const OLHAR_ESPERA := 24
const OLHAR_PX := 64.0
## Mergulhado: pato deitado, pes batendo (laco de 1 s). Fica fora de ART_ANIMS porque o menu e a
## cutscene montam o pato com ART_ANIMS e nao precisam dela; so entra se a tira ja foi importada
## (sem ela o pato mergulhado volta a usar a queda).
const DIVE_ANIM := ["res://assets/sprites/arte/pato_mergulhando.png", 16, 16.0]
## Tiras novas (revisao de arte, lote 1). Cada uma so entra se o PNG ja foi importado; sem ela
## o pato usa a animacao reserva de sempre (ver _update_sprite). As de cutscene e tela de
## resultado (scared, offer, pick, give, cheer, dizzy) so ficam registradas aqui: quem as toca
## sao as cenas, montando o pato com PlayerScript.anims().
const EXTRA_ANIMS := {
	"walk": ["res://assets/sprites/arte/pato_andando.png", 16, 12.0],
	"swim": ["res://assets/sprites/arte/pato_nadando.png", 16, 16.0],
	"swim_idle": ["res://assets/sprites/arte/pato_boiando.png", 16, 8.0],
	"climb": ["res://assets/sprites/arte/pato_escalando.png", 16, 12.0],
	"carry_idle": ["res://assets/sprites/arte/pato_carregando_parado.png", 16, 8.0],
	"carry_run": ["res://assets/sprites/arte/pato_carregando_correndo.png", 16, 24.0],
	"push": ["res://assets/sprites/arte/pato_empurrando.png", 16, 10.0],
	"land": ["res://assets/sprites/arte/pato_pousando.png", 16, 48.0, false],
	"double_jump": ["res://assets/sprites/arte/pato_pulo_duplo.png", 16, 32.0, false],
	"scared": ["res://assets/sprites/arte/pato_susto.png", 16, 16.0, false],
	"offer": ["res://assets/sprites/arte/pato_oferece_flor.png", 16, 12.0, false],
	"pick": ["res://assets/sprites/arte/pato_pega_flor.png", 16, 12.0, false],
	"give": ["res://assets/sprites/arte/pato_entrega.png", 16, 12.0, false],
	"cheer": ["res://assets/sprites/arte/pato_comemora.png", 16, 16.0],
	"dizzy": ["res://assets/sprites/arte/pato_tonto.png", 16, 12.0],
}
## Velocidade vertical abaixo da qual, no ar, o pato esta no "apice" (transicao entre subir e cair).
const APEX_SPEED := 0.8
## Ponto do quadro de 16 que fica nos pes: a ultima linha de contorno cai sobre a borda do chao.
const ART_ORIGIN := Vector2(8, 15)

const HURT_TIME := 30  # frames parado no estado "hurt"

## Olhando: -1 cima, 1 baixo, 0 nao; e ha quantos quadros segura a mesma direcao.
var olhar_dir := 0
var olhar_quadros := 0
const DEATH_TIME := 60  # frames da animacao de morte ate a tela de fim de jogo
const INVULN_TIME := 120  # frames de invulnerabilidade depois do dano
const FALL_DAMAGE_HEIGHT := 96.0  # queda (px) que causa dano ao pousar
const HURT_HOP := -2.0  # pulinho ao levar dano
const KNOCKBACK_SPEED := 1.5  # recuo horizontal inicial ao levar dano
const PUSH_SPEED := 1.0  # velocidade andando contra uma caixa
const CLIMB_SPEED := 1.0  # subindo/descendo cipo
const SWIM_SPEED := 1.5  # nadando na superficie
const DIVE_SPEED := 1.2  # nadando debaixo d'agua
const FLOAT_DEPTH := 6.0  # o pe fica 6 px abaixo da linha d'agua (meio pato submerso)
const AIR_MAX := 300  # folego: 5 s debaixo d'agua
const LIFT_MAX := 2.5  # velocidade maxima subindo numa corrente de ar
## Fim da fase (saida.gd, placa com seta): anda sozinho para a frente ate sair da tela e a fase
## termina. Comeco da fase (level.gd): entra andando pela borda da tela ate o ponto inicial.
const SAIDA_VEL := 1.25
const SAIDA_ESPERA := 30  # quadros com o pato ja fora da tela antes da tela de fase concluida
const SAIDA_MAX := 300  # seguranca: conclui de qualquer jeito depois de 5 s andando
const SAIDA_FORA := 12.0  # px alem da borda da tela para contar como "saiu"
const SAIDA_MIN := 120  # a saida dura pelo menos 2 s (placa perto da borda: espera mais)
const DEGRAU_MAX := 4  # escada (blocos diagonais): degraus de ate 4 px sobem andando
## Degrau fino (solids.gd): BAIXO + PULO em cima dele desce atraves, ignorando os finos por
## estes quadros.
const FINO_DESCE := 14
## Pisando num lance da camada "EscadasFrente" (z acima do pato, level.gd) o pato sobe este
## tanto de z para ficar na frente dela; nas outras ele passa atras.
const Z_FRENTE_DA_ESCADA := 25

var spdh := 0.0
var spdv := 0.0
var spd_player := 2.0

var gravidade := 0.25
## Pulo simples: o pe sobe 30 px (3,75 + 3,5 + ... + 0,25), nao sobe 2 blocos; o duplo no apice
## chega a 60 px (sobe 3 blocos, nao 4). Pular da agua e do cipo usam o mesmo valor e o quique
## do pisao e 0,8 dele (19,5 px). tools/fases/alcance_pulo.py tem de acompanhar este numero.
var spd_pulo := -3.75
var max_fall_speed := 6.0
var jump_buffer := 0
var start_x := 0.0
var start_y := 0.0

var pulos := 2
var player_state := "alive"  # alive | hurt | dead | saindo (fim da fase) | auto | chegando
var invulnerability_timer := 0
var state_timer := 0
var fall_start_y := -1.0
var xscale := 1  # image_xscale: 1 = olhando p/ direita, -1 = esquerda
var move := 0
var knockback_dir := 0
var carrying: Node2D = null  # caixa acima da cabeca
var climbing := false
var swim := "none"  # none | surface (boiando) | dive (mergulhado)
var air := AIR_MAX

var _saida_dir := 1  # sentido da seta da placa (saida.gd) no estado "saindo"
var _saida_fora := 0  # quadros desde que o pato saiu da tela (estado "saindo")
## X que a camera usa no lugar do pato (camera.gd): na entrada andando ela ja fica no
## enquadramento do ponto inicial e o pato entra pela borda. NAN = segue o pato.
var camera_x_fixa := NAN
var _anim := "idle"
var _pousando := false  # acabou de pousar de uma queda: toca "land" uma vez (no lugar do squash)
var _pulo_duplo := false  # subindo do segundo pulo: "double_jump" no lugar de "jump"
var _empurrando := false  # andando contra uma caixa neste quadro: "push"
var _run_dust := 0
var _solids: Array = []
## Degraus finos (mao unica, solids.gd): quadros que ainda ignora os finos (desceu com BAIXO +
## PULO) e a camada (EscadasFrente/EscadasFundo) do lance em que esta pisando: andando num
## lance so gruda nos degraus da mesma camada (os lances podem se cruzar). null = qualquer uma.
var _fino_ignora := 0
var _fino_camada: TileMapLayer = null
var _na_frente := false  # z_index somado de Z_FRENTE_DA_ESCADA (pisando na EscadasFrente)

var _art: AnimatedSprite2D  # sprite do pato (arte nova, assets/sprites/arte/pato_*.png)


func _ready() -> void:
	add_to_group("player")
	add_to_group("weight")  # pressiona placas
	add_to_group("sombra")  # sombras.gd
	add_to_group("luz")  # luz.gd: o pato nunca some no escuro
	start_x = position.x
	start_y = position.y
	invulnerability_timer = Game.partida.invulnerability_remaining
	var lista := anims()
	if ResourceLoader.exists(DIVE_ANIM[0]):
		lista["dive"] = DIVE_ANIM
	_art = Sprites.make_art_sprite(Sprites.art_frames(lista), ART_ORIGIN)
	_art.name = "Arte"
	add_child(_art)
	_art.play(_anim)


## ART_ANIMS mais as tiras novas que ja existem (o menu e as cenas montam o pato com isto para
## ter "walk" e as poses de cutscene; sem os PNGs fica igual a ART_ANIMS).
static func anims() -> Dictionary:
	var d := ART_ANIMS.duplicate()
	for k: String in EXTRA_ANIMS:
		if ResourceLoader.exists(EXTRA_ANIMS[k][0]):
			d[k] = EXTRA_ANIMS[k]
	return d


## Sombra no chao (some quando o pato esta dentro d'agua).
func sombra_largura() -> float:
	return 0.0 if swim != "none" else 13.0


## Um clarao suave em volta do pato nas fases escuras (luz.gd).
func luzes() -> Array:
	return [[global_position + Vector2(0, -8), 28.0, Color(1.0, 1.0, 1.0), 0.85]]


# ------------------------------------------------------------------ colisao
## Mascara de colisao em (px, py). O GameMaker arredonda a posicao para pixels inteiros.
func _mask(px: float, py: float) -> Rect2:
	var rx := roundf(px)
	var ry := roundf(py)
	if xscale >= 0:
		return Rect2(rx - 7.0, ry - 15.0, 15.0, 15.0)
	return Rect2(rx - 8.0, ry - 15.0, 15.0, 15.0)


## Mascara na posicao atual (placas, plataformas, caixas e inimigos usam).
func get_mask() -> Rect2:
	return _mask(position.x, position.y)


func _place_meeting(px: float, py: float) -> bool:
	var r := _mask(px, py)
	if Solids.hits(_solids, r):
		return true
	return _fino_conta() and not Solids.fino_em(_solids, r, roundf(position.y), _fino_camada).is_empty()


## Os degraus finos so seguram quem esta caindo ou parado (subindo no pulo, atravessa) e nao
## enquanto desce atraves deles (BAIXO + PULO).
func _fino_conta() -> bool:
	return spdv >= 0.0 and _fino_ignora <= 0


## Em pe so sobre degrau fino (nenhum solido embaixo)? Devolve o degrau ({} se nao).
func _fino_sob_os_pes() -> Dictionary:
	if not _fino_conta():
		return {}
	var r := _mask(position.x, position.y + 1.0)
	if Solids.hits(_solids, r):
		return {}
	return Solids.fino_em(_solids, r, roundf(position.y), _fino_camada)


## Lembra a camada do lance em que pisa; no ar, num patamar ou no chao normal volta a aceitar
## qualquer camada.
func _atualiza_camada_fino() -> void:
	var f := _fino_sob_os_pes()
	if not f.is_empty() and int(f["rampa"]) != 0:
		_fino_camada = f["camada"]
	else:
		_fino_camada = null
	# no ar continua como estava (pulando no lance da frente ele nao "pisca" para tras dele)
	if not f.is_empty() or _place_meeting(position.x, position.y + 1.0):
		_poe_na_frente(_fino_camada != null and _fino_camada.name == &"EscadasFrente")


func _poe_na_frente(v: bool) -> void:
	if v != _na_frente:
		_na_frente = v
		z_index += Z_FRENTE_DA_ESCADA if v else -Z_FRENTE_DA_ESCADA


## Vira o pato para d (1/-1). A mascara nao e simetrica (1 px a mais de um lado): virando
## encostado numa parede ela entraria 1 px nela, entao o pato se afasta esse pixel.
func _virar(d: int) -> void:
	if d == 0 or d == xscale:
		return
	var ja_sobrepunha := _place_meeting(position.x, position.y)
	xscale = d
	if not ja_sobrepunha and _place_meeting(position.x, position.y):
		position.x -= d


## Levado por uma plataforma movel (plataforma.gd chama depois de se mover).
func carry_by(d: Vector2, platform: Node) -> void:
	var snap := Solids.snapshot(get_tree())
	if d.x != 0.0 and not Solids.hits(snap, _mask(position.x + d.x, position.y), [platform]):
		position.x += d.x
	position.y += d.y


## Move spdh pixels; encostando numa parede, chega pixel a pixel e zera spdh.
func _move_x() -> void:
	var no_chao := spdh != 0.0 and _place_meeting(position.x, position.y + 1.0)
	if spdh != 0.0 and _place_meeting(position.x + spdh, position.y) and _sobe_degrau():
		return
	if spdh != 0.0 and _place_meeting(position.x + spdh, position.y):
		var guard := 0
		while not _place_meeting(position.x + signf(spdh), position.y) and guard < 256:
			position.x += signf(spdh)
			guard += 1
		spdh = 0.0
	var sentido := int(signf(spdh))
	position.x += spdh
	if no_chao:
		_sobe_fino(sentido)


## Degrau fino: ele nao bloqueia de lado, entao andando o pe "entra" no degrau seguinte do
## lance (ate 4 px acima); o pato sobe para o topo dele, como no _sobe_degrau. So os lances que
## sobem no sentido em que ele anda: passando pelo pe de um lance que sobe para tras (embaixo do
## X, ou no patamar onde o lance de cima comeca) ele nao "escala" os degraus de tras da mascara.
func _sobe_fino(sentido: int) -> void:
	if not _fino_conta() or sentido == 0:
		return
	var pe := roundf(position.y)
	for h in range(DEGRAU_MAX, 0, -1):
		var y := pe - h
		if Solids.fino_em(_solids, _mask(position.x, y + 1.0), y, _fino_camada, sentido).is_empty():
			continue
		if Solids.hits(_solids, _mask(position.x, y)):
			return  # teto ou parede: fica onde esta
		position.y = y
		return


## Escada (blocos diagonais): no chao, um degrau de ate 4 px na frente e subido andando.
func _sobe_degrau() -> bool:
	if spdv < 0.0 or not _place_meeting(position.x, position.y + 1.0):
		return false
	if not Solids.escada_perto(_solids, position + Vector2(signf(spdh) * 8.0, -2.0)):
		return false
	for h in range(1, DEGRAU_MAX + 1):
		if not _place_meeting(position.x + spdh, position.y - h):
			position.y -= h
			position.x += spdh
			return true
	return false


## Descendo a escada: quem estava no chao "gruda" no degrau de baixo em vez de cair 4 px.
func _desce_degrau(estava_no_chao: bool) -> void:
	if not estava_no_chao or spdv < 0.0 or _place_meeting(position.x, position.y + 1.0):
		return
	if not Solids.escada_perto(_solids, position):
		return
	for h in range(1, DEGRAU_MAX + 2):
		if _place_meeting(position.x, position.y + h + 1.0):
			position.y = roundf(position.y) + h
			return


func _move_y() -> void:
	if _place_meeting(position.x, position.y + spdv):
		# Encosta no pixel inteiro (sem isso o pato podia parar 0.3 px dentro do chao).
		position.y = roundf(position.y)
		var guard := 0
		while not _place_meeting(position.x, position.y + signf(spdv)) and guard < 256:
			position.y += signf(spdv)
			guard += 1
		spdv = 0.0
	position.y += spdv


# --------------------------------------------------------------------- dano
## source_x: posicao x de quem causou o dano (para o recuo). NAN = sem recuo (queda etc.).
func take_damage(source_x: float = NAN) -> void:
	if Game.estado.game_state != "playing" or player_state != "alive" or invulnerability_timer > 0:
		return
	if Game.partida.debug_invincible:
		return

	Game.partida.player_lives = maxi(0, Game.partida.player_lives - 1)
	state_timer = 0
	player_state = "dead" if Game.partida.player_lives == 0 else "hurt"
	knockback_dir = 0
	if not is_nan(source_x):
		knockback_dir = 1 if position.x >= source_x else -1
	spdv = HURT_HOP
	jump_buffer = 0
	fall_start_y = -1.0
	climbing = false
	_drop_carried()
	_art.visible = true
	if player_state == "hurt":
		invulnerability_timer = INVULN_TIME
		Game.partida.invulnerability_remaining = INVULN_TIME
		Game.audio.play_sfx("hurt")
	else:
		Game.audio.play_sfx("death")
	_set_anim("dead" if player_state == "dead" else "hurt")
	_art.play(_anim)  # dano e morte nao tem laco: recomeca mesmo se ja tinha parado
	_art.frame = 0  # image_index = 0


func _set_anim(anim_name: String) -> void:
	if anim_name != _anim:
		_anim = anim_name
		_art.play(anim_name)


# --------------------------------------------------------------------- Step
func _physics_process(_delta: float) -> void:
	if Game.estado.game_state != "playing":
		return

	_solids = Solids.snapshot(get_tree())

	if invulnerability_timer > 0:
		invulnerability_timer -= 1
		Game.partida.invulnerability_remaining = invulnerability_timer
	if _fino_ignora > 0:
		_fino_ignora -= 1

	if player_state != "chegando" and not is_nan(camera_x_fixa):
		# saiu da entrada andando por fora (testes reposicionam o pato): solta camera e relogio
		camera_x_fixa = NAN
		if player_state != "saindo":
			Game.partida.saindo = false
	if player_state == "saindo":
		_step_saindo()
		return
	if player_state == "auto":
		_step_auto()
		_collisions()
		return
	if player_state == "chegando":
		_step_chegando()
		return
	if player_state == "alive":
		_step_alive()
	else:
		_step_hurt_or_dead()
	if is_queued_for_deletion():
		return

	if swim != "dive":
		air = mini(AIR_MAX, air + 4)  # respira na superficie / fora d'agua
	Game.partida.air_ratio = float(air) / AIR_MAX
	Game.partida.show_air = swim == "dive" or air < AIR_MAX

	_check_out_of_bounds()
	_collisions()
	_update_sprite()


func _step_alive() -> void:
	move = int(Input.is_action_pressed("right")) - int(Input.is_action_pressed("left"))
	var water := _water_here()
	if water != null:
		_step_swim(water)
		return
	swim = "none"
	_empurrando = false
	var wind := Vento.total(get_tree(), get_mask())
	spdh = move * spd_player + wind.x
	if carrying == null and move != 0 and spdh != 0.0:
		_push_boxes()
	var no_chao := _place_meeting(position.x, position.y + 1.0)
	_move_x()
	_desce_degrau(no_chao)

	if _step_climb():
		return

	if _place_meeting(position.x, position.y + 1.0):
		if fall_start_y >= 0.0:
			var fell := position.y - fall_start_y
			if fell >= FALL_DAMAGE_HEIGHT:
				take_damage()
			if fell > 10.0:
				Particulas.emit(get_tree(), "pouso", position, 4 if fell < 40.0 else 8)
				_comeca_pouso()
			fall_start_y = -1.0
		pulos = 2
		if move != 0:
			_run_dust -= 1
			if _run_dust <= 0:
				_run_dust = 12
				Particulas.emit(get_tree(), "poeira", position + Vector2(-move * 5.0, 0), 1)
	else:
		if spdv >= 0.0 and fall_start_y < 0.0:
			fall_start_y = position.y
		spdv = minf(spdv + gravidade, max_fall_speed)
	if wind.y < 0.0:
		# corrente de ar para cima: levanta e amortece a queda
		spdv = maxf(spdv + wind.y, -LIFT_MAX)
		fall_start_y = -1.0

	if player_state != "alive":  # a queda acabou de machucar
		_move_y()
		return

	# Buffer de pulo: aperta um pouco antes de pousar e o pulo sai ao tocar o chao.
	# O aperto que despausou/confirmou o menu nesse mesmo frame nao conta (B1).
	var jump_pressed := Input.is_action_just_pressed("jump") \
		and Engine.get_physics_frames() != Game.estado.resume_frame
	# BAIXO + PULO em cima de um degrau fino: desce atraves dele em vez de pular
	if jump_pressed and Input.is_action_pressed("down") and not _fino_sob_os_pes().is_empty():
		_fino_ignora = FINO_DESCE
		_fino_camada = null
		jump_pressed = false
		jump_buffer = 0
	jump_buffer = 6 if jump_pressed else maxi(0, jump_buffer - 1)
	if jump_buffer > 0 and pulos > 0:
		spdv = spd_pulo
		pulos -= 1
		jump_buffer = 0
		Game.audio.play_sfx("jump")
		_pousando = false
		if pulos == 1:
			Particulas.emit(get_tree(), "poeira", position, 3)
			_pulo_duplo = false
		else:  # pulo duplo: anelzinho de ar embaixo do pato e a batida forte de asas
			Particulas.emit(get_tree(), "anel", position + Vector2(0, -2), 8)
			_pulo_duplo = true
			if _anim == "double_jump":
				_art.play("double_jump")
				_art.frame = 0
		fall_start_y = -1.0  # o pulo duplo "amortece" a queda (B4)

	_move_y()
	_atualiza_camada_fino()

	if move != 0:
		_virar(move)
	_handle_grab()


func _jump_pressed() -> bool:
	return Input.is_action_just_pressed("jump") and Engine.get_physics_frames() != Game.estado.resume_frame


# ------------------------------------------------------------ caixas (D1/D2)
## Andando contra uma caixa parada: anda mais devagar e a empurra.
func _push_boxes() -> void:
	var probe := _mask(position.x + spdh, position.y)
	for box in get_tree().get_nodes_in_group("caixa"):
		if box.state == "idle" and probe.intersects(box.get_rect()):
			spdh = signf(spdh) * PUSH_SPEED
			box.push(spdh)
			_empurrando = true


## Pousou de uma queda (mais de 10 px): o impacto pintado em pixels ("land") toca uma vez.
func _comeca_pouso() -> void:
	_pousando = true
	_pulo_duplo = false
	if _anim == "land":
		_art.play("land")
		_art.frame = 0


## Caixa encostada na frente do pato (faixa de 4 px depois da mascara).
func _box_in_reach() -> Node2D:
	var m := get_mask()
	var zone := Rect2(m.end.x, m.position.y, 4.0, m.size.y) if xscale >= 0 \
		else Rect2(m.position.x - 4.0, m.position.y, 4.0, m.size.y)
	for box in get_tree().get_nodes_in_group("caixa"):
		if box.state == "idle" and zone.intersects(box.get_rect()):
			return box
	return null


## X/J: pega a caixa da frente; carregando, arremessa (com BAIXO, pousa na frente).
func _handle_grab() -> void:
	if not Input.is_action_just_pressed("grab"):
		return
	if carrying != null:
		if carrying.release(xscale, Input.is_action_pressed("down")):
			carrying = null
		else:
			Game.audio.play_sfx("denied")
		return
	var box := _box_in_reach()
	if box == null:
		return
	if not box.is_free_at(position + box.CARRY_OFFSET):
		Game.audio.play_sfx("denied")  # sem espaco acima da cabeca
		return
	box.pick_up(self)
	carrying = box
	Game.audio.play_sfx("pickup")


func _drop_carried() -> void:
	if carrying != null and is_instance_valid(carrying):
		carrying.drop()
	carrying = null


# -------------------------------------------------------------------- agua
## Agua em que o pe do pato esta (3 px abaixo da linha d'agua ja conta).
func _water_here() -> Node2D:
	var feet := Vector2(position.x, position.y - 3.0)
	for w in get_tree().get_nodes_in_group("agua"):
		if w.get_rect().has_point(feet):
			return w
	return null


## Nado: boia na superficie (ESPACO sai, BAIXO mergulha); mergulhado nada nas 4 direcoes e,
## sem apertar nada, sobe devagar. O folego so gasta mergulhado; acabou, perde 1 coracao.
func _step_swim(water: Node2D) -> void:
	_drop_carried()
	climbing = false
	fall_start_y = -1.0  # cair na agua nao machuca
	pulos = 2
	var surf: float = water.surface_y() + FLOAT_DEPTH
	var down := Input.is_action_pressed("down")
	var up := Input.is_action_pressed("up")
	if swim == "none":  # acabou de cair na agua
		swim = "dive" if down else "surface"
		spdv = minf(spdv, 1.5)
		Game.audio.play_sfx("splash")
		Particulas.emit(get_tree(), "respingo", Vector2(position.x, water.surface_y()), 10)

	if swim == "surface":
		spdh = move * SWIM_SPEED
		if spdh != 0.0:
			_push_boxes()
		_move_x()
		if _jump_pressed():
			swim = "none"
			spdv = spd_pulo
			pulos = 1
			Game.audio.play_sfx("jump")
			_move_y()
			if move != 0:
				_virar(move)
			return
		if down:
			swim = "dive"
			Game.audio.play_sfx("dive")
		else:
			spdv = clampf(surf - position.y, -1.5, 1.5)
			_move_y()
	if swim == "dive":
		spdh = move * DIVE_SPEED
		_move_x()
		spdv = (int(down) - int(up)) * DIVE_SPEED
		if not down and not up:
			spdv = -0.6
		_move_y()
		if position.y <= surf:
			position.y = surf
			swim = "surface"
		air -= 1
		if air % 30 == 0:
			Particulas.emit(get_tree(), "bolha", position + Vector2(xscale * 6.0, -8), 1)  # no bico do pato deitado
		if air <= 0:
			_drown(surf)
	if move != 0:
		_virar(move)


## Sem folego: perde 1 coracao e volta a superficie (ou ao checkpoint, se em cima for parede).
func _drown(surf: float) -> void:
	air = AIR_MAX
	if _place_meeting(position.x, surf):
		respawn(true)
		return
	position.y = surf
	swim = "surface"
	spdv = 0.0
	take_damage()


# -------------------------------------------------------------------- cipo
## grow: conta tambem o cipo logo abaixo do pe (no topo o pe so encosta na ponta do cipo).
func _vine_here(grow: bool) -> Node2D:
	var m := get_mask()
	if grow:
		m = m.grow_side(SIDE_BOTTOM, 1.0)
	for v in get_tree().get_nodes_in_group("escalavel"):
		if m.intersects(v.get_rect()):
			return v
	return null


## Escalando (ou comecando a escalar): CIMA/BAIXO movem, PULO solta. Devolve true se tratou.
func _step_climb() -> bool:
	var up := Input.is_action_pressed("up")
	var down := Input.is_action_pressed("down")
	var vine: Node2D = _vine_here(climbing or down) if carrying == null else null
	if vine == null:
		climbing = false
		return false
	if not climbing:
		var grounded := _place_meeting(position.x, position.y + 1.0)
		var at_top: bool = position.y <= vine.top_y()
		# CIMA agarra; BAIXO agarra no ar ou em pe no topo (para descer).
		if not (up or (down and (not grounded or at_top))):
			return false
		climbing = true
	pulos = 2
	fall_start_y = -1.0
	# Sem andar para os lados, o pato vai para o meio do cipo (na beira do penhasco ele
	# agarra ainda meio em cima do chao, que impediria a descida).
	var center: float = vine.get_rect().get_center().x
	if move == 0 and absf(position.x - center) > 0.5:
		var step := signf(center - position.x) * minf(1.0, absf(center - position.x))
		if not _place_meeting(position.x + step, position.y):
			position.x += step
	if _jump_pressed():
		climbing = false
		spdv = spd_pulo
		pulos = 1
		Game.audio.play_sfx("jump")
		_move_y()
		return true
	spdv = (int(down) - int(up)) * CLIMB_SPEED
	# No topo o pe para na altura do topo do cipo.
	if position.y + spdv < vine.top_y():
		spdv = vine.top_y() - position.y
	_move_y()
	if move != 0:
		_virar(move)
	return true


## Machucado ou morrendo: sem controle, mas com gravidade e recuo (antes congelava no ar, B2).
func _step_hurt_or_dead() -> void:
	state_timer += 1
	move = 0
	if player_state == "hurt":
		spdh = knockback_dir * KNOCKBACK_SPEED * maxf(0.0, 1.0 - float(state_timer) / HURT_TIME)
	else:
		spdh = 0.0
	_move_x()
	var water := _water_here()
	if water != null:  # machucado na agua: boia ate a superficie
		spdv = clampf(water.surface_y() + FLOAT_DEPTH - position.y, -1.0, 1.0)
	elif not _place_meeting(position.x, position.y + 1.0):
		spdv = minf(spdv + gravidade, max_fall_speed)
	fall_start_y = -1.0
	_move_y()

	if player_state == "hurt" and state_timer >= HURT_TIME:
		player_state = "alive"
		state_timer = 0
		_set_anim("idle")
		_art.frame = 0
	elif player_state == "dead" and state_timer >= DEATH_TIME:
		Game.estado.game_state = "gameover"
		Game.estado.ui_selection = 0
		queue_free()


func _perto_de_falante() -> bool:
	for n in get_tree().get_nodes_in_group("falante"):
		if n.perto:
			return true
	for n in get_tree().get_nodes_in_group("placa_leitura"):
		if n.perto:
			return true  # perto de uma placa, CIMA abre/fecha o texto (dica.gd) em vez de olhar
	return false


## Rede de seguranca caso o jogador saia do mapa (buraco sem fundo): volta ao checkpoint.
func _check_out_of_bounds() -> void:
	if player_state == "dead":
		return  # a animacao de morte pode terminar fora da tela; o gameover vem pelo state_timer
	if position.y > Game.sala.room_height + 96 or position.x < -64 or position.x > Game.sala.room_width + 64:
		respawn(true)


func _update_sprite() -> void:
	_art.flip_h = xscale < 0
	if player_state != "alive":
		olhar_dir = 0
		olhar_quadros = 0
		Game.sala.camera_olhar = 0.0
		_art.scale = Vector2.ONE * Sprites.ART_SCALE
		_art.visible = true
		_art.speed_scale = 1.0
		_art.position.x = 0.0  # o recuo e o encolher ja estao pintados no pato_dano.png
		_pousando = false
		_pulo_duplo = false
		_set_anim("dead" if player_state == "dead" else "hurt")
		return
	_art.position.x = 0.0
	if _art.material != null:  # material de efeito que tenha sobrado: o pato volta ao normal
		_art.material = null
		_art.modulate.a = 1.0

	var tem := _art.sprite_frames
	var next_anim := "idle"
	if move != 0:
		next_anim = "run"
	if swim != "none" or climbing or spdv >= -APEX_SPEED:
		_pulo_duplo = false  # a batida do pulo duplo so vale enquanto sobe
	if swim != "none" or climbing or spdv != 0.0 or move != 0:
		_pousando = false
	if swim == "surface":
		# boiando: remando ou parado (sem as tiras, o pato em pe de sempre)
		var nado := "swim" if move != 0 else "swim_idle"
		if tem.has_animation(nado):
			next_anim = nado
	elif swim == "dive":
		next_anim = "dive" if tem.has_animation("dive") else "fall"
	elif climbing:
		next_anim = "climb" if tem.has_animation("climb") else "jump"
	elif spdv < -APEX_SPEED:
		next_anim = "double_jump" if _pulo_duplo and tem.has_animation("double_jump") else "jump"
	elif spdv > APEX_SPEED:
		next_anim = "fall"
	elif spdv != 0.0 and not _place_meeting(position.x, position.y + 1.0):
		next_anim = "apex"  # no alto do pulo: a asa bate e os pes comecam a descer
	elif carrying != null:
		# no chao com a caixa acima da cabeca (pulo e queda continuam iguais)
		var carga := "carry_run" if next_anim == "run" else "carry_idle"
		if tem.has_animation(carga):
			next_anim = carga
	elif next_anim == "run" and _empurrando and tem.has_animation("push"):
		next_anim = "push"

	# parado no chao segurando CIMA ou BAIXO: olha (e, segurando um pouco, a camera vai junto)
	var olhar := 0
	if next_anim == "idle" and swim == "none" and not climbing and spdv == 0.0 			and _place_meeting(position.x, position.y + 1.0):
		var up := Input.is_action_pressed("up")
		var down := Input.is_action_pressed("down")
		if up and _perto_de_falante():
			up = false  # perto de um animal, CIMA conversa (animal.gd) em vez de olhar
		if up != down:
			olhar = -1 if up else 1
	if olhar != 0:
		next_anim = "look_up" if olhar < 0 else "look_down"
		_pousando = false
	elif next_anim == "idle" and _pousando and tem.has_animation("land"):
		if _anim == "land" and not _art.is_playing():
			_pousando = false  # o impacto acabou: volta ao parado
		else:
			next_anim = "land"
	olhar_quadros = olhar_quadros + 1 if olhar != 0 and olhar == olhar_dir else (1 if olhar != 0 else 0)
	olhar_dir = olhar
	Game.sala.camera_olhar = OLHAR_PX * olhar if olhar_quadros >= OLHAR_ESPERA else 0.0

	_set_anim(next_anim)
	if climbing and spdv == 0.0:
		_art.speed_scale = 0.0
	elif next_anim == "dive" and move == 0 and absf(spdv) < DIVE_SPEED:
		_art.speed_scale = 0.5  # parado debaixo d'agua (so subindo devagar): pernada mais lenta
	else:
		_art.speed_scale = 1.0
	# sem escala fracionaria: o esticar/achatar agora e quadro pintado (double_jump, land)
	_art.scale = Vector2.ONE * Sprites.ART_SCALE
	var blink := invulnerability_timer > 0 and invulnerability_timer % 12 < 6
	# pisca liga/desliga (sem alfa parcial: nada de cor fora da paleta nem contorno sumindo)
	_art.visible = not blink


# ---------------------------------------------------------- eventos de colisao
func _collisions() -> void:
	var m := _mask(position.x, position.y)
	var tree := get_tree()

	for item in tree.get_nodes_in_group("item"):
		if Game.estado.game_state != "playing":
			return
		if not item.is_queued_for_deletion() and m.intersects(item.get_mask()):
			item.collect(self)

	# checkpoints invisiveis: pegar nao toca som nem mostra nada (checkpoint.gd)
	for cp in tree.get_nodes_in_group("checkpoint"):
		if m.intersects(cp.get_mask()):
			cp.activate()

	for enemy in tree.get_nodes_in_group("enemy"):
		if Game.estado.game_state != "playing" or player_state == "dead":
			return
		if not enemy.is_queued_for_deletion() and m.intersects(enemy.get_mask()):
			_on_enemy(enemy)

	if player_state == "alive":
		for hz in tree.get_nodes_in_group("hazard"):
			if m.intersects(hz.get_rect()):
				respawn(true)
				return

	for ex in tree.get_nodes_in_group("exit"):
		if Game.estado.game_state == "playing" and m.intersects(ex.get_mask()):
			if ex.has_method("liberada") and not ex.liberada():
				continue
			# Machucado, morrendo ou andando sozinho (entrada da fase, porta grande) nao
			# conclui a fase: ao voltar a "alive" ainda alem da placa, o pato a retoma.
			# Nenhuma cena leva o pato em "auto" ate uma saida (conferido em porta_trono.gd),
			# entao "auto" tambem espera.
			if player_state == "hurt" or player_state == "dead" or player_state == "auto":
				continue
			if player_state == "alive":
				if ex.has_method("sentido"):
					_comeca_saida(ex)
				else:
					Game.finish_level()
			return


# ------------------------------------------------- entrando andando (level.gd)
var _chegada_x := 0.0


## Animacao de andar sozinho (entrada e saida da fase): "walk" se a tira existe, senao "run".
func _anim_andando() -> String:
	return "walk" if _art.sprite_frames.has_animation("walk") else "run"


## Comeco da fase: a camera ja fica no enquadramento do ponto inicial e o pato entra andando
## pela borda da tela (lado -1 = esquerda, 1 = direita) ate ele, sem colisao e na altura do
## ponto inicial (o trecho da borda ate ali deve ser chao plano). O relogio so comeca quando
## ele chega; ai volta a obedecer.
func entrar_andando(lado: int) -> void:
	_chegada_x = position.x
	camera_x_fixa = position.x
	var vw: float = preload("res://scripts/nucleo/camera.gd").view_size().x
	var cam := clampf(position.x + 2.0 - vw * 0.5, 0.0, maxf(0.0, float(Game.sala.room_width) - vw))
	var x0 := cam - SAIDA_FORA if lado < 0 else cam + vw + SAIDA_FORA
	if (lado < 0 and x0 >= position.x) or (lado > 0 and x0 <= position.x):
		camera_x_fixa = NAN
		return
	position.x = x0
	xscale = -lado  # (fora da sala, sem parede para afastar: nada de _virar)
	player_state = "chegando"
	state_timer = 0
	spdh = 0.0
	spdv = 0.0


## Onde o pato fica parado no comeco da fase (durante a entrada andando, o ponto inicial para
## onde ele vai; parallax.gd mede dali o comeco da paisagem que muda).
func ponto_inicial() -> Vector2:
	if player_state == "chegando":
		return Vector2(_chegada_x, position.y)
	return position


func _step_chegando() -> void:
	Game.partida.saindo = true  # relogio parado (Game.begin_level zera a flag depois do _ready da fase)
	_art.material = null
	_art.modulate.a = 1.0
	_art.visible = true
	_art.position.x = 0.0
	_art.speed_scale = 1.0
	_art.scale = Vector2.ONE * Sprites.ART_SCALE
	_art.flip_h = xscale < 0
	var dx := _chegada_x - position.x
	if absf(dx) <= SAIDA_VEL:
		position.x = _chegada_x
		player_state = "alive"
		camera_x_fixa = NAN
		Game.partida.saindo = false
		_set_anim("idle")
		return
	position.x += signf(dx) * SAIDA_VEL
	_set_anim(_anim_andando())


# ------------------------------------------------- andando sozinho (cenas)
var _auto_x := 0.0
var _auto_espera := 0


## Tira o controle e leva o pato a pe ate x (a porta grande do topo, a entrada da fase).
## Chegando, volta a obedecer. Chamar de novo troca o destino.
func conduzir(x: float, espera := 0) -> void:
	if player_state != "alive" and player_state != "auto":
		return
	player_state = "auto"
	_auto_x = x
	_auto_espera = espera
	spdh = 0.0
	climbing = false
	Game.sala.camera_olhar = 0.0
	if carrying != null:
		_drop_carried()


func _step_auto() -> void:
	_solids = Solids.snapshot(get_tree())
	_art.position.x = 0.0
	_art.scale = Vector2.ONE * Sprites.ART_SCALE
	_art.visible = true
	if not _place_meeting(position.x, position.y + 1.0):
		spdv = minf(spdv + gravidade, max_fall_speed)
	elif spdv > 0.0:
		spdv = 0.0
	_move_y()
	if _auto_espera > 0:
		_auto_espera -= 1
		_set_anim("idle")
		return
	var dx: float = _auto_x - position.x
	if absf(dx) <= 0.5:
		_set_anim("idle")
		player_state = "alive"
		return
	spdh = signf(dx) * minf(SAIDA_VEL, absf(dx))
	_virar(int(signf(dx)))
	_art.flip_h = xscale < 0
	_move_x()
	_desce_degrau(true)
	_atualiza_camada_fino()
	if spdh == 0.0:
		_auto_x = position.x  # bateu em algo: para ali
	_set_anim("run" if spdv == 0.0 else "fall")


# ------------------------------------------------------- fim da fase (placa)
func _comeca_saida(placa: Node2D) -> void:
	_saida_dir = placa.sentido()
	_saida_fora = 0
	player_state = "saindo"
	state_timer = 0
	Game.partida.saindo = true
	Game.sala.camera_olhar = 0.0
	climbing = false
	spdh = 0.0
	if carrying != null:
		_drop_carried()


## Anda sozinho no sentido da seta ate sair da tela (a camera fica no limite da sala) e
## conclui a fase. Degrau pequeno sobe andando; parede (a borda da sala) ele atravessa; fora
## da sala nao cai mais.
func _step_saindo() -> void:
	_solids = Solids.snapshot(get_tree())
	_art.material = null
	_art.modulate.a = 1.0
	_art.position.x = 0.0
	_art.speed_scale = 1.0
	_art.scale = Vector2.ONE * Sprites.ART_SCALE
	_art.visible = true
	state_timer += 1
	var dentro := position.x > 0.0 and position.x < float(Game.sala.room_width)
	if dentro:
		if not _place_meeting(position.x, position.y + 1.0):
			spdv = minf(spdv + gravidade, max_fall_speed)
		elif spdv > 0.0:
			spdv = 0.0
		_move_y()
	else:
		spdv = 0.0
	_virar(_saida_dir)
	_art.flip_h = xscale < 0
	spdh = _saida_dir * SAIDA_VEL
	if dentro:
		var x0 := position.x
		_move_x()
		_desce_degrau(true)
		_atualiza_camada_fino()
		if position.x == x0:
			position.x += _saida_dir * SAIDA_VEL  # bateu (parede da borda): atravessa
	else:
		position.x += _saida_dir * SAIDA_VEL
	_set_anim(_anim_andando() if spdv == 0.0 else "fall")
	var cam: Vector2 = Game.sala.cam_pos
	var vw: float = Game.sala.view_size.x
	var fora := position.x > cam.x + vw + SAIDA_FORA if _saida_dir > 0 else position.x < cam.x - SAIDA_FORA
	if fora:
		_saida_fora += 1
	if (_saida_fora >= SAIDA_ESPERA and state_timer >= SAIDA_MIN) or state_timer >= SAIDA_MAX:
		Game.finish_level()


## Pisar (caindo, com o pe acima da linha de pisao) atinge o inimigo; encostar de outro jeito machuca.
func _on_enemy(enemy) -> void:
	var bbox_bottom := roundf(position.y) - 1.0
	if enemy.stompable and spdv > 0.0 and (bbox_bottom - spdv) < enemy.stomp_line_y():
		enemy.hit(1)
		spdv = spd_pulo * 0.8
		pulos = 1
		fall_start_y = -1.0
	elif enemy.harmful():
		take_damage(enemy.position.x)


## Volta ao ultimo checkpoint (ou ao inicio). Com lose_life, custa 1 vida (perigos, sair do mapa).
func respawn(lose_life: bool) -> void:
	var at: Vector2 = Game.partida.checkpoint_pos if Game.partida.has_checkpoint else Vector2(start_x, start_y)
	if carrying != null and is_instance_valid(carrying):
		carrying.reset_to_start()
	carrying = null
	climbing = false
	swim = "none"
	air = AIR_MAX
	position = at
	spdh = 0.0
	spdv = 0.0
	fall_start_y = -1.0
	jump_buffer = 0
	_fino_ignora = 0
	_fino_camada = null
	_poe_na_frente(false)
	if lose_life:
		take_damage()
	if player_state == "hurt":
		spdv = 0.0  # reaparece parado, sem o pulinho do dano
		knockback_dir = 0
