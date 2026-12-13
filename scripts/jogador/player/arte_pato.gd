class_name ArtePato
extends RefCounted
## Sprite do pato (arte nova, assets/sprites/arte/pato_*.png): monta as tiras, escolhe a
## animacao pelo estado do corpo e cuida do pisca-pisca da invulnerabilidade.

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
## Mergulhado: pato deitado, pes batendo (laco de 1 s). Fica fora de ART_ANIMS porque o menu e a
## cutscene montam o pato com ART_ANIMS e nao precisam dela; so entra se a tira ja foi importada
## (sem ela o pato mergulhado volta a usar a queda).
const DIVE_ANIM := ["res://assets/sprites/arte/pato_mergulhando.png", 16, 16.0]
## Tiras novas (revisao de arte, lote 1). Cada uma so entra se o PNG ja foi importado; sem ela
## o pato usa a animacao reserva de sempre (ver escolher_animacao). As de cutscene e tela de
## resultado (scared, offer, pick, give, cheer, dizzy) so ficam registradas aqui: quem as toca
## sao as cenas, montando o pato com ArtePato.anims().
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
## Chapeu do premio das penas douradas (chapeu_pato.png 10x6, revisao_40_ideias.py): canto de
## cima a esquerda em relacao aos pes, olhando para a direita (espelha com o pato).
const CHAPEU_ARTE := "res://assets/sprites/arte/chapeu_pato.png"
const CHAPEU_POS := Vector2(-3, -19)

var sprite: AnimatedSprite2D
var anim: String = "idle"
var pousando: bool = false  # acabou de pousar de uma queda: toca "land" uma vez (no lugar do squash)
var pulo_duplo: bool = false  # subindo do segundo pulo: "double_jump" no lugar de "jump"
var empurrando: bool = false  # andando contra uma caixa neste quadro: "push"

var _corpo: CorpoPato
var _chapeu: Sprite2D = null


## ART_ANIMS mais as tiras novas que ja existem (o menu e as cenas montam o pato com isto para
## ter "walk" e as poses de cutscene; sem os PNGs fica igual a ART_ANIMS).
static func anims() -> Dictionary:
	var lista := ART_ANIMS.duplicate()
	for nome: String in EXTRA_ANIMS:
		if ResourceLoader.exists(EXTRA_ANIMS[nome][0]):
			lista[nome] = EXTRA_ANIMS[nome]
	return lista


## Cria o sprite; o player.gd o poe como filho "Arte" (os testes o acham por esse nome).
func _init(corpo: CorpoPato) -> void:
	_corpo = corpo
	var lista := anims()
	if ResourceLoader.exists(DIVE_ANIM[0]):
		lista["dive"] = DIVE_ANIM
	sprite = Sprites.make_art_sprite(Sprites.art_frames(lista), ART_ORIGIN)
	sprite.name = "Arte"


## Premio das penas douradas: o chapeu na cabeca (filho do sprite: pisca junto com ele).
func vestir_chapeu() -> void:
	if _chapeu != null or not ResourceLoader.exists(CHAPEU_ARTE):
		return
	_chapeu = Sprite2D.new()
	_chapeu.name = "Chapeu"
	_chapeu.texture = load(CHAPEU_ARTE)
	_chapeu.centered = false
	_chapeu.position = CHAPEU_POS
	sprite.add_child(_chapeu)


func set_anim(nome: String) -> void:
	if nome == anim:
		return
	anim = nome
	sprite.play(nome)


## Dano e morte nao tem laco: recomeca do primeiro quadro mesmo se ja tinha parado.
func mostrar_dano() -> void:
	sprite.visible = true
	set_anim("dead" if _corpo.player_state == "dead" else "hurt")
	_tocar_do_comeco(anim)


## Acabou o tempo machucado: volta ao parado, do primeiro quadro.
func voltar_ao_parado() -> void:
	set_anim("idle")
	sprite.frame = 0


## Pousou de uma queda (mais de 10 px): o impacto pintado em pixels ("land") toca uma vez.
func comecar_pouso() -> void:
	pousando = true
	pulo_duplo = false
	if anim == "land":
		_tocar_do_comeco("land")


## Pulou: no segundo pulo toca a batida forte de asas desde o comeco.
func comecar_pulo(duplo: bool) -> void:
	pousando = false
	pulo_duplo = duplo
	if duplo and anim == "double_jump":
		_tocar_do_comeco("double_jump")


## Animacao de andar sozinho (entrada e saida da fase): "walk" se a tira existe, senao "run".
func anim_andando() -> String:
	return "walk" if sprite.sprite_frames.has_animation("walk") else "run"


## Pato inteiro, sem deslocamento nem escala fracionaria (estados sem pisca-pisca).
func mostrar_inteiro() -> void:
	sprite.position.x = 0.0
	sprite.scale = Vector2.ONE * Sprites.ART_SCALE
	sprite.visible = true


