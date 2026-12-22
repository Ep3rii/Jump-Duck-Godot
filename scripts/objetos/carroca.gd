@tool
class_name Carroca
extends Node2D
## Carroca abandonada da estrada (O Caminho, fase 2, proposta aprovada em 2026-12-21). O pato a empurra
## para a direita; quando o chao acaba debaixo do meio dela, ela se solta e desce a ladeira rolando ate
## bater numa parede, onde fica de degrau. Da para ir em cima dela. Nunca machuca o pato (empurra quem
## esta na frente e espera quem nao tem para onde ir), mas derruba os inimigos do caminho.
## Se o pato volta para bem antes da ladeira, ela reaparece no alto, fora da tela: a flor que so se
## alcanca de cima dela nunca se perde. Origem = meio da base. Arte: carroca.png (revisao_56_caminho.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Solids := preload("res://scripts/nucleo/solids.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")

enum Estado { PARADA, SOLTA, ENCOSTADA }

const TAMANHO := Vector2(48.0, 32.0)
const VEL_MAX := 1.9  # um pouco menos que o pato correndo (2,0): da para alcancar e subir nela
const ACELERA := 0.05
const QUEDA_MAX := 4.0
const GRAVIDADE := 0.25
## Quem esta ate tantos px abaixo dela tambem e empurrado: senao ela cairia em cima dele.
const EMPURRA_ABAIXO := 56.0
const VOLTA_LONGE := 300.0  # px a esquerda do comeco: mais que meia tela
const QUADROS := 16
const PX_POR_QUADRO := 3.6  # a volta da roda (raio 9) em 16 quadros
const GOLPE := 99

var estado := Estado.PARADA
var _inicio := Vector2.ZERO
var _vel := Vector2.ZERO
var _rodado := 0.0


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	_inicio = position
	add_to_group("solid")
	add_to_group("plataforma")
	add_to_group("carroca")


func get_rect() -> Rect2:
	return _area_em(position)


## Som do passo do pato em cima (contrato de PassosPato).
func som_do_chao() -> String:
	return "madeira"


## O pato anda contra ela (CargaPato): so vai para a direita, no rumo da ladeira.
func empurrar(dx: float) -> bool:
	if estado != Estado.PARADA or dx <= 0.0 or _bate(Vector2(dx, 0.0)):
		return false
	_mover(Vector2(dx, 0.0))
	if not _chao_no_meio():
		estado = Estado.SOLTA
		_vel = Vector2(dx, 0.0)
		Game.audio.play_sfx("crack")
	return true


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	if estado == Estado.SOLTA:
		_rolar()
		_derrubar_inimigos()
	if estado != Estado.PARADA and _pato_voltou_para_longe():
		_recomecar()


func _rolar() -> void:
	_cair()
	_vel.x = move_toward(_vel.x, VEL_MAX, ACELERA)
	if _bate(Vector2(_vel.x, 0.0)):
		if _vel.y == 0.0:
			_encostar()
		return
	if _caminho_livre_do_pato(_vel.x):
		_mover(Vector2(_vel.x, 0.0))


func _cair() -> void:
	_vel.y = minf(_vel.y + GRAVIDADE, QUEDA_MAX)
	for px in ceili(_vel.y):
		if _bate(Vector2(0.0, 1.0)):
			_vel.y = 0.0
			return
		_mover(Vector2(0.0, 1.0))


## Bateu na parede do fim: anda o que falta, pixel a pixel, e fica.
func _encostar() -> void:
	position.x = roundf(position.x)
	while not _bate(Vector2(1.0, 0.0)):
		_mover(Vector2(1.0, 0.0))
	estado = Estado.ENCOSTADA
	_vel = Vector2.ZERO
	Game.audio.play_sfx("thud")
	Particulas.emit(get_tree(), "pouso", position, 8)


## Empurra quem esta na frente (ou no degrau de baixo). Falso = ele nao tem para onde ir: ela espera.
func _caminho_livre_do_pato(dx: float) -> bool:
	var frente := _area_em(position + Vector2(dx, 0.0))
	frente.size.y += EMPURRA_ABAIXO
	for pato: Player in get_tree().get_nodes_in_group("player"):
		if not frente.intersects(pato.get_mask()):
			continue
		if pato.position.x > position.x:
			pato.carry_by(Vector2(ceilf(dx), 0.0), self)
		if frente.intersects(pato.get_mask()):
			return false
	return true


func _derrubar_inimigos() -> void:
	for inimigo: Enemy in get_tree().get_nodes_in_group("enemy"):
		if get_rect().intersects(inimigo.get_mask()):
			inimigo.hit(GOLPE)


func _mover(d: Vector2) -> void:
	var em_cima := PassageirosPlataforma.em_cima(get_tree(), get_rect())
	position += d
	_rodado += d.x
	for passageiro in em_cima:
		passageiro.carry_by(d, self)
	queue_redraw()


func _pato_voltou_para_longe() -> bool:
	var pato: Player = get_tree().get_first_node_in_group("player")
	return pato != null and pato.position.x < _inicio.x - VOLTA_LONGE


func _recomecar() -> void:
	estado = Estado.PARADA
	_vel = Vector2.ZERO
	position = _inicio
	queue_redraw()


func _area_em(base: Vector2) -> Rect2:
	return Rect2(base.x - TAMANHO.x * 0.5, base.y - TAMANHO.y, TAMANHO.x, TAMANHO.y)


func _bate(d: Vector2) -> bool:
	return Solids.hits(Solids.snapshot(get_tree()), _area_em(position + d), [self])


func _chao_no_meio() -> bool:
	return Solids.hits(Solids.snapshot(get_tree()), Rect2(position.x - 1.0, position.y, 2.0, 2.0), [self])


func _draw() -> void:
	var quadro := posmod(int(_rodado / PX_POR_QUADRO), QUADROS)
	Sprites.draw_art(self, "carroca", -TAMANHO.x * 0.5 - 1.0, -TAMANHO.y - 1.0, quadro, QUADROS)
