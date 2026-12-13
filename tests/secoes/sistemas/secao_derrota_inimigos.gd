class_name SecaoDerrotaInimigos
extends RefCounted
## Inimigos com a arte nova: derrotados, saem do grupo "enemy" e continuam na tela tocando os
## 16 quadros de derrota (so somem no fim). Roda na sala que estiver aberta (uma fase).

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos


func rodar() -> void:
	await _derrota_com_animacao()
	await _bote_da_cobra()
	await _rasante_do_corvo()


func _derrota_com_animacao() -> void:
	print("-- derrota dos inimigos (16 quadros pintados antes de sumir)")
	for nome: String in ["raposa", "jacare", "gaviaozinho", "aguia", "cobra", "corvo"]:
		var e: Node2D = load("res://scenes/%s.tscn" % nome).instantiate()
		e.position = Vector2(300, 200)
		arvore.current_scene.add_child(e)
		verifica.check(e.derrota_inicio() >= 0, "%s: a tira tem o bloco de derrota" % nome)
		e.defeat()  # (no mesmo quadro do add_child: a fisica do inimigo nem chega a rodar)
		verifica.check(e.derrotado and not e.is_in_group("enemy"), "%s derrotado sai do grupo enemy" % nome)
		await comandos.frames(1)
		verifica.check(is_instance_valid(e) and not e.is_queued_for_deletion(),
			"%s continua na tela no quadro seguinte (tocando a derrota)" % nome)
		if is_instance_valid(e):
			e.queue_free()
	await comandos.frames(1)


## Cobra (ideias extras de 2026-12-13): com o pato logo a frente, da o bote e a mascara avanca.
func _bote_da_cobra() -> void:
	var p := arvore.get_first_node_in_group("player") as Node2D
	var c: Node2D = load("res://scenes/cobra.tscn").instantiate()
	c.olha_esquerda = false
	c.position = p.position + Vector2(-30, 0)
	arvore.current_scene.add_child(c)
	var largura0: float = c.get_mask().size.x
	var maior := largura0
	for i in 40:
		await comandos.frames(1)
		maior = maxf(maior, c.get_mask().size.x)
	verifica.check(maior > largura0 + 8.0, "cobra: com o pato a frente ela da o bote (mascara %.0f -> %.0f)" % [largura0, maior])
	c.queue_free()


## Corvo: com o pato abaixo e a frente, desce num rasante em U e volta a voar.
func _rasante_do_corvo() -> void:
	var p := arvore.get_first_node_in_group("player") as Node2D
	var c: Node2D = load("res://scenes/corvo.tscn").instantiate()
	c.dir = 1  # voando para o lado do pato
	c.position = p.position + Vector2(-80, -60)  # (anda ~36 px na espera inicial e ainda fica antes do pato)
	arvore.current_scene.add_child(c)
	await comandos.frames(70)
	var y_min: float = c.position.y
	var desceu := false
	for i in 90:
		await comandos.frames(1)
		desceu = desceu or c.position.y > y_min + 30.0
	verifica.check(desceu and c.estado == "voo", "corvo: rasante ate perto do pato e volta a voar (%s)" % c.estado)
	c.queue_free()
