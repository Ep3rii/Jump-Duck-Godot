@tool
class_name PortaoDeFerro
extends Node2D
## Portao de ferro do alto do poco (fim da fase 9, fase8.tscn; pedidos do dono de 2026-12-22): visto de
## perfil, como a grade levadica, porque o pato anda de lado. A torre de pedra desce do teto e guarda a
## grade, que fecha a passagem embaixo dela, presa por correntes e um cadeado grande. Abre como as portas
## trancadas (porta.gd): o pato encosta com uma chave no bolso (chave.gd) e a gasta. O cadeado gira, cai,
## e so entao a grade sobe, devagar porque pesa; ela so deixa passar erguida. Aberto, fica aberto.
## Quem segura o pato no alto sao os blocos da fase atras da torre; aqui so a grade e solida.
## Origem no canto inferior esquerdo, como a porta. Arte: portao_ferro*.png (tools/arte/revisao_60_portao.py).

const Particulas := preload("res://scripts/cenario/particulas.gd")

enum Estado { TRANCADO, SOLTANDO_CADEADO, SUBINDO, ABERTO }

const PASSAGEM := Vector2(48.0, 64.0)
const GRADE := Rect2(16.0, -64.0, 16.0, 64.0)
const QUADROS := 16
const CADEADO := Vector2(24.0, -34.0)  # meio do corpo do cadeado preso
const CADEADO_PASSO := 0.4
const CADEADO_ESTALA := 4  # quadros da tira em que o arco abre e em que ele bate no chao
const CADEADO_CAI := 12
const GRADE_PASSO := 0.25
const POEIRAS := 5

var estado := Estado.TRANCADO
var _quadro := 0.0  # da tira que esta andando: o cadeado e, depois, a grade
var _encostado := false  # sem chave: o som de negado toca uma vez por encosto

@onready var _passagem: Sprite2D = $Passagem
@onready var _torre: Sprite2D = $Torre
@onready var _cadeado: Sprite2D = $Cadeado


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	add_to_group("porta")
	add_to_group("portao_de_ferro")
	add_to_group("solid")
	add_to_group("luz")


func get_rect() -> Rect2:
	return Rect2(global_position + GRADE.position, GRADE.size)


## O cadeado de ouro brilha na penumbra ate cair.
func luzes() -> Array:
	if estado != Estado.TRANCADO:
		return []
	return [[global_position + CADEADO, 34.0, Color(1.0, 0.9, 0.6), 0.6]]


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	match estado:
		Estado.TRANCADO:
			_confere_pato(get_tree().get_first_node_in_group("player") as Player)
		Estado.SOLTANDO_CADEADO:
			_passo_do_cadeado()
		Estado.SUBINDO:
			_passo_da_grade()


func _confere_pato(pato: Player) -> void:
	var encosta := pato != null and pato.corpo.player_state != "dead" \
		and pato.get_mask().grow_individual(1, 0, 1, 0).intersects(get_rect())
	if encosta and Game.partida.keys > 0:
		Game.partida.keys -= 1
		Game.audio.play_sfx("unlock")
		_muda_para(Estado.SOLTANDO_CADEADO)
	elif encosta and not _encostado:
		Game.audio.play_sfx("denied")
	_encostado = encosta


func _passo_do_cadeado() -> void:
	var antes := int(_quadro)
	_quadro += CADEADO_PASSO
	_cadeado.frame = mini(int(_quadro), QUADROS - 1)
	if antes < CADEADO_ESTALA and int(_quadro) >= CADEADO_ESTALA:
		Particulas.emit(get_tree(), "brilho", global_position + CADEADO, 14)
	if antes < CADEADO_CAI and int(_quadro) >= CADEADO_CAI:
		Game.audio.play_sfx("thud")
	if _quadro >= QUADROS:
		Game.audio.play_sfx("door")
		_cadeado.hide()
		_levanta_poeira()
		_muda_para(Estado.SUBINDO)


func _passo_da_grade() -> void:
	_quadro = minf(_quadro + GRADE_PASSO, QUADROS - 1.0)
	_passagem.frame = int(_quadro)
	_torre.frame = int(_quadro)
	if _quadro < QUADROS - 1.0:
		return
	Game.audio.play_sfx("thud")
	remove_from_group("solid")
	_muda_para(Estado.ABERTO)


func _muda_para(novo: Estado) -> void:
	estado = novo
	_quadro = 0.0


func _levanta_poeira() -> void:
	for i in POEIRAS:
		var x := PASSAGEM.x * (i + 1.0) / (POEIRAS + 1.0)
		Particulas.emit(get_tree(), "poeira", global_position + Vector2(x, -2.0), 3)
