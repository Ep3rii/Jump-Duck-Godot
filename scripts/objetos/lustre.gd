@tool
class_name Lustre
extends Node2D
## Lustre pendurado no teto do Salao dos Lustres (fase 5, proposta aprovada em 2026-12-21): o aro
## de ferro e uma plataforma solida que balanca como pendulo e leva quem esta em cima. Decisao do
## dono: so plataforma, nunca machuca (quem erra o pulo cai no fosso, que ja custa 1 coracao).
## Origem = ponto de pendura no teto; o aro fica 'comprimento' px abaixo, sempre na horizontal.
## Na ponte quebrada (fase 2, 2026-12-21) a mesma peca e uma tabua pendurada por cordas (aparencia).
## Arte: lustre.png (16 quadros de 48x24, topo do aro na linha TOPO_ARO) e lustre_elo.png (elos
## de 4x4), de tools/arte/revisao_49_corredor.py;
## balanco_ponte.png e corda_elo.png, nas mesmas medidas, de revisao_56_caminho.py; gaiola_larga.png, de
## revisao_59_topo.py.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const LARGURA := 48.0
const ALTURA_ARO := 4.0  # espessura solida do aro (o pato pisa no topo)
const TOPO_ARO := 8.0  # linha do topo do aro dentro do quadro da arte
const QUADROS := 16
const QUADRO_PASSO := 0.25  # quadros da arte por quadro de fisica (velas tremulando)
const ELO := 4.0
const ELO_PASSO := 3.0  # px entre os elos ao longo da corrente
const PONTA_DA_CORRENTE := 22.0  # px do meio do aro ate onde cada corrente prende

## Aparencia -> [arte da peca, arte do elo, som do passo].
const PECAS := {"lustre": ["lustre", "lustre_elo", "pedra"], "ponte": ["balanco_ponte", "corda_elo", "madeira"],
	"gaiola": ["gaiola_larga", "lustre_elo", "pedra"]}

## So muda o desenho e o som: aro de ferro, tabua da ponte ou gaiola larga do viveiro (fase 10).
@export_enum("lustre", "ponte", "gaiola") var aparencia := "lustre":
	set(v):
		aparencia = v
		queue_redraw()
## Do ponto de pendura ate o topo do aro (px).
@export var comprimento := 128.0:
	set(v):
		comprimento = v
		queue_redraw()
## Quanto o aro vai para cada lado no balanco (px na horizontal).
@export var amplitude := 24.0
## Quadros de fisica para ir e voltar.
@export var periodo := 150
## Ponto do balanco no comeco da fase (0..1 do periodo): lustres vizinhos fora de compasso.
@export_range(0.0, 1.0) var fase_inicial := 0.0

var last_delta := Vector2.ZERO
var _quadros := 0  # quadros de fisica desde o comeco da fase
var _aro := Vector2.ZERO  # meio do topo do aro, relativo a origem
var _desvio := Vector2.ZERO  # do pixel inteiro ao lugar exato
var _quadro_arte := 0.0


func _ready() -> void:
	add_to_group("solid")
	add_to_group("plataforma")
	_aro = deslocamento_do_aro(0)


## Meio do topo do aro, relativo a origem, depois de 'quadros' quadros de fisica (pixel inteiro,
## como a plataforma movel: com meio pixel o pe do pato entrava no aro e ele caia atraves).
func deslocamento_do_aro(quadros: int) -> Vector2:
	return _lugar_exato(quadros).round()


func _lugar_exato(quadros: int) -> Vector2:
	var angulo_max := asin(clampf(amplitude / maxf(comprimento, 1.0), -1.0, 1.0))
	var angulo := angulo_max * sin(TAU * (float(quadros) / maxf(periodo, 1) + fase_inicial))
	return Vector2(sin(angulo), cos(angulo)) * comprimento


func get_rect() -> Rect2:
	var topo := global_position + _aro
	return Rect2(topo.x - LARGURA * 0.5, topo.y, LARGURA, ALTURA_ARO)


## Contrato de PassageirosPlataforma: a fracao que a colisao em pixel inteiro nao mostra.
func desvio_do_desenho() -> Vector2:
	return _desvio


## Som do passo do pato em cima (contrato de PassosPato).
func som_do_chao() -> String:
	return PECAS[aparencia][2]


func _physics_process(_delta: float) -> void:
	last_delta = Vector2.ZERO
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	var passageiros := PassageirosPlataforma.em_cima(get_tree(), get_rect())
	_quadros += 1
	var novo := deslocamento_do_aro(_quadros)
	last_delta = novo - _aro
	_aro = novo
	_desvio = _lugar_exato(_quadros) - _aro
	_quadro_arte = fmod(_quadro_arte + QUADRO_PASSO, QUADROS)
	for passageiro in passageiros:
		passageiro.carry_by(last_delta, self)
	queue_redraw()


func _draw() -> void:
	if Engine.is_editor_hint():
		_aro = deslocamento_do_aro(0)
	var aro := _aro + _desvio
	for lado in [-1.0, 1.0]:
		_desenha_corrente(aro + Vector2(lado * PONTA_DA_CORRENTE, 0.0))
	var arte: String = PECAS[aparencia][0]
	if Sprites.has_art(arte):
		Sprites.draw_art(self, arte, aro.x - LARGURA * 0.5, aro.y - TOPO_ARO, int(_quadro_arte), QUADROS)
	else:
		draw_rect(Rect2(aro.x - LARGURA * 0.5, aro.y, LARGURA, ALTURA_ARO), Color(0.35, 0.41, 0.53))


## Elos de 4x4 da origem ate 'ponta' (sem girar a arte; sem arredondar, para balancarem junto com o aro), alternando de frente e
## de lado como uma corrente.
func _desenha_corrente(ponta: Vector2) -> void:
	var arte: String = PECAS[aparencia][1]
	if not Sprites.has_art(arte):
		draw_line(Vector2.ZERO, ponta, Color(0.1, 0.1, 0.15))
		return
	var elos := int(ponta.length() / ELO_PASSO)
	for i in elos:
		var centro := ponta * (float(i) / maxf(elos, 1))
		Sprites.draw_art(self, arte, centro.x - ELO * 0.5, centro.y - ELO * 0.5, i % 2, 2)
