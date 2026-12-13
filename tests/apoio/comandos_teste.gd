class_name ComandosTeste
extends RefCounted
## Entrada simulada e espera de quadros: teclas apertadas, seguradas e sequencias de jogo.
## Recebe a SceneTree para esperar os quadros de fisica e de processo.

var _arvore: SceneTree


func _init(arvore: SceneTree) -> void:
	_arvore = arvore


func frames(n: int) -> void:
	for i in n:
		await _arvore.physics_frame


## Aperta e solta uma tecla. Input.parse_input_event so entrega o evento no proximo quadro de
## PROCESSO (ver tecla_debug): espera um quadro de processo e um de fisica depois de cada evento,
## para a tecla (e a soltura) ja terem chegado quando a funcao volta.
func press_key(key: Key) -> void:
	key_event(key, true)
	await _arvore.process_frame
	await frames(1)
	key_event(key, false)
	await _arvore.process_frame
	await frames(1)


## Tecla de debug (Game._input). Input.parse_input_event so entrega o evento no proximo quadro
## de PROCESSO, e logo depois de carregar uma fase (ou com a maquina ocupada) o Godot roda
## varios quadros de fisica num quadro de processo so: esperar 1 quadro de fisica (press_key)
## nao garante que a tecla ja chegou. Aqui espera os quadros de processo.
func tecla_debug(key: Key) -> void:
	key_event(key, true)
	await _arvore.process_frame
	await _arvore.process_frame
	key_event(key, false)
	await _arvore.process_frame
	await _arvore.process_frame


## Segura uma tecla por n frames.
func hold(key: Key, n: int) -> void:
	key_event(key, true)
	await frames(n)
	key_event(key, false)
	await _arvore.process_frame  # a soltura chega no quadro de processo
	await frames(1)


func key_event(key: Key, pressed: bool) -> void:
	var ev := InputEventKey.new()
	ev.physical_keycode = key
	ev.pressed = pressed
	Input.parse_input_event(ev)


## Joga n frames segurando 'hold_keys' e dando toques em 'taps' ({frame: tecla}).
func play(n: int, hold_keys: Array = [], taps: Dictionary = {}) -> void:
	for k in hold_keys:
		key_event(k, true)
	for i in n:
		if taps.has(i):
			key_event(taps[i], true)
		await frames(1)
		if taps.has(i):
			key_event(taps[i], false)
	for k in hold_keys:
		key_event(k, false)
	await _arvore.process_frame  # a soltura chega no quadro de processo
	await frames(2)


## Corre para a direita dando pulo duplo (2 toques de ESPACO).
func double_jump_right(n: int = 70) -> void:
	await play(n, [KEY_RIGHT], {2: KEY_SPACE, 18: KEY_SPACE})
