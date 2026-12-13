class_name EsperaChefeTeste
extends RefCounted
## Esperas das lutas com chefe: o chefe chegar num estado e as falas que esperam o jogador.

var _comandos: ComandosTeste


func _init(comandos: ComandosTeste) -> void:
	_comandos = comandos


## Espera o chefe chegar num estado (ate n frames). Devolve se chegou.
func wait_boss(boss: Node2D, s: String, n: int = 600) -> bool:
	for i in n:
		if not is_instance_valid(boss) or boss.corpo.state == s:
			return is_instance_valid(boss)
		await _comandos.frames(1)
	return false


## Passa as falas que esperam o jogador (como quem aperta PULO duas vezes: completa e passa)
## ate cond() ou n quadros. Devolve se cond() ficou verdadeira.
func falas_ate(cond: Callable, n: int = 600) -> bool:
	for i in n:
		if cond.call():
			return true
		if Game.estado.dialogo_congelado:
			Game.legendas.avancar()
			Game.legendas.avancar()
		await _comandos.frames(1)
	return cond.call()
