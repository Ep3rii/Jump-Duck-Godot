class_name JacareDormindo
extends Node2D
## Jacare comum dormindo no chao do covil (fase 4, proposta aprovada em 2026-12-21). Pisar no chao perto
## dele o acorda: abre a boca (o aviso) e morde quem ainda estiver ao alcance, 1 coracao; depois volta a
## dormir. Morde so para o lado em que acordou: atras da cauda o pato escapa. Quem salta por cima dele nao o acorda. Nao leva pisao. Origem = meio da barriga, no chao.
## Arte: a tira do jacare comum (0-15 nado, 16-31 boca abrindo) e sono.png.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const PERTO := 36.0  # px: o passo do pato ali o acorda
const ALCANCE := 34.0  # px do meio dele ate onde a mordida pega: o focinho parado fica a 16, o resto e o bote
const MEIO_CORPO := 16.0
const ALTURA := 20.0
const AVISO := 34  # quadros abrindo a boca: da para sair correndo
const MORDE := 14
const PIVO := Vector2(16, 11)
const QUADROS := 48
const BOCA_ABRINDO := 16
const FPS_SONO := 8.0

var estado := "dorme"  # dorme | aviso | morde
var _quadros := 0
var _dir := -1
var _tempo := 0.0


func _ready() -> void:
	add_to_group("jacare_dormindo")


func _physics_process(delta: float) -> void:
	if Game.estado.game_state != "playing":
		return
	_tempo += delta
	_quadros = maxi(0, _quadros - 1)
	var pato := get_tree().get_first_node_in_group("player") as Player
	match estado:
		"dorme" when pato != null and _pisou_perto(pato):
			_acorda(pato)
		"aviso" when _quadros == 0:
			_morde(pato)
		"morde" when _quadros == 0:
			estado = "dorme"
	queue_redraw()


func _pisou_perto(pato: Player) -> bool:
	return (pato.corpo.player_state == "alive" and absf(pato.position.x - position.x) < PERTO
		and absf(pato.position.y - position.y) < 4.0 and pato.colisao.no_chao())


func _acorda(pato: Player) -> void:
	estado = "aviso"
	_quadros = AVISO
	_dir = 1 if pato.position.x > position.x else -1
	Game.audio.play_sfx("jacare_rosnado")


func _morde(pato: Player) -> void:
	estado = "morde"
	_quadros = MORDE
	Game.audio.play_sfx("bite")
	var esquerda := MEIO_CORPO if _dir > 0 else ALCANCE
	var area := Rect2(position.x - esquerda, position.y - ALTURA, MEIO_CORPO + ALCANCE, ALTURA)
	if pato != null and area.intersects(pato.get_mask()):
		pato.dano.tomar_dano(position.x)


func _draw() -> void:
	var quadro := 0
	if estado == "aviso":
		quadro = BOCA_ABRINDO + int((1.0 - _quadros / float(AVISO)) * 15.0)
	elif estado == "morde":
		quadro = BOCA_ABRINDO + int(_quadros / float(MORDE) * 15.0)
	Sprites.draw_bicho(self, "jacare", quadro, QUADROS, PIVO, _dir < 0, Color.WHITE, Vector2.ZERO)
	if estado == "dorme":
		Sprites.draw_art(self, "sono", _dir * 12.0 - 8.0, -26.0, posmod(int(_tempo * FPS_SONO), 16), 16)
