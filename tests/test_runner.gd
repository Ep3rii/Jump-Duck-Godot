extends Node
## Testes automaticos de jogabilidade (rodam sem janela).
##   godot --headless --path . res://tests/test_runner.tscn
##   godot --headless --path . res://tests/test_runner.tscn -- --so=fase6   (so um trecho)
##   ... -- --so=fase2 --ate=fase4   (trecho das fases com fim); ... -- --so=base   (sem as fases)
##   bash tests/roda_em_partes.sh   (a bateria inteira em partes ao mesmo tempo, bem mais rapido)
## A cena so cria o "Driver" (um no filho da raiz, que sobrevive as trocas de cena)
## e ele joga a fase sozinho, conferindo cada item do PLANO.md.
## Este script so orquestra (ordem das secoes, --so= e fechamento). Os testes ficam em
## tests/secoes/ (uma secao por arquivo, por dominio) e o apoio (check, teclas, cena) em
## tests/apoio/, reunido em ContextoTeste.
## Usa arquivos de save/configuracao proprios (nao mexe no save de quem joga).
## Codigo de saida = numero de falhas.

## Total de check() de uma rodada completa. Se no fim houver menos, alguma secao abortou no meio
## (erro de script dentro de um await, no ausente...) e o resto dela nao rodou: acusa como falha.
## Atualize ao criar ou remover testes.
const ESPERADOS := 1362
## Vigia: se um await nunca voltar (teste travado), sai com erro depois deste tempo (s).
const VIGIA_SEGUNDOS := 1500.0
## Secoes que rodam na fase de testes (FIXTURE), antes das fases de verdade.
const ORDEM_FASE_DE_TESTES: Array[String] = ["sons_e_pontuacao", "cutscene_inicial", "pausa_e_dano",
	"colisao_e_itens", "raposa", "conclusao_e_save", "mecanicas", "arena", "toque", "olhar", "fazenda",
	"teclas", "flores", "derrota_inimigos", "menus", "abas_e_album"]
## Fases do jogo na ordem: cada secao termina abrindo a seguinte (PRÓXIMA FASE), entao um trecho
## que comeca numa fase segue encadeado ate a cutscene final, como na rodada inteira.
const CADEIA_DE_FASES: Array[String] = ["tutorial", "fase1", "fase2", "fase3", "fase4", "fase5",
	"fase6", "fase7", "fase8", "fase_final", "cutscene_final"]
## Secoes que fecham a rodada, com a lista de fases de verdade.
const DEPOIS_DAS_FASES: Array[String] = ["cutscene_sempre", "fim", "migracao", "premios", "som", "hud",
	"softlocks", "saidas_fechadas", "save_estragado", "ajustes_finos", "camera_suave", "plataforma_suave", "pato_preso", "transicao", "fundo", "saida"]
## Trechos avulsos aceitos pelo --so= (alem das fases da cadeia).
const TRECHOS_AVULSOS: Array[String] = ["fazenda", "olhar", "flores", "fim", "mecanicas", "arena",
	"abas_e_album", "premios", "cutscene_sempre", "migracao", "som", "hud", "softlocks",
	"saidas_fechadas", "save_estragado", "ajustes_finos", "camera_suave", "plataforma_suave", "pato_preso", "transicao", "fundo", "saida"]

var _contexto: ContextoTeste
## nome -> secao. Guardar as secoes aqui as mantem vivas durante os await.
var _secoes: Dictionary = {}


func _ready() -> void:
	if get_parent() != get_tree().root or name != "Driver":
		var driver := Node.new()
		driver.name = "Driver"
		driver.set_script(get_script())
		driver.process_mode = Node.PROCESS_MODE_ALWAYS
		get_tree().root.add_child.call_deferred(driver)
		return
	_run.call_deferred()


func _run() -> void:
	print("== Jump Duck: testes")
	_contexto = ContextoTeste.new(get_tree())
	_secoes = _cria_secoes(_contexto)
	# (process_always: conta o tempo tambem com a arvore pausada)
	get_tree().create_timer(VIGIA_SEGUNDOS, true).timeout.connect(_vigia)
	Game.progresso.save_path = ArquivosTeste.TEST_SAVE
	Game.config.settings_path = ArquivosTeste.TEST_SETTINGS
	# o jogo ja leu as configuracoes do jogador ao abrir (teclas trocadas, por exemplo):
	# os testes sempre usam as teclas de fabrica
	Game.mapa_teclas.teclas_padrao()
	ArquivosTeste.apagar(ArquivosTeste.TEST_SAVE)
	ArquivosTeste.apagar(ArquivosTeste.TEST_SETTINGS)
	var real_levels: Array = Game.fases.lista
	var so := _argumento("--so=")
	if so == "base":
		await _rodar_base()
		_fecha(false)
		return
	if not so.is_empty():
		await _rodar_so(so, real_levels)
		return
	await _rodar_base()

	# Fases de verdade (tutorial e fase 1), com save zerado.
	Game.fases.lista = real_levels
	ArquivosTeste.apagar(ArquivosTeste.TEST_SAVE)
	Game.progresso.carregar()
	Game.partida.debug_invincible = false  # (nenhum teste anterior pode deixar o pato invencivel)
	await _rodar_cadeia("tutorial")
	for nome: String in DEPOIS_DAS_FASES:
		await _secoes[nome].rodar()
	_fecha(true)


## Valor de um argumento da linha de comando ("" = nao veio).
func _argumento(prefixo: String) -> String:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with(prefixo):
			return a.substr(prefixo.length())
	return ""


