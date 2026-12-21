class_name SecaoSom
extends RefCounted
## Som (pedido 2026-12-21): passos por tipo de chao, vozes dos chefes, musica da luta em camadas,
## variacoes da torre, sons do menu e o som abafado do mergulho. Confere o que toca e quando; o
## timbre so se julga ouvindo.

const Sfx := preload("res://scripts/nucleo/sfx.gd")
## Fase -> o chao em que o pato comeca.
const CHAO_DA_FASE := {"tutorial": "grama", "fase3": "lama", "fase5": "tapete", "fase7": "pedra"}
const QUADROS_CORRENDO := 45

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var _ouvidos: Array[String] = []


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar() -> void:
	_arquivos_gravados()
	_fase_direto_pelo_editor()
	_camadas_da_luta()
	_abafador()
	await _sons_do_menu()
	await _passos_no_chao_da_fase()
	await _mergulho_abafa()
	await _vozes_do_jacare()
	await _vozes_do_rei()
	Game.go_to_menu()
	await mundo.wait_room("menu")


func _arquivos_gravados() -> void:
	print("-- som: arquivos novos")
	var sem_arquivo := Sfx.SO_GRAVADOS.filter(func(nome): return not ResourceLoader.exists(Sfx.caminho_do_efeito(nome)))
	verifica.check(sem_arquivo.is_empty(), "sons so gravados tem WAV (sem: %s)" % [sem_arquivo])
	var sem_nome := []
	for chao in SomPassos.CHAOS:
		for i in SomPassos.VARIACOES:
			if not SomPassos.nome_do_som(chao, i) in Sfx.SO_GRAVADOS:
				sem_nome.append(chao)
	verifica.check(sem_nome.is_empty(), "todo chao tem os seus dois passos (sem: %s)" % [sem_nome])
	var trilhas: Array = ["fase4", "fase5", "fase6", "fase7"].map(func(f): return ListaFases.MUSICAS[f])
	verifica.check(trilhas == ["torre_calma", "torre", "torre_tensa", "torre_tensa"]
		and trilhas.all(func(t): return ResourceLoader.exists(AudioJogo.caminho_da_musica(t))),
		"torre: calma no corredor, tensa na escadaria e no vento (%s)" % [trilhas])


## F6 no editor: o pato nasce antes do _ready dos autoloads e ja pede estes modulos.
func _fase_direto_pelo_editor() -> void:
	var audio := AudioJogo.new()
	verifica.check(audio.passos != null and audio.agua != null and audio.luta != null,
		"o som dos passos existe antes do _ready (rodar a fase com F6)")
	audio.free()


func _camadas_da_luta() -> void:
	print("-- som: musica da luta em camadas")
	var duracoes := CamadasLuta.TRILHAS.map(func(t): return load(AudioJogo.caminho_da_musica(t)).get_length())
	verifica.check(absf(duracoes[0] - duracoes[1]) < 0.01 and absf(duracoes[0] - duracoes[2]) < 0.01,
		"as tres camadas tem a mesma duracao (%s)" % [duracoes])
	var niveis := [5, 4, 3, 2, 1].map(func(hp): return CamadasLuta.nivel_da_vida(hp, 5))
	verifica.check(niveis == [1, 1, 2, 2, 3], "jacare: o nivel acompanha as fases de vida (%s)" % [niveis])
	Game.audio.tocar_musica("chefe")
	var luta := Game.audio.luta
	verifica.check(luta.volume_da_camada(0) == 1.0 and luta.volume_da_camada(1) == 0.0, "a luta comeca so com a base")
	luta.mudar_nivel(3)
	luta.passo(CamadasLuta.ENTRADA_S * 0.5)
	var no_meio := luta.volume_da_camada(1)
	luta.passo(CamadasLuta.ENTRADA_S)
	verifica.check(no_meio > 0.3 and no_meio < 0.7 and luta.volume_da_camada(2) == 1.0,
		"as camadas entram aos poucos (no meio %.2f)" % no_meio)
	Game.audio.tocar_musica("menu")
	verifica.check(AudioServer.get_bus_effect(0, 0) is AudioEffectHardLimiter, "limitador no Master: musica cheia e rugido nao estouram")


func _abafador() -> void:
	print("-- som: filtro do mergulho")
	var agua := Game.audio.agua
	agua.abafar(true)
	agua.passo(AbafadorAgua.TROCA_S * 2.0)
	var barramento := AudioServer.get_bus_index("Music")
	verifica.check(absf(agua.corte() - AbafadorAgua.CORTE_FECHADO) < 1.0
		and AudioServer.is_bus_effect_enabled(barramento, 0), "mergulhado: passa-baixa em %.0f Hz" % agua.corte())
	verifica.check(AudioServer.get_bus_effect_count(AudioServer.get_bus_index("Menu")) == 0, "os sons do menu nao abafam")
	agua.abafar(false, true)
	verifica.check(not AudioServer.is_bus_effect_enabled(barramento, 0), "fora d'agua o filtro fica desligado")


func _sons_do_menu() -> void:
	print("-- som: menu")
	Game.go_to_menu()
	await mundo.wait_room("menu")
	Game.acoes_menu.executar("OPÇÕES")
	Game.acoes_menu.escolher({"label": "VOLTAR"})
	verifica.check(_som_do_menu() == "back", "VOLTAR tem som proprio (%s)" % _som_do_menu())
	Game.acoes_menu.escolher({"label": "OPÇÕES"})
	verifica.check(_som_do_menu() == "confirm", "entrar numa tela toca o de confirmar (%s)" % _som_do_menu())
	Game.acoes_menu.voltar_pela_tecla()
	verifica.check(_som_do_menu() == "back", "ESC toca o de voltar (%s)" % _som_do_menu())


