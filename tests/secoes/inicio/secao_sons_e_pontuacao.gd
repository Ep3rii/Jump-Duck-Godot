class_name SecaoSonsEPontuacao
extends RefCounted
## Efeitos sintetizados, registro estruturado, pontuacao e o menu de uma instalacao nova.

const Sfx := preload("res://scripts/nucleo/sfx.gd")

var verifica: VerificacaoTeste


func _init(contexto: ContextoTeste) -> void:
	verifica = contexto.verifica


func rodar() -> void:
	_sons_sintetizados()
	_registro_e_pontuacao()
	_menu_sem_progresso()


func _sons_sintetizados() -> void:
	print("-- sons sintetizados")
	var all_sfx := true
	for s: String in ["jump", "flower", "stomp", "hurt", "death", "checkpoint", "life",
			"complete", "select", "confirm", "denied", "key", "unlock", "screech", "swoop", "wind", "crack", "fall"]:
		all_sfx = all_sfx and Sfx.get_stream(s).get_length() >= 0.03  # (o WAV importado pode vir comprimido)
	verifica.check(all_sfx, "todos os efeitos geram audio")
	verifica.check(AudioServer.get_bus_index("Music") >= 0 and AudioServer.get_bus_index("SFX") >= 0,
		"buses Music e SFX criados")


func _registro_e_pontuacao() -> void:
	print("-- registro estruturado e pontuacao (modulos de scripts/nucleo/game)")
	verifica.check(Registro.formatar("info", "fase_concluida", {"fase": "fase1"})
		== "[info] fase_concluida {\"fase\":\"fase1\"}" and Registro.formatar("aviso", "x", {}) == "[aviso] x",
		"registro: nivel, evento e campos em JSON numa linha")
	var rapida := Pontuacao.resultado_fase("f", 30.0, 3, 3)
	var media := Pontuacao.resultado_fase("f", 165.0, 0, 3)
	verifica.check(rapida["score"] == 100 and media["time_points"] == 25 and media["collectible_points"] == 0
		and Pontuacao.resultado_fase("f", 400.0, 1, 2)["score"] == 25,
		"pontuacao: 50 pelo tempo (cai de 30 s a 300 s) + 50 pelas flores")
	var alvo_fazenda: float = Pontuacao.TEMPOS_ALVO["tutorial"]
	verifica.check(Pontuacao.resultado_fase("tutorial", alvo_fazenda, 8, 8)["score"] == 100
		and Pontuacao.resultado_fase("tutorial", alvo_fazenda * 2.0, 0, 8)["time_points"] == 25
		and Pontuacao.resultado_fase("tutorial", alvo_fazenda * 3.0, 0, 8)["time_points"] == 0,
		"cada fase tem o seu tempo-alvo: pontos cheios ate ele, zero em 3x (fazenda %.0f s)" % alvo_fazenda)
	verifica.check(Pontuacao.resultado_fase("fase1", 309.0, 0, 8)["medalha"]
		and not Pontuacao.resultado_fase("fase1", 311.0, 8, 8)["medalha"]
		and not Pontuacao.resultado_fase("f", 1.0, 3, 3)["medalha"],
		"medalha de tempo: terminar ate o tempo-alvo (so nas fases do jogo)")
	var prog := ProgressoSalvo.new(ListaFases.new())
	for f: Dictionary in ListaFases.new().lista.slice(1):
		prog.penas[f["id"]] = true
	var sem_todas := prog.tem_chapeu(Chapeus.EXPLORADOR)
	prog.penas["tutorial"] = true
	verifica.check(not sem_todas and prog.tem_chapeu(Chapeus.EXPLORADOR), "o chapeu de explorador so vem com as penas douradas de todas as fases")
	var sem_alvo: Array = ListaFases.new().lista.filter(func(f): return not Pontuacao.TEMPOS_ALVO.has(f["id"]))
	verifica.check(sem_alvo.is_empty(), "todas as fases do jogo tem tempo-alvo (sem: %s)" % [sem_alvo])
	verifica.check(Pontuacao.total([rapida, media]) == 125 and Pontuacao.stars_for(90) == 3
		and Pontuacao.stars_for(89) == 2 and Pontuacao.stars_for(59) == 1,
		"pontuacao: total da partida e estrelas")


func _menu_sem_progresso() -> void:
	print("-- menu sem progresso")
	verifica.check(not Game.progresso.tem_progresso(), "save novo: sem progresso")
	var labels := Game.layout_menus.atual().map(func(r): return r["label"])
	verifica.check(labels == ["JOGAR", "OPÇÕES", "SAIR"],
		"instalacao nova: so JOGAR, OPÇÕES e SAIR (%s)" % [labels])
