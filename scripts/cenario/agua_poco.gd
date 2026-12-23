@tool
class_name AguaPoco
extends AguaFase
## A agua do Poco Alto (fase 9, proposta aprovada em 2026-12-22): um poco so, que enche por partes. Cada
## registro girado sobe a agua ate o nivel seguinte e ela nunca desce (decisao do dono): o que era sala
## seca vira mergulho. No ultimo nivel vem a cheia, que sobe logo atras do pato; alcancado, ele boia.
## O nivel anda em pixels: a base desce no chao (o terreno fica na frente) o que falta para um bloco
## inteiro. Origem = canto inferior esquerdo do poco, no piso do fundo.

const VELOCIDADE := 1.0  # px por quadro: o pato boiando acompanha
const VELOCIDADE_DA_CHEIA := 0.55  # um pouco menos que a subida de quem nao erra pulo
## Longe do pato a agua corre: a cheia comeca embaixo da tela e nao pode demorar a aparecer.
const VELOCIDADE_LONGE := 4.0
const LONGE := 176.0
const LINHAS_DE_FOLGA := 3  # a camera anda entre um redesenho e outro

## Altura da agua (blocos acima do piso) depois de cada registro.
@export var niveis := PackedInt32Array()
## Colunas (px) em que o pato reaparece boiando se o ponto de volta dele ficou debaixo d'agua.
@export var volta_entre := Vector2.ZERO

var _nivel := 0  # 0 = seco
var _altura := 0.0
var _base_y := 0.0
var _alcance: AlcanceDaAgua


func _ready() -> void:
	super()
	if Engine.is_editor_hint():
		return
	_base_y = position.y
	_alcance = AlcanceDaAgua.new(get_tree(), Game.partida, volta_entre)
	_aplica_altura()


## Um registro girou: a agua vai para o proximo nivel.
func set_active(on: bool) -> void:
	if not on or _nivel >= niveis.size():
		return
	_nivel += 1
	Game.audio.play_sfx("splash")


func parado() -> bool:
	return _altura >= _alvo()


## A agua do ultimo registro esta subindo.
func cheia_subindo() -> bool:
	return _nivel == niveis.size() and not parado()


func _alvo() -> float:
	return 0.0 if _nivel == 0 else niveis[_nivel - 1] * BLOCO


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing" or parado():
		return
	_altura = move_toward(_altura, _alvo(), _velocidade())
	_aplica_altura()
	_alcance.cobrir_ate(surface_y())


func _velocidade() -> float:
	var pato := get_tree().get_first_node_in_group("player") as Player
	if pato != null and surface_y() - pato.position.y > LONGE:
		return VELOCIDADE_LONGE
	return VELOCIDADE_DA_CHEIA if _nivel == niveis.size() else VELOCIDADE


func _aplica_altura() -> void:
	var altura := floorf(_altura)
	var blocos := ceili(altura / BLOCO)
	if blocos != tiles_h:
		tiles_h = blocos
	position.y = _base_y + blocos * BLOCO - altura
	visible = blocos > 0


## Cheio, o poco tem milhares de blocos de agua: so desenha as linhas que a tela mostra.
func _draw_fundo() -> void:
	if Engine.is_editor_hint():  # sem jogo rodando nao ha camera: mostra a agua inteira
		super()
		return
	var topo := surface_y()
	var primeira := floori((Game.sala.cam_pos.y - topo) / BLOCO) - LINHAS_DE_FOLGA
	var ultima := ceili((Game.sala.cam_pos.y + Game.sala.view_size.y - topo) / BLOCO) + LINHAS_DE_FOLGA
	FundoAgua.desenhar(_fundo, _estilo, _arte_nova, _tiles(), _time, Vector2i(maxi(primeira, 1), mini(ultima, tiles_h)))
