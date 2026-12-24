@tool
class_name Bando
extends Node2D
## Bando de aves solto de uma gaiola (O Topo da Torre, fase 10, proposta aprovada em 2026-12-22): voa ate o
## pouso e fica ali, asa com asa, como um pedaco de caminho em que o pato pisa. Com 'rota', leva o pato
## adiante e volta para buscar quem ficou. O mergulho do Rei espanta o bando, que logo se junta de novo.
## Origem = meio do topo da fila, no lugar em que ele esta preso. Arte: ave_branca.png e ave_azul.png
## (tools/arte/revisao_59_topo.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Solids := preload("res://scripts/nucleo/solids.gd")

const LARGURA_DA_AVE := 16.0
const ALTURA := 6.0  # espessura solida: o dorso das aves
const DORSO := 5.0  # linha do dorso dentro do quadro da arte
const ARTES: Array[String] = ["ave_branca", "ave_azul"]
const QUADROS := 16
const QUADRO_PASSO := 0.4
const VELOCIDADE_DO_VOO := 3.0
const VELOCIDADE_LEVANDO := 1.0
const VELOCIDADE_DA_VOLTA := 1.5
const QUADROS_DE_RAMPA := 12  # acelera e freia ao levar o pato
const ESPERA_PARA_VOLTAR := 100  # quadros sem o pato: da tempo de trocar de bando no ar
const QUADROS_ESPANTADO := 110
const ABERTURA_DO_SUSTO := 46.0  # px que cada ave se afasta

@export var quantas := 4:
	set(v):
		quantas = v
		queue_redraw()
## Pontos do voo depois de solto (px, relativos a origem); o ultimo e o pouso.
@export var voo := PackedVector2Array()
## Quanto ele leva o pato a partir do pouso (ZERO = fica parado).
@export var rota := Vector2.ZERO
## Outro bando que voa junto: basta o pato estar num dos dois.
@export var par: NodePath

var estado := "preso"  # preso | voando | pousado | espantado
var _proximo_ponto := 0
var _origem := Vector2.ZERO
var _pouso := Vector2.ZERO
var _marcha: MarchaSuave
var _desvio := Vector2.ZERO  # do pixel inteiro ao lugar exato, na rota
var _andado := 0.0  # px ao longo da rota
var _sem_pato := 0
var _susto := 0
var _quadro := 0.0


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	add_to_group("bando")
	_origem = position
	_pouso = _origem if voo.is_empty() else _origem + voo[voo.size() - 1]
	_marcha = MarchaSuave.new(QUADROS_DE_RAMPA, 0.0, rota.length())
	visible = false


func get_rect() -> Rect2:
	var largura := quantas * LARGURA_DA_AVE
	return Rect2(global_position.x - largura * 0.5, global_position.y, largura, ALTURA)


## Som do passo do pato em cima (contrato de PassosPato).
func som_do_chao() -> String:
	return "grama"


## A gaiola (ou o viveiro) abriu.
func set_active(on: bool) -> void:
	if not on or estado != "preso":
		return
	estado = "voando"
	visible = true
	Game.audio.play_sfx("swoop")


## O Rei mergulhou nele: abre-se por um instante e quem estava em cima cai.
func espantar() -> void:
	if estado != "pousado":
		return
	estado = "espantado"
	_susto = QUADROS_ESPANTADO
	remove_from_group("solid")
	remove_from_group("plataforma")


func leva_o_pato() -> bool:
	return estado == "pousado" and PassageirosPlataforma.em_cima(get_tree(), get_rect()).any(
		func(corpo: Node) -> bool: return corpo is Player)


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing" or estado == "preso":
		return
	_quadro = fmod(_quadro + QUADRO_PASSO, QUADROS)
	queue_redraw()
	if estado == "voando":
		_voar()
		return
	if estado == "espantado":
		_juntar()
	if rota != Vector2.ZERO:
		_seguir_a_rota()


func _voar() -> void:
	if _proximo_ponto >= voo.size():
		_pousar()
		return
	var alvo := _origem + voo[_proximo_ponto]
	position = position.move_toward(alvo, VELOCIDADE_DO_VOO)
	if position == alvo:
		_proximo_ponto += 1


func _juntar() -> void:
	_susto -= 1
	if _susto <= 0:
		_pousar()


## So vira chao com o lugar livre: o pato que passa por ali nao pode ficar preso dentro das aves.
func _pousar() -> void:
	if Solids.corpo_em(get_tree(), get_rect()):
		return
	estado = "pousado"
	add_to_group("solid")
	add_to_group("plataforma")


func _seguir_a_rota() -> void:
	var parceiro := get_node_or_null(par) as Bando
	var com_pato := leva_o_pato() or parceiro != null and parceiro.leva_o_pato()
	_sem_pato = 0 if com_pato else _sem_pato + 1
	var antes := _andado
	if com_pato:
		_andado = _marcha.passo(_andado, rota.length(), VELOCIDADE_LEVANDO)
	elif _sem_pato > ESPERA_PARA_VOLTAR:
		_andado = _marcha.passo(_andado, 0.0, VELOCIDADE_DA_VOLTA)
	else:  # esperando o pato: freia onde esta
		_andado = _marcha.passo(_andado, _andado, VELOCIDADE_LEVANDO)
	if _andado != antes:
		var lugar := _pouso + rota.normalized() * _andado
		_deslocar(lugar.round() - position)
		_desvio = lugar - position


## Contrato de PassageirosPlataforma: a fracao que a colisao em pixel inteiro nao mostra.
func desvio_do_desenho() -> Vector2:
	return _desvio


func _deslocar(passo: Vector2) -> void:
	var levados := PassageirosPlataforma.em_cima(get_tree(), get_rect()) if estado == "pousado" else []
	position += passo
	for passageiro in levados:
		passageiro.carry_by(passo, self)


## 0 = asa com asa, 1 = o mais aberto do susto.
func _abertura() -> float:
	return sin(PI * _susto / QUADROS_ESPANTADO) if estado == "espantado" else 0.0


func _draw() -> void:
	draw_set_transform(_desvio)
	var abertura := _abertura() * ABERTURA_DO_SUSTO
	for i in quantas:
		var do_meio := i - (quantas - 1) * 0.5
		var lugar := Vector2(do_meio * LARGURA_DA_AVE, 0.0)
		lugar += Vector2(signf(do_meio) * abertura, -abertura * (0.6 + 0.3 * (i % 2)))
		var quadro := posmod(int(_quadro) + i * 5, QUADROS)
		Sprites.draw_art(self, ARTES[i % ARTES.size()], roundf(lugar.x) - LARGURA_DA_AVE * 0.5,
			roundf(lugar.y) - DORSO, quadro, QUADROS)
