@tool
class_name Contrapeso
extends Node2D
## Dois pratos presos a mesma corrente (Escadaria, fase 7, proposta aprovada em 2026-12-21): o mais
## pesado desce e o outro sobe. A caixa pesa mais que o pato, entao ela segura o outro prato erguido
## com ele em cima. Vazio, volta ao repouso: o desafio nunca trava.
## Origem = meio do topo do primeiro prato em repouso (o lado por onde o pato chega). O primeiro so
## desce dali, e o segundo so sobe do lugar dele.
## Arte: tools/arte/revisao_51_escadaria.py e lustre_elo.png (a corrente).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const LARGURA := 48.0
const PESO_PATO := 1
const PESO_CAIXA := 2
const VELOCIDADE := 0.75  # px por quadro
const QUADROS_DE_RAMPA := 12  # acelera e freia
const ELO_PASSO := 3
const QUADROS_ROLDANA := 16
const PX_POR_QUADRO_DA_ROLDANA := 2.0

## Do primeiro prato ao segundo, na horizontal (px; negativo = para a esquerda).
@export var distancia := 96.0
## Altura do segundo prato em repouso, relativa a do primeiro (px; positivo = mais baixo).
@export var desnivel := 48.0
## Quanto os pratos andam (px).
@export var curso := 48.0
## Altura das roldanas acima da origem (px).
@export var altura_roldanas := 96.0

var _descido := 0.0  # quanto o primeiro prato desceu, de 0 a curso
var _marcha: MarchaSuave
var _pratos: Array[PlataformaConduzida] = []


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	_marcha = MarchaSuave.new(QUADROS_DE_RAMPA, 0.0, curso)
	for i in 2:
		var prato := PlataformaConduzida.new(_largura(), _arte_do_prato(), _lugar_do_prato(i, 0.0), _quadros_do_prato())
		_pratos.append(prato)
		add_child(prato)


## Prato 0 (o do lado da chegada) ou 1.
func prato(qual: int) -> PlataformaConduzida:
	return _pratos[qual]


## O primeiro prato chegou embaixo e o segundo esta no alto.
func erguido() -> bool:
	return _descido >= curso


func _largura() -> float:
	return LARGURA


func _arte_do_prato() -> String:
	return "contrapeso_prato"


func _quadros_do_prato() -> int:
	return 1


func _lugar_do_prato(qual: int, descido: float) -> Vector2:
	return Vector2(0.0, descido) if qual == 0 else Vector2(distancia, desnivel - descido)


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	var novo := _marcha.passo(_descido, _alvo(), VELOCIDADE)
	if novo == _descido:
		return
	for i in 2:
		if not _pratos[i].livre_em(_lugar_do_prato(i, novo)):
			_marcha.travar()
			return
	_descido = novo
	for i in 2:
		_pratos[i].mover_para(_lugar_do_prato(i, novo))
	queue_redraw()


func _alvo() -> float:
	var primeiro := _peso_em(_pratos[0])
	var segundo := _peso_em(_pratos[1])
	if primeiro > segundo:
		return curso
	if primeiro == segundo and primeiro > 0:
		return _descido
	return 0.0


## So pesa quem tem o centro sobre o prato: a caixa empurrada pela metade ainda esta na beira.
func _peso_em(tabua: PlataformaConduzida) -> int:
	var area := tabua.get_rect()
	var total := 0
	for corpo: Node2D in tabua.passageiros():
		if corpo.global_position.x >= area.position.x and corpo.global_position.x < area.end.x:
			total += PESO_CAIXA if corpo is Caixa else PESO_PATO
	return total


func _draw() -> void:
	var quadro := posmod(int(_descido / PX_POR_QUADRO_DA_ROLDANA), QUADROS_ROLDANA)
	for i in 2:
		var lugar := _lugar_do_prato(i, _descido).round()
		# um elo a mais, escondido atras do prato: ele e desenhado com a fracao de pixel e a corrente nao
		for y in range(int(-altura_roldanas), int(lugar.y) + 2, ELO_PASSO):
			_desenha_elo(Vector2(lugar.x, y))
		if Engine.is_editor_hint():
			Sprites.draw_art(self, _arte_do_prato(), lugar.x - _largura() * 0.5, lugar.y, 0, _quadros_do_prato())
	for x in range(int(minf(0.0, distancia)), int(maxf(0.0, distancia)), ELO_PASSO):
		_desenha_elo(Vector2(x, -altura_roldanas - 6.0))
	for x: float in [0.0, distancia]:
		Sprites.draw_art(self, "contrapeso_roldana", x - 8.0, -altura_roldanas - 8.0, quadro, QUADROS_ROLDANA)


func _desenha_elo(centro: Vector2) -> void:
	var de_lado := posmod(int(centro.x + centro.y) / ELO_PASSO, 2)
	Sprites.draw_art(self, "lustre_elo", centro.x - 2.0, centro.y - 2.0, de_lado, 2)