## Material de efeito que tenha sobrado (cutscenes): o pato volta ao normal.
func limpar_efeitos() -> void:
	sprite.material = null
	sprite.modulate.a = 1.0
	sprite.speed_scale = 1.0


func virar_sprite() -> void:
	sprite.flip_h = _corpo.xscale < 0
	if _chapeu != null:
		_chapeu.flip_h = sprite.flip_h
		_chapeu.position = Vector2(-CHAPEU_POS.x - _chapeu.texture.get_width() if sprite.flip_h else CHAPEU_POS.x, CHAPEU_POS.y)


## Machucado ou morrendo: a pose de dano/morte, sem pisca-pisca (o recuo e o encolher ja estao
## pintados no pato_dano.png).
func mostrar_machucado() -> void:
	mostrar_inteiro()
	sprite.speed_scale = 1.0
	pousando = false
	pulo_duplo = false
	set_anim("dead" if _corpo.player_state == "dead" else "hurt")


## Animacao que o corpo pede agora (antes de olhar para cima/baixo e do pouso).
func escolher_animacao(no_chao: bool) -> String:
	sprite.position.x = 0.0
	if sprite.material != null:
		sprite.material = null
		sprite.modulate.a = 1.0
	_esquecer_pulo_e_pouso()
	var proxima := _animacao_na_agua_ou_no_ar(no_chao)
	if proxima != "":
		return proxima
	return _animacao_no_chao()


## Toca a animacao escolhida; olhar (-1 cima, 1 baixo, 0 nao) e o pouso podem troca-la.
func mostrar_vivo(proxima: String, olhar: int) -> void:
	if olhar != 0:
		proxima = "look_up" if olhar < 0 else "look_down"
		pousando = false
	elif proxima == "idle" and pousando and _tem("land"):
		if anim == "land" and not sprite.is_playing():
			pousando = false  # o impacto acabou: volta ao parado
		else:
			proxima = "land"
	set_anim(proxima)
	sprite.speed_scale = _velocidade_da_animacao(proxima)
	# sem escala fracionaria: o esticar/achatar agora e quadro pintado (double_jump, land)
	sprite.scale = Vector2.ONE * Sprites.ART_SCALE
	var timer := _corpo.invulnerability_timer
	# pisca liga/desliga (sem alfa parcial: nada de cor fora da paleta nem contorno sumindo)
	sprite.visible = not (timer > 0 and timer % 12 < 6)


func _tocar_do_comeco(nome: String) -> void:
	sprite.play(nome)
	sprite.frame = 0


func _tem(nome: String) -> bool:
	return sprite.sprite_frames.has_animation(nome)


func _esquecer_pulo_e_pouso() -> void:
	var c := _corpo
	if c.swim != "none" or c.climbing or c.spdv >= -APEX_SPEED:
		pulo_duplo = false  # a batida do pulo duplo so vale enquanto sobe
	if c.swim != "none" or c.climbing or c.spdv != 0.0 or c.move != 0:
		pousando = false


## Nadando, escalando ou no ar; "" se esta parado ou andando no chao.
func _animacao_na_agua_ou_no_ar(no_chao: bool) -> String:
	var c := _corpo
	if c.swim == "surface":
		# boiando: remando ou parado (sem as tiras, o pato em pe de sempre)
		var nado := "swim" if c.move != 0 else "swim_idle"
		if _tem(nado):
			return nado
		return "run" if c.move != 0 else "idle"
	if c.swim == "dive":
		return "dive" if _tem("dive") else "fall"
	if c.climbing:
		return "climb" if _tem("climb") else "jump"
	if c.spdv < -APEX_SPEED:
		return "double_jump" if pulo_duplo and _tem("double_jump") else "jump"
	if c.spdv > APEX_SPEED:
		return "fall"
	if c.spdv != 0.0 and not no_chao:
		return "apex"  # no alto do pulo: a asa bate e os pes comecam a descer
	return ""


## Parado ou andando no chao: com a caixa acima da cabeca ou empurrando uma.
func _animacao_no_chao() -> String:
	var andando := _corpo.move != 0
	if _corpo.carrying != null:
		# pulo e queda continuam iguais; so no chao muda a pose
		var carga := "carry_run" if andando else "carry_idle"
		if _tem(carga):
			return carga
	elif andando and empurrando and _tem("push"):
		return "push"
	return "run" if andando else "idle"


func _velocidade_da_animacao(proxima: String) -> float:
	if _corpo.climbing and _corpo.spdv == 0.0:
		return 0.0
	if proxima == "dive" and _corpo.move == 0 and absf(_corpo.spdv) < NadoPato.DIVE_SPEED:
		return 0.5  # parado debaixo d'agua (so subindo devagar): pernada mais lenta
	return 1.0
