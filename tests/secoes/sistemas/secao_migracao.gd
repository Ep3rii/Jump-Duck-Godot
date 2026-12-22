class_name SecaoMigracao
extends RefCounted
## Save de versao antiga: os recordes das fases refeitas depois dela somem, os outros ficam.

var verifica: VerificacaoTeste


func _init(contexto: ContextoTeste) -> void:
	verifica = contexto.verifica


func rodar() -> void:
	_recordes_das_fases_refeitas()


func _recordes_das_fases_refeitas() -> void:
	print("-- save antigo: recordes das fases refeitas")
	var rec := {"score": 80, "stars": 2, "time": 50.0}
	# versao 19 refez o vento forte (fase7); a 18 alongou o caminho (fase1); a 17 alongou o brejo (fase2); a 16 alongou o jacare (fase3); a 15 alongou o corredor do rei (fase4); a 14 alongou a sala do trono (fase5); a 13 refez a escadaria (fase6); a 12 refez a sala do trono (fase5); a 11 o corredor do rei (fase4); a 10 o caminho ate o jacare (fase3); a 9 refez o brejo (fase2); a 8 refez o
	# caminho (fase1); a 7 encurtou a fazenda (tutorial); a 6 refez o jacare (fase3), o poco (fase8) e o topo; a 5 refez
	# tudo menos o brejo (fase2); a 4 ja tinha refeito o brejo
	for caso in [[18, ["tutorial", "fase1", "fase2", "fase3", "fase4", "fase5", "fase6", "fase_final"], ["fase7"]],
			[17, ["tutorial", "fase2", "fase3", "fase4", "fase5", "fase6", "fase_final"], ["fase1", "fase7"]],
			[16, ["tutorial", "fase3", "fase4", "fase5", "fase6", "fase_final"], ["fase1", "fase2", "fase7"]],
			[15, ["tutorial", "fase4", "fase5", "fase6", "fase_final"], ["fase1", "fase2", "fase3", "fase7"]],
			[14, ["tutorial", "fase5", "fase6", "fase_final"], ["fase1", "fase2", "fase3", "fase4", "fase7"]],
			[13, ["tutorial", "fase6", "fase_final"], ["fase1", "fase2", "fase3", "fase4", "fase5", "fase7"]],
			[12, ["tutorial", "fase_final"], ["fase1", "fase2", "fase3", "fase4", "fase5", "fase6", "fase7"]],
			[11, ["tutorial", "fase_final"], ["fase1", "fase2", "fase3", "fase4", "fase5", "fase7"]],
			[10, ["tutorial", "fase_final"], ["fase1", "fase2", "fase3", "fase4", "fase5", "fase7"]],
			[9, ["tutorial", "fase_final"], ["fase1", "fase2", "fase3", "fase4", "fase5", "fase7"]],
			[8, ["tutorial", "fase_final"], ["fase1", "fase2", "fase4", "fase5", "fase7"]],
			[7, ["tutorial", "fase_final"], ["fase1", "fase2", "fase4", "fase5", "fase7"]],
			[6, ["fase_final"], ["tutorial", "fase1", "fase2", "fase4", "fase5", "fase7"]],
			[5, [], ["fase1", "fase2", "fase4", "fase5", "fase6", "fase7", "fase_final"]],
			[4, [], ["fase1", "fase2", "fase4", "fase5", "fase6", "fase7", "fase_final"]],
			[3, [], ["fase1", "fase2", "fase4", "fase5", "fase6", "fase7", "fase_final"]],
			[1, [], ["fase1", "fase2", "fase4", "fase5", "fase_final", "fase6", "fase7"]]]:
		var cfg := ConfigFile.new()
		cfg.set_value("progress", "versao", caso[0])
		cfg.set_value("progress", "unlocked", 9)
		cfg.set_value("progress", "best", {"tutorial": rec, "fase1": rec, "fase2": rec, "fase3": rec, "fase4": rec, "fase5": rec,
			"fase6": rec, "fase7": rec, "fase_final": rec})
		cfg.save(Game.progresso.save_path)
		Game.progresso.best = {}
		Game.progresso.carregar()
		var ficou: bool = (caso[1] as Array).all(func(id): return Game.progresso.best.has(id))
		var saiu: bool = (caso[2] as Array).all(func(id): return not Game.progresso.best.has(id))
		var lido := ConfigFile.new()
		lido.load(Game.progresso.save_path)
		verifica.check(ficou and saiu and int(lido.get_value("progress", "versao", 0)) == ProgressoSalvo.SAVE_VERSAO,
			"save versao %d: ficam %s, saem %s (%s)" % [caso[0], caso[1], caso[2], Game.progresso.best.keys()])
	ArquivosTeste.apagar(ArquivosTeste.TEST_SAVE)
	Game.progresso.best = {}
	Game.progresso.carregar()
