class_name PlataformaConduzida
extends Node2D
## Tabua solida movida por outro no (prato do Contrapeso, estrado da RodaRelogio): sempre na
## horizontal, leva quem esta em cima. Origem = meio do topo. Quem a conduz escolhe o destino e o
## que fazer com um corpo no caminho: o contrapeso para, a roda atravessa.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const ALTURA := 8.0

var _largura := 48.0
var _arte := ""
var _quadros := 1
var _quadro := 0
var _desvio := Vector2.ZERO  # do pixel inteiro ao lugar exato


func _init(largura: float, arte: String, meio_do_topo: Vector2, quadros := 1) -> void:
	_largura = largura
	_arte = arte
	_quadros = quadros
	position = meio_do_topo.round()
	_desvio = meio_do_topo - position


func _ready() -> void:
	add_to_group("solid")
	add_to_group("plataforma")


func get_rect() -> Rect2:
	return _rect_em(global_position)


## Pato vivo e caixas paradas em pe na tabua.
func passageiros() -> Array:
	return PassageirosPlataforma.em_cima(get_tree(), get_rect())


## Nenhum corpo, fora os passageiros, ocupa o lugar 'destino' (posicao relativa ao no pai)?
func livre_em(destino: Vector2) -> bool:
	var area := _rect_em(global_position + destino.round() - position)
	var em_cima := passageiros()
	for corpo in get_tree().get_nodes_in_group("weight"):
		if corpo not in em_cima and area.intersects(corpo.get_mask()):
			return false
	return true


## Vai para 'destino' em pixel inteiro (com meio pixel o pe do pato entraria na tabua).
func mover_para(destino: Vector2) -> void:
	var levados := passageiros()
	var deslocamento := destino.round() - position
	position += deslocamento
	_desvio = destino - position
	queue_redraw()
	for passageiro in levados:
		passageiro.carry_by(deslocamento, self)


## Contrato de PassageirosPlataforma: a fracao que a colisao em pixel inteiro nao mostra.
func desvio_do_desenho() -> Vector2:
	return _desvio


## Desligada, a tabua passa por quem esta no caminho em vez de prender o corpo dentro dela.
func deixar_solida(solida: bool) -> void:
	if solida and not is_in_group("solid"):
		add_to_group("solid")
	elif not solida and is_in_group("solid"):
		remove_from_group("solid")


func mostrar_quadro(quadro: int) -> void:
	if quadro != _quadro:
		_quadro = quadro
		queue_redraw()


## Som do passo do pato em cima (contrato de PassosPato).
func som_do_chao() -> String:
	return "madeira"


func _rect_em(meio_do_topo: Vector2) -> Rect2:
	return Rect2(meio_do_topo.x - _largura * 0.5, meio_do_topo.y, _largura, ALTURA)


func _draw() -> void:
	Sprites.draw_art(self, _arte, _desvio.x - _largura * 0.5, _desvio.y, _quadro, _quadros)
