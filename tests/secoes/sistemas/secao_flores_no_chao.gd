class_name SecaoFloresNoChao
extends RefCounted
## Nada flutuando (pedido 2026-12-13), em todas as fases: flores, itens, placas, saida, raposas,
## bichos, caixas e a decoracao de chao em cima de algo solido; junco, mangue, taboa e
## vitoria-regia na linha d'agua.

const Solids := preload("res://scripts/nucleo/solids.gd")
## Decoracao que fica na agua (a base na linha d'agua, nao no chao).
const NA_AGUA: Array[int] = [TipoDecoracao.JUNCO, TipoDecoracao.MANGUE, TipoDecoracao.TABOA,
	TipoDecoracao.VITORIA_REGIA]
## Decoracao de parede ou solta no ar de proposito (nao precisa de chao).
const SEM_CHAO: Array[int] = [TipoDecoracao.ESTANDARTE, TipoDecoracao.TOCHA, TipoDecoracao.NEVOA,
	TipoDecoracao.CORRENTES, TipoDecoracao.TAPECARIA, TipoDecoracao.RETRATO,
	TipoDecoracao.JANELA_GRADE, TipoDecoracao.TEIA, TipoDecoracao.ESCUDO, TipoDecoracao.TAPETE,
	TipoDecoracao.QUADROS, TipoDecoracao.JANELA_QUEBRADA, TipoDecoracao.GAIOLA,
	TipoDecoracao.VAGALUMES]
## Grupos de pecas que ficam em pe no chao.
const GRUPOS_EM_PE: Array[String] = ["item", "placa_leitura", "raposa", "cobra", "falante", "caixa"]

var arvore: SceneTree
var verifica: VerificacaoTeste
var mundo: MundoTeste


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	mundo = contexto.mundo


func rodar() -> void:
	await _flores_plantadas()


func _flores_plantadas() -> void:
	print("-- flores sempre no chao (nenhuma flutuando)")
	var no_ar := []
	var pecas_no_ar := []
	for lv in ["tutorial", "fase1", "fase2", "fase3", "fase4", "fase5", "fase6", "fase7", "fase8",
			"fase_final", ListaFases.LABORATORIO]:
		Game.estado.game_state = "playing"
		Game.room_goto(lv)
		await mundo.wait_level()
		verifica.check(Game.estado.current_level_name == lv, "flores: %s carregada" % lv)
		no_ar.append_array(_flores_fora_do_chao(lv))
		pecas_no_ar.append_array(_pecas_fora_do_chao(lv))  # (antes de parar_inimigos, que tira as raposas)
		mundo.parar_inimigos()
	verifica.check(no_ar.is_empty(), "todas as flores plantadas no chao %s" % [no_ar])
	verifica.check(pecas_no_ar.is_empty(), "nada flutuando: itens, placas, bichos e enfeites no chao %s" % [pecas_no_ar])


## Flores da fase aberta que nao estao plantadas no chao ou que balancam.
func _flores_fora_do_chao(lv: String) -> Array:
	var soltas := []
	var snap = Solids.snapshot(arvore)
	for fl in arvore.get_nodes_in_group("flor"):
		var p: Vector2 = fl.position
		# (hits_pe: conta tambem os degraus e patamares finos, de mao unica)
		if not Solids.hits_pe(snap, Rect2(p.x - 2.0, p.y, 4.0, 1.0), p.y):
			soltas.append("%s/%s" % [lv, fl.name])
		if fl.sprite.position.y != 0.0:
			soltas.append("%s/%s balanca" % [lv, fl.name])
	return soltas


## Pecas da fase aberta (fora as flores) que deviam estar em pe e nao tem chao embaixo.
func _pecas_fora_do_chao(lv: String) -> Array:
	var soltas := []
	var snap = Solids.snapshot(arvore)
	var pecas: Array[Node] = []
	for g in GRUPOS_EM_PE:
		pecas.append_array(arvore.get_nodes_in_group(g).filter(func(n): return not n.is_in_group("flor")))
	pecas.append_array(arvore.get_nodes_in_group("exit").filter(func(n): return "invisivel" in n and not n.invisivel))
	for n in arvore.current_scene.find_children("*", "Node2D", true, false):
		if n is Decoracao and not n.tipo in SEM_CHAO:
			pecas.append(n)
	for n: Node2D in pecas:
		if not _apoiada(snap, n):
			soltas.append("%s/%s (%d, %d)" % [lv, n.name, n.position.x, n.position.y])
	return soltas


func _apoiada(snap: Array, n: Node2D) -> bool:
	var p := n.global_position
	if n is Decoracao and n.tipo in NA_AGUA:
		# na linha d'agua ou fincada na lama (a base ate 8 px abaixo da superficie)
		var na_agua := arvore.get_nodes_in_group("agua").any(func(w): return absf(w.surface_y() - p.y) <= 8.0)
		return na_agua or Solids.hits(snap, Rect2(p.x - 3.0, p.y - 8.0, 6.0, 16.0), [n])
	# a base inteira tem de pisar em algo (um toco com metade no vazio nao conta como apoiado)
	for dx: float in _pontos_da_base(n):
		if not Solids.hits_pe(snap, Rect2(p.x + dx - 1.0, p.y, 2.0, 2.0), p.y, [n]):
			return false
	return true


## Pontos (x relativo a origem) da base da peca que precisam de chao.
func _pontos_da_base(n: Node2D) -> Array[float]:
	var meia := 6.0 if n is Decoracao else 3.0
	return [-meia, 0.0, meia]
