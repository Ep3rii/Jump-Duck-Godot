@tool
extends Node2D
## Checkpoint: ao passar por aqui, cair num perigo ou sair do mapa leva o pato de volta
## para este ponto (em vez do inicio da fase). Reinicia a cada tentativa da fase.
## A origem e o pe do mastro, no chao (o pato reaparece exatamente aqui).

const Sprites := preload("res://scripts/sprites.gd")


## checkpoint.png (tools/arte/revisao_06_mecanismos.py): 33 quadros de 14x28. 0 = apagado
## (bandeira vermelha murcha no pe do mastro), 1-16 = a bandeira sobe o mastro e vira verde
## (quadro escolhido por _raise), 17-32 = tremulando no alto (laco de 16 a CK_FPS). A arte antiga
## de 17 quadros (0 apagado, 1-16 tremulando) continua valendo.
const CK_QUADROS := 33
const CK_QUADROS_ANTIGO := 17
const CK_FPS := 14.0
const CK_SUBIDA := 1.5  # _raise por segundo (~0,67 s para a bandeira subir)
## O fim da subida (quadro 16) e igual ao quadro 17 + CK_EMENDA do tremular: o laco comeca no
## quadro seguinte a ele, sem salto de pose quando a bandeira chega ao alto.
const CK_EMENDA := 12

var active := false
var _time := 0.0
var _raise := 0.0  # 0 = bandeira embaixo (apagada) .. 1 = no alto (acesa)
var _t_alto := 0.0  # _time em que a bandeira chegou ao alto (inicio do tremular)


func _ready() -> void:
	add_to_group("checkpoint")


func get_mask() -> Rect2:
	return Rect2(roundf(position.x) - 6.0, roundf(position.y) - 24.0, 12.0, 24.0)


## Chamado pelo jogador ao encostar. Devolve true se acabou de ativar.
func activate() -> bool:
	if active:
		return false
	for other in get_tree().get_nodes_in_group("checkpoint"):
		if other != self:
			other.active = false
			other.queue_redraw()
	active = true
	Game.set_checkpoint(position)
	var Particulas := load("res://scripts/particulas.gd")
	Particulas.emit(get_tree(), "brilho", position + Vector2(4, -20), 8)
	queue_redraw()
	return true


func _process(delta: float) -> void:
	if Engine.is_editor_hint():
		return
	_time += delta
	var antes := _raise
	_raise = move_toward(_raise, 1.0 if active else 0.0, delta * CK_SUBIDA)
	if antes < 1.0 and _raise >= 1.0:
		_t_alto = _time
	queue_redraw()


func _draw() -> void:
	var n := roundi(Sprites.art("checkpoint").get_width() / 14.0)
	if n < CK_QUADROS:
		# arte antiga: apagado ou verde no alto, tremulando
		var q0 := 0 if _raise < 0.5 else 1 + int(_time * CK_FPS) % 16
		Sprites.draw_bicho(self, "checkpoint", q0, CK_QUADROS_ANTIGO, Vector2(4, 28))
		return
	var q := 0
	if _raise >= 1.0:
		q = 17 + (CK_EMENDA + 1 + int((_time - _t_alto) * CK_FPS)) % 16
	elif _raise > 0.0:
		# subindo (ou descendo, quando outro checkpoint acende): quadros 1-16 pela altura
		q = 1 + clampi(int(_raise * 16.0), 0, 15)
	Sprites.draw_bicho(self, "checkpoint", q, CK_QUADROS, Vector2(4, 28))
