@tool
class_name EstanteDeslizante
extends Node2D
## Estante sobre trilho da biblioteca (Corredor do Rei, fase 5): o pato empurra andando contra ela, dos
## dois lados. Vira degrau, abre a passagem que tapava ou fica de ponte sobre um fosso (o trilho
## atravessa o vao). Decisao do dono (2026-12-21): ela FICA onde foi deixada. Tem 3 blocos de altura, o
## que o pulo duplo sobe: da para passar por cima e empurrar de volta. So embaixo de uma parede isso nao
## vale, e ai 'direita_ate' impede que ela tape a passagem com o pato do outro lado.
## Origem = canto INFERIOR esquerdo. Arte: tools/arte/revisao_53_corredor.py.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Solids := preload("res://scripts/nucleo/solids.gd")

const LADO := 48.0
const VELOCIDADE := 1.0  # px por quadro: metade do passo do pato, ela e pesada
const DESENHOS := 2
const TRILHO := 16.0
const SOM_A_CADA := 24.0  # px

## Ate onde vai a borda esquerda dela, em x do mundo (px): do comeco ao fim do trilho.
@export var trilho := Vector2.ZERO:
	set(v):
		trilho = v
		queue_redraw()
## Ate onde o pato a empurra para a DIREITA (borda esquerda, x do mundo; 0 = ate o fim do trilho). Para a
## estante que comeca tapando um vao: quem ja passou por ela nao a consegue por de volta la dentro.
@export var direita_ate := 0.0

var _desde_o_som := SOM_A_CADA


func _ready() -> void:
	if not Engine.is_editor_hint():
		add_to_group("solid")
		add_to_group("plataforma")


func get_rect() -> Rect2:
	return Rect2(global_position.x, global_position.y - LADO, LADO, LADO)


## Som do passo do pato em cima (contrato de PassosPato).
func som_do_chao() -> String:
	return "madeira"


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	var pato := get_tree().get_first_node_in_group("player") as Player
	var sentido := _empurrada_por(pato)
	if sentido == 0:
		return
	if sentido > 0 and direita_ate > 0.0 and position.x >= direita_ate:
		return
	var destino := clampf(position.x + VELOCIDADE * sentido, trilho.x, trilho.y)
	if destino == position.x or not _livre_em(destino, pato):
		return
	_desliza(destino - position.x)


## -1 ou 1 se o pato, no chao, anda contra a lateral dela; 0 se nao.
func _empurrada_por(pato: Player) -> int:
	if pato == null or pato.corpo.player_state != "alive" or pato.corpo.move == 0 or not pato.colisao.no_chao():
		return 0
	var sentido: int = signi(pato.corpo.move)
	var mascara := pato.get_mask()
	mascara.position.x += 2.0 * sentido
	var do_lado_certo := (get_rect().get_center().x - pato.position.x) * sentido > LADO * 0.5
	return sentido if do_lado_certo and mascara.intersects(get_rect()) else 0


func _livre_em(x: float, pato: Player) -> bool:
	var area := Rect2(x, position.y - LADO, LADO, LADO - 1.0)
	return not Solids.hits(Solids.snapshot(get_tree()), area, [self]) and not area.intersects(pato.get_mask())


func _desliza(dx: float) -> void:
	var em_cima := PassageirosPlataforma.em_cima(get_tree(), get_rect())
	position.x += dx
	for passageiro in em_cima:
		passageiro.carry_by(Vector2(dx, 0.0), self)
	_desde_o_som += absf(dx)
	if _desde_o_som >= SOM_A_CADA:
		_desde_o_som = 0.0
		Game.audio.play_sfx("thud")
	queue_redraw()


func _draw() -> void:
	var x := trilho.x
	while x < trilho.y + LADO:
		Sprites.draw_art(self, "trilho", x - position.x, 0.0)
		x += TRILHO
	var desenho := posmod(int(trilho.x / TRILHO), DESENHOS)
	Sprites.draw_art(self, "estante_deslizante", 0.0, -LADO, desenho, DESENHOS)
