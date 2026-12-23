class_name SecaoPremios
extends RefCounted
## Premios e enfeites do pedido de 2026-12-21: chapeus por conquista, bichos do album, chave
## dourada no HUD e tremor da camera.

const SAVE_PREMIOS := "user://teste_premios.cfg"

var verifica: VerificacaoTeste


func _init(contexto: ContextoTeste) -> void:
	verifica = contexto.verifica


func rodar() -> void:
	_chapeus_por_conquista()
	_escolha_fica_no_save()
	_bichos_do_album()
	_chave_dourada_na_fase_da_saida()
	_tremor_da_camera()
	ArquivosTeste.apagar(SAVE_PREMIOS)


func _progresso_novo() -> ProgressoSalvo:
	var prog := ProgressoSalvo.new(ListaFases.new())
	prog.save_path = SAVE_PREMIOS
	return prog


func _resultado(id: String, segundos: float, flores: int, ileso: bool) -> Dictionary:
	var r := Pontuacao.resultado_fase(id, segundos, flores, 4)
	r["ileso"] = ileso
	return r


func _chapeus_por_conquista() -> void:
	print("-- premios: um chapeu por conquista")
	var fases := ListaFases.new().lista
	var perfeito := _progresso_novo()
	var avisos: Array[String] = []
	for f: Dictionary in fases:
		var r := _resultado(f["id"], 10.0, 4, true)
		perfeito.registrar_resultado(r)
		avisos.append(r["chapeu_novo"])
	verifica.check(perfeito.chapeus_ganhos() == [Chapeus.CORREDOR, Chapeus.CAVALEIRO, Chapeus.FLORES],
		"todas as medalhas, sem se machucar e com todas as flores: 3 chapeus (%s)" % [perfeito.chapeus_ganhos()])
	verifica.check(avisos.slice(0, -1).all(func(a: String) -> bool: return a.is_empty()) and not avisos[-1].is_empty(),
		"o resultado avisa o chapeu novo so na fase que completa a conquista")
	verifica.check(perfeito.chapeu_vestido() == avisos[-1], "o chapeu novo ja sai na cabeca do pato")
	var com_falhas := _progresso_novo()
	for f: Dictionary in fases:
		com_falhas.registrar_resultado(_resultado(f["id"], 999.0, 3, false))
	verifica.check(com_falhas.chapeus_ganhos().is_empty(), "sem as conquistas, nenhum chapeu")
	com_falhas.registrar_resultado(_resultado("fase1", 10.0, 4, true))
	com_falhas.registrar_resultado(_resultado("fase1", 999.0, 0, false))
	var reg: Dictionary = com_falhas.best["fase1"]
	verifica.check(reg["ileso"] and reg["medalha"] and reg["flores"] == 4, "conquista de uma fase nao se perde jogando pior depois")
	verifica.check(reg["time"] == 10.0, "e o tempo guardado e o melhor, nao o do recorde de pontos (%.0f s)" % reg["time"])
	com_falhas.registrar_resultado(_resultado("fase1", 8.0, 4, false))
	verifica.check(com_falhas.best["fase1"]["time"] == 8.0, "mais rapido com os mesmos pontos: o tempo melhora")
	var sem_arte := Chapeus.LISTA.filter(func(c: Dictionary) -> bool:
		return not ResourceLoader.exists("res://assets/sprites/arte/%s.png" % c["arte"]))
	verifica.check(sem_arte.is_empty(), "todo chapeu tem arte (sem: %s)" % [sem_arte])


func _escolha_fica_no_save() -> void:
	var prog := _progresso_novo()
	verifica.check(not prog.vestir_chapeu(Chapeus.EXPLORADOR) and prog.chapeu_vestido().is_empty(),
		"chapeu ainda nao ganho nao se veste")
	for f: Dictionary in ListaFases.new().lista:
		prog.registrar_pena(f["id"])
	prog.registrar_bicho("sapo")
	var lido := _progresso_novo()
	lido.carregar()
	verifica.check(lido.chapeu_vestido() == Chapeus.EXPLORADOR and lido.bichos.has("sapo"), "chapeu e bichos ficam no save")
	verifica.check(lido.vestir_chapeu("") and lido.chapeu_vestido().is_empty(), "da para tirar o chapeu")
	# save de antes do album: sem as chaves novas
	var cfg := ConfigFile.new()
	cfg.set_value(ProgressoSalvo.SECAO, "versao", ProgressoSalvo.SAVE_VERSAO)
	cfg.set_value(ProgressoSalvo.SECAO, "penas", prog.penas)
	cfg.save(SAVE_PREMIOS)
	var antigo := _progresso_novo()
	antigo.carregar()
	verifica.check(antigo.chapeu_vestido() == Chapeus.EXPLORADOR and antigo.bichos.is_empty(),
		"save antigo com todas as penas continua com o chapeu")


