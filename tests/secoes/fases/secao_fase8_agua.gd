class_name SecaoFase8Agua
extends RefCounted
## Os mecanismos do Poco Alto (fase 9): o registro que sobe a agua, o que ela encontra no caminho, a caixa
## que boia, os bolsoes de ar, os baldes da bica, a roda d'agua e a cheia.

const BLOCO := 16.0
const PERTO := 2.0

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var _agua: AguaPoco


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar() -> void:
	_agua = mundo.node("Agua/AguaDoPoco")
	await _baldes()
	await _roda()
	await _registro_sobe_a_agua()
	await _caixas()
	await _bolsao()
	await _tuneis()
	await _cheia()


func _baldes() -> void:
	print("-- os baldes da bica")
	var p := mundo.player()
	var baldes: BaldesBica = mundo.node("Mecanicas/Baldes1")
	await _espera(func(): return baldes._descido == 0.0 and not baldes._cheio, 700)
	mundo.reset_player(baldes.prato(1).global_position)
	await comandos.frames(10)
	verifica.check(absf(p.position.y - 129.0 * BLOCO) < PERTO, "com o balde da bica vazio, o do pato espera embaixo")
	await _espera(func(): return baldes.erguido(), 500)
	verifica.check(absf(p.position.y - 119.0 * BLOCO) < PERTO, "cheio, ele desce e o outro ergue o pato 10 blocos (y=%.0f)" % p.position.y)
	await _espera(func(): return baldes._descido < baldes.curso, 200)
	verifica.check(baldes._agua == 0, "embaixo ele se esvazia e so entao volta")


func _roda() -> void:
	print("-- a roda d'agua")
	var roda: RodaDagua = mundo.node("Mecanicas/RodaDagua")
	var antes := roda.estrado(0).position
	await comandos.frames(40)
	verifica.check(not roda.bica_aberta and roda.estrado(0).position == antes, "sem a bica a roda fica parada")
	mundo.reset_player(Vector2(136, 103 * BLOCO))
	await comandos.frames(40)
	verifica.check(roda.bica_aberta and roda.estrado(0).position != antes, "o registro abre a bica e ela gira")


func _registro_sobe_a_agua() -> void:
	print("-- o primeiro registro: o fundo seco vira poco")
	var p := mundo.player()
	var ave := _ave_no_fundo()
	verifica.check(_agua.tiles_h == 0 and _agua.parado() and ave != null, "o poco comeca seco")
	Game.partida.set_checkpoint(Vector2(760, 178 * BLOCO))
	mundo.reset_player(Vector2(872, 178 * BLOCO))
	await comandos.frames(5)
	verifica.check(not _agua.parado(), "encostar no registro solta a agua")
	mundo.reset_player(Vector2(616, 170 * BLOCO))
	await _espera(func(): return _agua.parado(), 700)
	await comandos.frames(30)
	verifica.check(_agua.surface_y() == 152.0 * BLOCO and p.corpo.swim == "surface" and absf(p.position.y - _agua.surface_y() - NadoPato.FLOAT_DEPTH) < PERTO,
		"ela para no nivel das galerias e o pato sobe boiando (agua %.0f, pato %.0f)" % [_agua.surface_y(), p.position.y])
	verifica.check(_ave_no_fundo() == null, "as aves do fundo foram embora")
	verifica.check(_tochas_acesas_no_fundo() == 0, "e as tochas cobertas apagaram")
	verifica.check(absf(Game.partida.checkpoint_pos.y - _agua.surface_y()) <= NadoPato.FLOAT_DEPTH, "o ponto de volta subiu com a agua (%s)" % Game.partida.checkpoint_pos)
	mundo.reset_player(Vector2(872, 178 * BLOCO))
	await comandos.frames(10)
	verifica.check(_agua.parado(), "o mesmo registro nao sobe a agua duas vezes")


func _ave_no_fundo() -> Node2D:
	for ave: Node2D in arvore.get_nodes_in_group("ave"):
		if ave.position.y > 153.0 * BLOCO and not ave.is_queued_for_deletion():
			return ave
	return null


func _tochas_acesas_no_fundo() -> int:
	return arvore.get_nodes_in_group("luz").filter(func(luz: Node) -> bool:
		return luz is Decoracao and (luz as Decoracao).global_position.y > 153.0 * BLOCO).size()


