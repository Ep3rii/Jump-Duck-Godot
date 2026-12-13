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


func _derrota_com_animacao() -> void:
	print("-- derrota dos inimigos (16 quadros pintados antes de sumir)")
	for nome: String in ["raposa", "jacare", "gaviaozinho", "aguia"]:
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