func _bichos_do_album() -> void:
	print("-- album: bichos encontrados")
	var ids: Array[String] = []
	for cena in ["raposa", "jacare", "gaviaozinho", "cobra", "corvo", "jacare_chefe", "gaviao_chefe", "animal"]:
		var no: Node = load("res://scenes/%s.tscn" % cena).instantiate()
		ids.append(BichosAlbum.id_do_no(no))
		no.free()
	verifica.check(not "" in ids and ids[-1] == "galinha", "inimigos, chefes e animais tem retrato no album (%s)" % [ids])
	verifica.check(BichosAlbum.retrato(3, true) == 3 and BichosAlbum.retrato(3, false) == BichosAlbum.QUADRO_DESCONHECIDO,
		"bicho ainda nao encontrado aparece como ?")
	var retratos: Texture2D = load("res://assets/sprites/arte/ui/album_bichos.png")
	verifica.check(BichosAlbum.QUADRO_DESCONHECIDO == BichosAlbum.IDS.size()
		and retratos.get_width() == 16 * (BichosAlbum.QUADRO_DESCONHECIDO + 1), "um retrato por bicho, mais o ?")
	_bicho_que_saiu_do_jogo()


## A aguia saiu do jogo (2026-12-22): quem ja a tinha encontrado nao pode ficar com "14 DE 13".
func _bicho_que_saiu_do_jogo() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value(ProgressoSalvo.SECAO, "versao", ProgressoSalvo.SAVE_VERSAO)
	cfg.set_value(ProgressoSalvo.SECAO, "bichos", {"sapo": true, "aguia": true})
	cfg.save(SAVE_PREMIOS)
	var lido := _progresso_novo()
	lido.carregar()
	verifica.check(lido.bichos.keys() == ["sapo"], "o album so conta bicho que existe no jogo (%s)" % [lido.bichos.keys()])


func _chave_dourada_na_fase_da_saida() -> void:
	print("-- chave dourada no HUD: na fase cuja saida ela libera")
	var fase_antes := Game.estado.current_level_name
	var chave_antes := Game.progresso.chave_rei
	var onde: Array[String] = []
	Game.progresso.chave_rei = true
	for f: Dictionary in ListaFases.new().lista:
		Game.estado.current_level_name = f["id"]
		if Game.ui.hud.chaves.mostra_chave_do_rei():
			onde.append(f["id"])
	verifica.check(onde == ["fase5"], "a chave dourada aparece na Sala do Trono, a da saida que ela libera (%s)" % [onde])
	Game.progresso.chave_rei = false
	Game.estado.current_level_name = "fase8"
	verifica.check(not Game.ui.hud.chaves.mostra_chave_do_rei(), "sem ter pego a chave, nada no HUD")
	Game.estado.current_level_name = fase_antes
	Game.progresso.chave_rei = chave_antes


func _tremor_da_camera() -> void:
	print("-- tremor da camera nas pancadas dos chefes")
	var tremor := TremorCamera.new()
	tremor.comecar(2.0, 12)
	var maior := 0.0
	var inteiros := true
	for i in 12:
		var d := tremor.passo()
		maior = maxf(maior, absf(d.x))
		inteiros = inteiros and d == d.round()
	verifica.check(maior == 2.0 and inteiros and not tremor.tremendo() and tremor.passo() == Vector2.ZERO,
		"treme no maximo 2 px, em pixels inteiros, e para sozinho")
	tremor.permitido = func() -> bool: return false
	tremor.comecar(2.0, 12)
	verifica.check(not tremor.tremendo(), "desligado nas opcoes, nao treme")
	var ligado := Game.config.tremor_camera
	Game.config.ajustar(Configuracoes.LINHA_TREMOR, 1)
	Game.sala.tremor.comecar(2.0, 12)
	verifica.check(Game.config.tremor_camera != ligado and Game.sala.tremor.tremendo() == Game.config.tremor_camera,
		"a opcao TREMOR vale para a camera do jogo")
	Game.config.tremor_camera = ligado
	Game.config.salvar()
	Game.sala.tremor.parar()
