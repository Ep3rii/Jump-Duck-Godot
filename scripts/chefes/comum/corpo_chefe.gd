class_name CorpoChefe
extends RefCounted
## Estado que os dois chefes (gaviao_chefe.gd, jacare_chefe.gd) dividem com os seus modulos: o
## estado da maquina, o contador do estado, o relogio da animacao e o lado para onde olha.
## CorpoGaviao e CorpoJacare estendem este (cada um e um corpo de chefe) com o que e so deles.
##
## A posicao e a vida sao as do proprio no do chefe (Enemy): guardar uma copia aqui obrigaria a
## sincronizar a cada mudanca de fora (a arena, os testes e o hit() do Enemy mexem nelas).

var state: String = "espera"
var timer: int = 0
var anim: float = 0.0
var dir: int = -1

var posicao: Vector2:
	get:
		return _no_do_chefe.position
	set(valor):
		_no_do_chefe.position = valor
var posicao_global: Vector2:
	get:
		return _no_do_chefe.global_position
var hp: int:
	get:
		return _no_do_chefe.hp
	set(valor):
		_no_do_chefe.hp = valor
var max_hp: int:
	get:
		return _no_do_chefe.max_hp
var derrotado: bool:
	get:
		return _no_do_chefe.derrotado

var _no_do_chefe: Enemy


## no_do_chefe: so a posicao, a vida (hp, max_hp) e derrotado sao usados.
func _init(no_do_chefe: Enemy) -> void:
	_no_do_chefe = no_do_chefe


## Um quadro de fisica: anima e, ja na luta, conta o tempo do estado.
func contar_quadro() -> void:
	anim += 1.0
	if state != "espera":
		timer -= 1
