extends Node2D
## Climax do fim da fase 9 (fase8.tscn, "O POCO ALTO"): quando o pato chega no alto (pisando na
## area 'gatilho'), a musica fica tensa (Game.audio.musica_tensa), a camera desliza ate o portao do topo
## (camera.gd mostrar) e o REI GAVIAO desce voando pela claraboia do teto, para no alto da sala,
## provoca o pato com uma fala curta (Game.legendas.legendar) e some de novo para o alto. O pato fica
## parado so durante a passagem (player.conduzir); quando o Rei vai embora, a camera volta e o
## controle tambem. Acontece uma vez por fase carregada.
## A musica tensa desliga quando o pato morre ou sai do alto (e religa quando ele volta para a
## 'zona_tensa') e quando o portao abre (portao_topo.gd); comecar a fase de novo tambem desliga
## (game.gd begin_level). Num dano com volta ao checkpoint (que fica no alto), a musica volta ao
## normal e so fica tensa de novo depois de CALMA quadros com o pato de pe.
## So a arte e os quadros do chefe (gaviao_chefe.gd, chefe_gaviao.png) sao reaproveitados: este
## no nao e inimigo (nao machuca, nao leva golpe).
## A posicao do no e a do Rei (o centro do corpo); 'entrada', 'parada' e 'saida' sao px do mundo.

const GaviaoChefe := preload("res://scripts/chefes/gaviao_chefe.gd")
const Sprites := preload("res://scripts/nucleo/sprites.gd")
const MusicaTensa := preload("res://scripts/nucleo/musica_tensa.gd")

## Area (px do mundo) em que o pato, pisando no chao, dispara a passagem.
@export var gatilho := Rect2(72, 168, 152, 32)
## Area em que a musica tensa toca de novo depois de uma morte (o alto da sala).
@export var zona_tensa := Rect2(0, 32, 768, 168)
## Por onde o Rei chega (fora da tela), onde paira e fala, e por onde some.
@export var entrada := Vector2(640, -40)
@export var parada := Vector2(640, 84)
@export var saida := Vector2(640, -64)
## Centro do que a camera mostra (o portao e a claraboia em cima dele).
@export var ponto_camera := Vector2(576, 108)
@export var falas := PackedStringArray([
	"REI GAVIÃO: AINDA DE PÉ, PATINHO? HA!",
	"REI GAVIÃO: ESSE PORTÃO SÓ ABRE COM A CHAVE... E LÁ NO TOPO EU TE ESPERO!"])

const CAMERA_IDA := 40
const CAMERA_VOLTA := 36
const ATRASO := 14  # quadros entre o comeco do pan e o Rei aparecer
const CHEGADA := 54  # quadros descendo ate a parada
const SUBIDA := 44  # quadros subindo ate sumir
const DEPOIS_DA_FALA := 10
const SEGURA := 100000  # o pato fica parado ate o Rei ir embora (soltar() libera antes)
const CALMA := 240  # quadros (4 s) de musica normal depois de levar dano/morrer

var estado := "espera"  # espera | chegando | fala | indo | fim
var _t := 0
var _anim := 0.0
var _dir := -1
var _espera_fala := 0
var _calma := 0  # conta a CALMA depois do dano


func _ready() -> void:
	add_to_group("rei_passagem")
	add_to_group("luz")
	visible = false
	position = entrada
	MusicaTensa.stream()  # sintetiza ja (na carga da fase), para a troca nao travar o jogo


