class_name SecaoFase7
extends RefCounted
## Fase 8 do jogo (id fase7): Vento Forte refeita (proposta aprovada em 2026-12-21). Aqui a carga, a
## chegada, o lado de fora e a saida; os mecanismos ficam em SecaoFase7Vento.

const CEU_DE := 1184.0
const CEU_ATE := 2272.0

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var torre: ConferenciaTorreTeste
var _vento: SecaoFase7Vento


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	torre = contexto.torre
	_vento = SecaoFase7Vento.new(contexto)


func rodar() -> void:
	_vento_forte_carregada()
	_quem_mora_ali()
	_lado_de_fora()
	await torre.confere_chegada(Vector2(56, 2992))
	mundo.parar_inimigos()
	await _rajada_da_entrada()
	await _vento.rodar()
	await _saida()


func _vento_forte_carregada() -> void:
	print("-- fase 8: vento forte (janelas, muralha, cestos e chamine)")
	verifica.check(Game.estado.current_level_name == "fase7" and Game.partida.total_collectibles == 9, "vento forte carregada com 9 flores")
	var itens := arvore.current_scene.get_node("Itens")
	var marcos := arvore.get_nodes_in_group("checkpoint").size()
	verifica.check(itens.find_children("Vida*", "", false, false).size() == 3 and itens.has_node("PenaDourada") and marcos == 7,
		"3 vidas, a pena secreta e 7 checkpoints (%d)" % marcos)
	verifica.check((mundo.node("Ambiente") as Ambiente).clima.tipo == "folhas", "no vento forte voam folhas e gravetos")
	torre.confere_torre()
	torre.confere_decor_torre(15)
	var suaves := arvore.get_nodes_in_group("vento").filter(func(v): return v.direcao != 2 and not v.vendaval)
	verifica.check(suaves.size() >= 5 and suaves.all(func(v): return v.forca_h() <= AreaVento.LIMITE_H and v.aceleracao < 0.1),
		"fora os vendavais, o vento continua suave (%d areas)" % suaves.size())


func _quem_mora_ali() -> void:
	verifica.check(arvore.get_nodes_in_group("corvo").size() == 3 and arvore.get_nodes_in_group("aguia").is_empty(),
		"tres corvos e nenhuma aguia")
	var gavioes := arvore.current_scene.get_node("Entidades").find_children("Gaviaozinho*", "", false, false).size()
	verifica.check(gavioes == 6, "seis gavioezinhos (%d)" % gavioes)
	var coruja := mundo.node("Dicas/Coruja")
	var falas := "|".join(coruja.falas)
	verifica.check(coruja.bicho == "coruja" and not falas.contains("PULO") and not falas.contains("ESPERE") and not falas.contains("ALAVANCA"),
		"a coruja conta uma historia e nao ensina comando")
	var placas := arvore.get_nodes_in_group("dica").filter(func(d): return not "bicho" in d)
	verifica.check(placas.is_empty(), "sem placas de dica")


func _lado_de_fora() -> void:
	var fundo: FundoFase = mundo.node("Fundo")
	verifica.check(fundo.por_dentro() and fundo.andares_abertos == Vector2(CEU_DE, CEU_ATE) and fundo.tema_do_ceu == TemasFundo.Tema.NOITE,
		"a muralha e os cestos ficam do lado de fora, de noite")
	var ceu: TileMapLayer = fundo.get_node("Ceu")
	var area := ceu.get_used_rect()
	verifica.check(ceu.position.y == CEU_ATE and area.end.y == 0 and area.size.y * 16.0 == CEU_ATE - CEU_DE,
		"o ceu so cobre os andares de fora (%s)" % area)
	var lua: TileMapLayer = fundo.get_node("Astro")
	verifica.check(lua.get_used_cells().size() == 1 and fundo.has_node("Nuvens"), "uma lua e nuvens")
	var na_frente: Array = fundo.luzes().filter(func(luz: Array) -> bool: return luz[0].y > CEU_DE + 32.0 and luz[0].y < CEU_ATE)
	verifica.check(na_frente.is_empty(), "nenhuma janela da torre pendurada no ceu")


func _rajada_da_entrada() -> void:
	print("-- a primeira rajada")
	var p := mundo.player()
	mundo.set_gust("Mecanicas/RajadaEntrada", false)
	mundo.reset_player(Vector2(480, 2992))
	await comandos.hold(KEY_RIGHT, 40)
	var calma := p.position.x
	mundo.set_gust("Mecanicas/RajadaEntrada", true)
	mundo.reset_player(Vector2(480, 2992))
	await comandos.hold(KEY_RIGHT, 40)
	verifica.check(p.position.x < calma - 8.0 and p.position.x > 480.0, "contra a rajada ele anda mais devagar, mas anda (%.0f contra %.0f)" % [p.position.x, calma])


func _saida() -> void:
	await mundo.concluir()
	verifica.check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase7"), "saida conclui vento forte")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await mundo.wait_level()
