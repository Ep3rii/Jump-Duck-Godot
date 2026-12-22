@tool
class_name BaldesBica
extends Contrapeso
## Dois baldes na mesma corrente (O Poco Alto, fase 9): a bica enche o do alto, ele pesa, desce e ergue o
## outro com o pato em cima. Embaixo ele se esvazia e tudo volta ao comeco. E um contrapeso em que quem
## pesa e a agua: o pato nao muda nada.
## O primeiro prato e o balde da bica (origem, no alto); o segundo e o do pato ('distancia', embaixo).
## Arte: balde.png, bica.png e jorro.png (tools/arte/revisao_58_poco.py).

const LARGURA_DO_BALDE := 32.0
const QUADROS_ENCHENDO := 90
const QUADROS_DO_BALDE := 16
const JORRO_FPS := 16.0
const JORRO_LARGURA := 8.0
const JORRO_ALTURA := 16.0

var superficie := INF  # da agua do poco: o jorro acaba nela (AlcanceDaAgua)
var _agua := 0  # de 0 a QUADROS_ENCHENDO
var _cheio := false
var _tempo := 0.0


func _ready() -> void:
	super()
	add_to_group("bica")
	add_to_group("na_frente_da_parede")


## O jorro inteiro e o balde da bica, do alto ate onde ele desce (LugaresTorre).
func caixa_na_frente() -> Rect2:
	var canto := global_position - Vector2(LARGURA_DO_BALDE * 0.5, altura_roldanas)
	return Rect2(canto, Vector2(LARGURA_DO_BALDE, altura_roldanas + curso))


func _physics_process(delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	_passo_da_agua()
	super(delta)


func _process(delta: float) -> void:
	_tempo += delta
	queue_redraw()


## Enche so no alto e esvazia so embaixo: os dois descansos dao tempo de subir no balde e de sair dele.
func _passo_da_agua() -> void:
	if not _cheio and _descido == 0.0:
		_agua += 1
		_cheio = _agua >= QUADROS_ENCHENDO
	elif _cheio and _descido >= curso:
		_agua -= 1
		_cheio = _agua > 0
	prato(0).mostrar_quadro(_agua * (QUADROS_DO_BALDE - 1) / QUADROS_ENCHENDO)


func _alvo() -> float:
	return curso if _cheio else 0.0


func _largura() -> float:
	return LARGURA_DO_BALDE


func _arte_do_prato() -> String:
	return "balde"


func _quadros_do_prato() -> int:
	return QUADROS_DO_BALDE


func _draw() -> void:
	super()
	var quadro := posmod(int(_tempo * JORRO_FPS), 16)
	var fora := -signf(distancia) * JORRO_LARGURA  # a corrente desce pelo meio do balde
	var y := -altura_roldanas + JORRO_ALTURA
	while y < minf(_descido, superficie - global_position.y):
		Sprites.draw_art(self, "jorro", fora - JORRO_LARGURA * 0.5, y, quadro, 16)
		y += JORRO_ALTURA
	Sprites.draw_art(self, "bica", fora - 8.0, -altura_roldanas + 2.0)