func _caixas() -> void:
	print("-- as caixas sobem na coluna em que ficaram")
	var livre: Caixa = mundo.node("Itens/CaixaDoPoco1")
	var presa: Caixa = mundo.node("Itens/CaixaDoPoco2")
	mundo.reset_player(Vector2(480, 152 * BLOCO))
	await comandos.frames(430)
	verifica.check(absf(livre.position.y - _agua.surface_y() - BoiaCaixa.FUNDO_NA_AGUA) < PERTO, "com o caminho livre ela chega a tona (y=%.0f)" % livre.position.y)
	verifica.check(presa.position.y == 171.0 * BLOCO, "debaixo de uma laje ela para encostada nela (y=%.0f)" % presa.position.y)


func _bolsao() -> void:
	print("-- o bolsao de ar")
	var p := mundo.player()
	var bolsao: BolsaoDeAr = mundo.node("Mecanicas/Bolsao1")
	verifica.check(bolsao.visible, "a agua prendeu ar no nicho do teto")
	mundo.reset_player(bolsao.position + Vector2(24, 60))
	p.corpo.swim = "dive"
	p.corpo.air = 90
	await comandos.frames(150)
	verifica.check(p.corpo.swim == "dive" and p.corpo.air > 250, "quem mergulha e sobe ali recupera o folego (%d)" % p.corpo.air)


func _tuneis() -> void:
	print("-- a alavanca abre o tunel do segundo registro")
	var grade := mundo.node("Mecanicas/GradeDoTunel")
	verifica.check(not grade.is_open, "a grade comeca fechada")
	mundo.reset_player(Vector2(920, 150 * BLOCO))
	await comandos.frames(10)
	verifica.check(grade.is_open, "a alavanca do outro lado abre a grade")
	mundo.reset_player(Vector2(200, 150 * BLOCO))
	await comandos.frames(10)
	verifica.check(mundo.node("Mecanicas/GradeDaSala").is_open and not _agua.parado(), "o segundo registro abre a sala e a agua volta a subir")
	mundo.reset_player(Vector2(400, 145 * BLOCO))
	await _espera(func(): return _agua.surface_y() < 139.0 * BLOCO, 500)
	verifica.check(mundo.player().corpo.swim == "dive" and mundo.player().corpo.air < CorpoPato.AIR_MAX,
		"preso debaixo da trave o pato fica mergulhado e gasta folego (%s, %d)" % [mundo.player().corpo.swim, mundo.player().corpo.air])
	mundo.reset_player(Vector2(560, 140 * BLOCO))
	await _espera(func(): return _agua.parado(), 500)
	verifica.check(_agua.surface_y() == 131.0 * BLOCO, "ela para embaixo dos baldes (%.0f)" % _agua.surface_y())


func _cheia() -> void:
	print("-- a cheia")
	var p := mundo.player()
	mundo.reset_player(Vector2(104, 86 * BLOCO))
	await comandos.frames(5)
	verifica.check(_agua.cheia_subindo(), "o ultimo registro solta a cheia")
	mundo.reset_player(Vector2(340, 83 * BLOCO))
	await comandos.frames(200)
	var perto := _agua.surface_y()
	verifica.check(perto - p.position.y < AguaPoco.LONGE + BLOCO, "ela corre ate aparecer embaixo do pato (%.0f px)" % (perto - p.position.y))
	await comandos.frames(60)
	var subiu := perto - _agua.surface_y()
	verifica.check(subiu > 25.0 and subiu < 40.0, "e dali sobe devagar atras dele (%.0f px em 1 s)" % subiu)
	mundo.reset_player(Vector2(340, 83 * BLOCO))
	await _espera(func(): return p.corpo.swim == "surface", 500)
	verifica.check(p.corpo.player_state == "alive" and Game.partida.player_lives == Game.partida.max_lives, "alcancado, ele boia e nao perde coracao")
	verifica.check(arvore.get_nodes_in_group("bica").size() == 4 and arvore.get_nodes_in_group("bica").all(func(bica: Node) -> bool:
		return bica.superficie == _agua.surface_y()), "e o jorro das bicas acaba na superficie")
	mundo.reset_player(Vector2(280, 12 * BLOCO))


func _espera(pronto: Callable, limite: int) -> void:
	for i in limite:
		if pronto.call():
			return
		await comandos.frames(1)
	verifica.check(false, "tempo esgotado esperando a agua (%d quadros)" % limite)
