class_name ApoioCapturas
extends RefCounted
## Apoio das capturas (tests/screenshots.gd): esperas, gravacao da imagem e atalhos para a cena.

const PASTA := "user://screenshots"

var arvore: SceneTree


func _init(arvore_do_jogo: SceneTree) -> void:
	arvore = arvore_do_jogo


## Quadros de desenho (telas, fades, cutscenes: andam no quadro de processo).
func frames(n: int) -> void:
	for i in n:
		await arvore.process_frame


## Quadros de fisica: para as esperas de jogabilidade (pato, chefes, vento, camera presa), que
## andam por quadro de fisica. Com a maquina ocupada um quadro de desenho pode ter 0 ou varios
## de fisica, e a captura sairia num momento diferente do pedido.
func quadros_fisica(n: int) -> void:
	for i in n:
		await arvore.physics_frame


func shot(file_name: String) -> void:
	await frames(3)
	await RenderingServer.frame_post_draw
	var img := arvore.root.get_texture().get_image()
	DirAccess.make_dir_recursive_absolute(PASTA)
	img.save_png("%s/%s.png" % [PASTA, file_name])
	print("captura: ", file_name, " ", img.get_size())


## Espera o no (chefe) chegar no estado s (ate 300 quadros de fisica). Se nao chegar, avisa no
## console: a captura seguinte vai mostrar outro momento.
func espera_estado(n: Node, s: String) -> void:
	for i in 300:
		if not is_instance_valid(n) or n.corpo.state == s:
			return
		await quadros_fisica(1)
	if is_instance_valid(n):
		print("AVISO: ", s, " nao chegou (", n.name, " ficou em ", n.corpo.state, ")")


## Tecla de verdade (evento), para quem le "just_pressed" (placas).
func tecla(key: Key, apertada: bool) -> void:
	var ev := InputEventKey.new()
	ev.physical_keycode = key
	ev.pressed = apertada
	Input.parse_input_event(ev)


func wait_ready() -> void:
	for i in 300:
		await frames(1)
		if not Game.estado.transitioning and (Game.estado.in_level or Game.sala.room == "menu"):
			return


func abrir_sala(sala: String) -> void:
	Game.estado.game_state = "playing"
	Game.room_goto(sala)
	await wait_ready()


func pato() -> Player:
	return arvore.get_first_node_in_group("player") as Player


## No da cena atual ("Itens/Saida").
func no(caminho: NodePath) -> Node:
	return arvore.current_scene.get_node(caminho)


## Para os nos do grupo e tira todos da vista: a captura mostra so o cenario.
func tirar_da_tela(grupo: String) -> void:
	for n in arvore.get_nodes_in_group(grupo):
		n.set_physics_process(false)
		n.position = Vector2(-500, -500)