func _physics_process(_delta: float) -> void:
	if Game.estado.game_state != "playing":
		return
	_anim += 1.0
	var p: Node2D = get_tree().get_first_node_in_group("player")
	if p == null:
		return
	match estado:
		"espera":
			if _pisando_no_gatilho(p):
				_comeca(p)
		"chegando":
			_t += 1
			var k := clampf(float(_t - ATRASO) / CHEGADA, 0.0, 1.0)
			if _t >= ATRASO:
				visible = true
				var e := 1.0 - (1.0 - k) * (1.0 - k)  # freia ao chegar
				position = entrada.lerp(parada, e) + Vector2(roundf(sin(k * TAU) * 5.0), 0.0)
				_dir = -1 if p.position.x < position.x else 1
			if _t == ATRASO:
				Game.audio.play_sfx("swoop")
			if k >= 1.0:
				estado = "fala"
				_t = 0
				Game.audio.play_sfx("screech")
				var seg := Game.legendas.legendar(Array(falas), 2.8, true)
				_espera_fala = int(ceil(seg * 60.0)) + DEPOIS_DA_FALA
		"fala":
			# com a fala esperando o jogador a fase congela; o contador so anda depois dela
			_espera_fala -= 1
			position = parada + Vector2(0.0, roundf(sin(_anim * 0.12) * 2.0))
			if _espera_fala <= 0:
				estado = "indo"
				_t = 0
				Game.audio.play_sfx("swoop")
				_soltar(p)
		"indo":
			_t += 1
			var k2 := clampf(float(_t) / SUBIDA, 0.0, 1.0)
			position = parada.lerp(saida, k2 * k2)
			if k2 >= 1.0:
				estado = "fim"
				visible = false
		"fim":
			_musica_depois(p)


func _pisando_no_gatilho(p: Node2D) -> bool:
	if p.player_state != "alive":
		return false
	var spdv: float = p.get("spdv") if p.get("spdv") != null else 0.0
	return gatilho.has_point(p.position) and spdv == 0.0


func _comeca(p: Node2D) -> void:
	estado = "chegando"
	_t = 0
	position = entrada
	Game.audio.musica_tensa(true)
	var cam := get_viewport().get_camera_2d()
	if cam != null and cam.has_method("mostrar"):
		cam.mostrar(ponto_camera, CAMERA_IDA)
	p.conduzir(p.position.x, SEGURA)


## O Rei vai embora: a camera volta para o pato e ele volta a obedecer.
func _soltar(p: Node2D) -> void:
	var cam := get_viewport().get_camera_2d()
	if cam != null and cam.has_method("soltar_mostrar"):
		cam.soltar_mostrar(CAMERA_VOLTA)
	if p.player_state == "auto":
		p.conduzir(p.position.x)  # destino = onde esta: volta a "alive" no proximo quadro


## Depois da passagem: morreu (ou desceu do alto), a musica volta ao normal; de volta ao alto,
## fica tensa de novo (ate o portao abrir).
func _musica_depois(p: Node2D) -> void:
	var st: String = p.player_state
	var quer := Game.audio.musica_tensa_ligada
	if st == "dead" or st == "hurt":
		quer = false
		_calma = CALMA
	elif st == "alive" or st == "auto":
		if _calma > 0:
			_calma -= 1
			quer = false
		else:
			quer = zona_tensa.has_point(p.position) and not _portao_aberto()
	if quer != Game.audio.musica_tensa_ligada:
		Game.audio.musica_tensa(quer)


func _portao_aberto() -> bool:
	var portao := get_tree().get_first_node_in_group("portao_topo")
	return portao != null and portao.estado != "fechado" and portao.estado != "chave"


## O Rei fica com a cor da propria arte no escuro (luz.gd), como o chefe.
func luzes() -> Array:
	if not visible:
		return []
	return [[global_position, 54.0, Color(1.0, 1.0, 1.0), 0.85]]


# ------------------------------------------------------------------- desenho
func _process(_delta: float) -> void:
	if visible:
		queue_redraw()


## Quadro da tira do chefe: voo (batendo as asas) e, parado falando, o bico mexendo.
func _quadro() -> int:
	if estado == "fala" and GaviaoChefe._tem_bloco(GaviaoChefe.B_FALA):
		return GaviaoChefe.B_FALA + int(_anim / 2.0) % 16
	var passo := 1.2 if estado == "indo" else 1.5
	return GaviaoChefe.B_VOO + int(_anim / passo) % 16


func _draw() -> void:
	var t := Sprites.art(GaviaoChefe.ARTE)
	if t == null:
		return
	var qa: Vector3 = GaviaoChefe._quadro_arte()
	var pivo: Vector2 = GaviaoChefe._pivo()
	var q := posmod(_quadro(), GaviaoChefe._n_quadros())
	var ajuste := position.round() - position  # desenho preso a grade de pixels
	draw_set_transform(ajuste, 0.0, Vector2(-1, 1) if _dir < 0 else Vector2.ONE)
	draw_texture_rect_region(t, Rect2(-pivo, Vector2(qa.x, qa.y)),
		Rect2(q * qa.x, 0.0, qa.x, qa.y))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