func _som_do_menu() -> String:
	return Game.audio._menu.stream.resource_path.get_file().get_basename()


func _abrir_fase(id: String) -> void:
	Game.estado.game_state = "playing"
	Game.room_goto(id)
	await mundo.wait_level()
	mundo.parar_inimigos()


func _passos_no_chao_da_fase() -> void:
	print("-- som: passos por tipo de chao")
	for id: String in CHAO_DA_FASE:
		await _abrir_fase(id)
		await _esperar_no_chao()
		var pato := mundo.player()
		var x0 := pato.position.x
		var antes := Game.audio.passos.tocados
		await comandos.hold(KEY_RIGHT, QUADROS_CORRENDO)
		var passos := Game.audio.passos.tocados - antes
		verifica.check(passos >= 2 and passos <= 5 and Game.audio.passos.ultimo.contains(CHAO_DA_FASE[id]),
			"%s: %d passos em %.0f px, som %s" % [id, passos, pato.position.x - x0, Game.audio.passos.ultimo])
		await comandos.frames(10)
		var parado := Game.audio.passos.tocados
		await comandos.frames(30)
		verifica.check(Game.audio.passos.tocados == parado, "%s: parado nao ha passos" % id)
	await _pouso_e_tronco()


func _esperar_no_chao() -> void:
	await comandos.frames(2)  # a primeira foto dos solidos so existe depois de um quadro
	for i in 300:
		var pato := mundo.player()
		if pato.corpo.player_state == "alive" and pato.colisao.no_chao():
			return
		await comandos.frames(1)


func _pouso_e_tronco() -> void:
	await _abrir_fase("fase3")
	await _esperar_no_chao()
	var tronco: TroncoBoiando = mundo.node("Mecanicas/TroncoArena4")
	var r := tronco.get_rect()
	var antes := Game.audio.passos.tocados
	mundo.reset_player(Vector2(r.get_center().x, r.position.y - 30.0))
	for i in 90:
		await comandos.frames(1)
		if Game.audio.passos.tocados > antes:
			break
	verifica.check(Game.audio.passos.tocados == antes + 1 and Game.audio.passos.ultimo.contains("madeira"),
		"cair num tronco toca um pouso de madeira (%s)" % Game.audio.passos.ultimo)


func _mergulho_abafa() -> void:
	print("-- som: mergulho na fase")
	await _abrir_fase("fase2")
	await _esperar_no_chao()
	var lagos := arvore.get_nodes_in_group("agua")
	verifica.check(not lagos.is_empty(), "a fase 2 tem agua para o teste")
	var lago: Rect2 = lagos[0].get_rect()
	mundo.reset_player(Vector2(lago.get_center().x, lago.position.y + 40.0))
	for i in 60:
		await comandos.hold(KEY_DOWN, 1)
		if mundo.player().corpo.swim == "dive":
			break
	await comandos.hold(KEY_DOWN, 2)
	verifica.check(Game.audio.agua.ligado, "mergulhou: o som abafa (%s)" % mundo.player().corpo.swim)
	Game.go_to_menu()
	await mundo.wait_room("menu")
	verifica.check(not Game.audio.agua.ligado, "sair da fase mergulhado limpa o som")


func _ouvir(modulos: Array) -> void:
	_ouvidos.clear()
	for modulo: RefCounted in modulos:
		modulo._tocar_som = func(nome: String) -> void: _ouvidos.append(nome)


func _vozes_do_jacare() -> void:
	print("-- som: vozes do jacare")
	await _abrir_fase("fase3")
	var jacare: Node2D = _chefe("jacare_chefe.gd")
	_ouvir([jacare.nado, jacare.mordida, jacare.rabada, jacare.investida, jacare.vida, jacare.ciclo])
	jacare.ciclo.comecar_luta()
	jacare.nado.comecar_aviso()
	jacare.mordida.pick_bite_spot(mundo.player())
	jacare.mordida.comecar_aviso()
	jacare.rabada.comecar(mundo.player())
	jacare.investida.comecar_mergulho(mundo.player())
	verifica.check(_ouvidos == ["jacare_rugido", "jacare_bolhas", "jacare_rosnado", "jacare_rabo", "jacare_mergulho"],
		"ruge ao comecar e cada ataque tem o seu aviso (%s)" % [_ouvidos])
	_ouvidos.clear()
	jacare.hp = 3
	jacare.vida.ferir("preso")
	jacare.corpo.timer = 0
	for i in 200:
		jacare.ciclo._passo_ferido(mundo.player())
		if jacare.corpo.state != "ferido":
			break
	verifica.check(_ouvidos.has("jacare_dor") and _ouvidos.back() == "jacare_rugido",
		"geme no golpe e ruge na fase de vida nova (%s)" % [_ouvidos])


func _vozes_do_rei() -> void:
	print("-- som: vozes do Rei Gaviao")
	await _abrir_fase("fase_final")
	var rei: Node2D = _chefe("gaviao_chefe.gd")
	_ouvir([rei.ciclo, rei.vida, rei.investida])
	rei.ciclo.comecar_ataques()
	rei.ciclo._fim_do_voo(mundo.player())
	rei.vida.recuar("mergulho")
	verifica.check(_ouvidos == ["rei_grito", "rei_aviso", "rei_dor"],
		"grito, aviso do mergulho e dor sao sons diferentes (%s)" % [_ouvidos])


## O chefe da fase pelo script (os chefes nao tem class_name).
func _chefe(arquivo: String) -> Node2D:
	for inimigo: Node2D in arvore.get_nodes_in_group("enemy"):
		if inimigo.get_script().resource_path.ends_with(arquivo):
			return inimigo
	verifica.check(false, "a fase tem o chefe %s" % arquivo)
	return null