## As secoes da fase de testes.
func _rodar_base() -> void:
	# A maior parte dos testes de base usa a fase de testes (o tutorial antigo do GameMaker).
	Game.fases.lista = [{"id": ArquivosTeste.FIXTURE, "name": "TUTORIAL"}]
	Game.progresso.carregar()
	await _contexto.comandos.frames(5)
	for nome: String in ORDEM_FASE_DE_TESTES:
		await _secoes[nome].rodar()


## Roda so um trecho da bateria (as fases seguem encadeadas ate o fim, como na rodada inteira).
## Nao confere ESPERADOS. Nomes: tutorial, fase1..fase8, fase_final, fazenda, olhar, flores,
## fim, mecanicas, arena, abas_e_album, premios, cutscene_sempre, migracao,
## som, hud, softlocks, saidas_fechadas, save_estragado, ajustes_finos, camera_suave, plataforma_suave, pato_preso, transicao, fundo, saida.
func _rodar_so(nome: String, real_levels: Array) -> void:
	print("-- so o trecho: ", nome)
	Game.fases.lista = real_levels
	Game.progresso.carregar()
	if nome != "tutorial":
		Game.progresso.unlocked_count = Game.fases.lista.size()
	Game.partida.debug_invincible = false
	await _contexto.comandos.frames(5)
	var idx := Game.fases.indice(nome)
	if nome != "tutorial" and idx >= 0:
		Game.play_level(idx)
		await _contexto.mundo.wait_level()
	if CADEIA_DE_FASES.has(nome) and nome != "cutscene_final":
		await _rodar_cadeia(nome)
	elif TRECHOS_AVULSOS.has(nome):
		await _secoes[nome].rodar()
	_fecha(false)


## Roda as fases da cadeia a partir de 'inicio'. O tutorial abre a cadeia pelo menu e, no fim
## dela, volta ao menu.
func _rodar_cadeia(inicio: String) -> void:
	var ate := _argumento("--ate=")
	for nome: String in CADEIA_DE_FASES.slice(CADEIA_DE_FASES.find(inicio)):
		await _secoes[nome].rodar()
		if nome == ate:
			return
	if inicio == "tutorial":
		Game.go_to_menu()
		await _contexto.mundo.wait_room("menu")


func _fecha(confere_esperados: bool) -> void:
	ArquivosTeste.apagar(ArquivosTeste.TEST_SAVE)
	ArquivosTeste.apagar(ArquivosTeste.TEST_SETTINGS)
	var verifica := _contexto.verifica
	if confere_esperados:
		verifica.check(verifica.total() >= ESPERADOS,
			"todas as secoes rodaram ate o fim (%d de %d checks)" % [verifica.total(), ESPERADOS])
	print("== %d ok, %d falha(s)" % [verifica.passes, verifica.falhas])
	print("== FIM")
	get_tree().quit(mini(verifica.falhas, 255))


func _vigia() -> void:
	var verifica := _contexto.verifica
	print("== TEMPO ESGOTADO: os testes travaram (%d ok, %d falha(s) ate aqui)" % [verifica.passes, verifica.falhas])
	get_tree().quit(255)


func _cria_secoes(contexto: ContextoTeste) -> Dictionary:
	return {
		"sons_e_pontuacao": SecaoSonsEPontuacao.new(contexto),
		"abas_e_album": SecaoAbasEAlbum.new(contexto),
		"premios": SecaoPremios.new(contexto),
		"pato_preso": SecaoPatoPreso.new(contexto),
		"transicao": SecaoTransicao.new(contexto),
		"fundo": SecaoFundo.new(contexto),
		"saida": SecaoSaida.new(contexto),
		"softlocks": SecaoSoftlocks.new(contexto),
		"saidas_fechadas": SecaoSaidasFechadas.new(contexto),
		"save_estragado": SecaoSaveEstragado.new(contexto),
		"ajustes_finos": SecaoAjustesFinos.new(contexto),
		"camera_suave": SecaoCameraSuave.new(contexto),
		"plataforma_suave": SecaoPlataformaSuave.new(contexto),
		"hud": SecaoHud.new(contexto),
		"som": SecaoSom.new(contexto),
		"cutscene_inicial": SecaoCutsceneInicial.new(contexto),
		"pausa_e_dano": SecaoPausaEDano.new(contexto),
		"colisao_e_itens": SecaoColisaoEItens.new(contexto),
		"raposa": SecaoRaposa.new(contexto),
		"conclusao_e_save": SecaoConclusaoESave.new(contexto),
		"mecanicas": SecaoMecanicas.new(contexto),
		"arena": SecaoArena.new(contexto),
		"toque": SecaoToque.new(contexto),
		"olhar": SecaoOlhar.new(contexto),
		"fazenda": SecaoFazendaAnimais.new(contexto),
		"teclas": SecaoTeclas.new(contexto),
		"flores": SecaoFloresNoChao.new(contexto),
		"derrota_inimigos": SecaoDerrotaInimigos.new(contexto),
		"menus": SecaoMenus.new(contexto),
		"tutorial": SecaoTutorial.new(contexto),
		"fase1": SecaoFase1.new(contexto),
		"fase2": SecaoFase2.new(contexto),
		"fase3": SecaoFase3.new(contexto),
		"fase4": SecaoFase4.new(contexto),
		"fase5": SecaoFase5.new(contexto),
		"fase6": SecaoFase6.new(contexto),
		"fase7": SecaoFase7.new(contexto),
		"fase8": SecaoFase8.new(contexto),
		"fase_final": SecaoFaseFinal.new(contexto),
		"cutscene_final": SecaoCutsceneFinal.new(contexto),
		"cutscene_sempre": SecaoCutsceneSempre.new(contexto),
		"fim": SecaoFimDeFase.new(contexto),
		"migracao": SecaoMigracao.new(contexto),
	}
