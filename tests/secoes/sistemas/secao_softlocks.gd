class_name SecaoSoftlocks
extends RefCounted
## Nenhuma fase pode travar (auditoria de 2026-12-21). Casos reproduzidos com teclas antes da
## correcao: a unica caixa que serve para seguir ia parar onde o pato nao chega (em cima do
## paredao, no lago de tras ou do outro lado da porta da placa). A guarda de caixas
## (guarda_caixas.gd) a devolve. Tambem: morrer com a chave do Rei ainda no chao e o save que ja
## passou da Sala do Trono sem ela.

const ESPERA_DA_GUARDA := 80  # quadros: um pouco mais que GuardaCaixas.ESPERA
const SAVE_DE_TESTE := "user://teste_softlocks.cfg"
## fase -> [[caixa, onde ela para, onde o pato fica sem ela], ...]
const CAIXAS_PERDIDAS := {
	"tutorial": [["Feno1", Vector2(1000, 240), Vector2(930, 304)],
		["Feno1", Vector2(970, 240), Vector2(930, 304)],
		["Caixa2", Vector2(2208, 208), Vector2(2128, 272)],
		["Caixa2", Vector2(1400, 308), Vector2(2128, 272)]],
	"fase1": [["Caixa1", Vector2(5016, 272), Vector2(4932, 336)],
		["Caixa1", Vector2(4744, 512), Vector2(4932, 336)],
		["Caixa2", Vector2(8040, 416), Vector2(7780, 496)],
		["Caixa3", Vector2(7380, 448), Vector2(7780, 496)]],
	"fase2": [["Caixa1", Vector2(5212, 436), Vector2(5704, 416)],
		["Caixa1", Vector2(5872, 368), Vector2(5704, 416)]],
	"fase3": [["Caixa1", Vector2(4208, 48), Vector2(4000, 112)],
		["Caixa1", Vector2(3700, 308), Vector2(4000, 112)]],
	"fase4": [["Caixa1", Vector2(6220, 544), Vector2(6040, 544)],
		["CaixaGrade", Vector2(6000, 544), Vector2(5700, 544)],
		["CaixaEstante1", Vector2(3110, 544), Vector2(2720, 288)]],
	"fase6": [["CaixaPeso0", Vector2(120, 2608), Vector2(300, 2752)],
		["CaixaPeso2", Vector2(136, 2608), Vector2(300, 2464)]],
}
## fase -> lugares em que a caixa ainda serve: a guarda nao pode mexer nela.
const CAIXAS_EM_USO := {
	"tutorial": [["Feno1", Vector2(968, 304), Vector2(930, 304)], ["Caixa2", Vector2(2168, 272), Vector2(2128, 272)]],
	"fase1": [["Caixa1", Vector2(4984, 336), Vector2(4932, 336)], ["Caixa3", Vector2(7992, 496), Vector2(7780, 496)]],
	"fase2": [["Caixa1", Vector2(5840, 436), Vector2(5704, 416)]],
	"fase3": [["Caixa1", Vector2(4100, 112), Vector2(4000, 112)], ["Caixa1", Vector2(3980, 240), Vector2(4000, 112)]],
	"fase4": [["Caixa1", Vector2(6088, 544), Vector2(6040, 544)], ["CaixaGrade", Vector2(4832, 544), Vector2(5700, 544)]],
	"fase6": [["CaixaPeso0", Vector2(200, 2752), Vector2(300, 2752)]],
}

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar() -> void:
	for fase: String in CAIXAS_PERDIDAS:
		await _caixas_da_fase(fase)
	await _feno_volta_com_a_fase()
	await _chave_do_rei_no_chao()
	_save_depois_do_trono()
	Game.go_to_menu()
	await mundo.wait_room("menu")


func _abrir_fase(id: String) -> void:
	Game.estado.game_state = "playing"
	Game.room_goto(id)
	await mundo.wait_level()
	mundo.parar_inimigos()
	Game.partida.debug_invincible = true
	await comandos.frames(2)


func _caixas_da_fase(fase: String) -> void:
	print("-- softlock: caixas perdidas em %s" % fase)
	await _abrir_fase(fase)
	for caso: Array in CAIXAS_PERDIDAS[fase]:
		var caixa: Caixa = mundo.node("Itens/" + caso[0])
		await _deixar(caixa, caso[1], caso[2])
		verifica.check(caixa.position.distance_to(caixa.corpo.inicio) < 1.0,
			"%s: %s parada em %s volta para o pato (%s)" % [fase, caso[0], caso[1], caixa.position])
	for caso: Array in CAIXAS_EM_USO[fase]:
		var caixa: Caixa = mundo.node("Itens/" + caso[0])
		await _deixar(caixa, caso[1], caso[2])
		verifica.check(caixa.position.distance_to(caso[1]) < 1.0,
			"%s: %s em uso em %s fica onde esta (%s)" % [fase, caso[0], caso[1], caixa.position])
		caixa.reset_to_start()
	Game.partida.debug_invincible = false


## O feno do primeiro paredao: longe do pato ele volta tanto depois de reaparecer quanto ao
## recomecar a fase, e o pato nunca fica sem ele.
func _feno_volta_com_a_fase() -> void:
	print("-- softlock: feno da fazenda ao reaparecer e ao recomecar")
	await _abrir_fase("tutorial")
	var feno: Caixa = mundo.node("Itens/Feno1")
	var inicio := feno.corpo.inicio
	feno.position = Vector2(1000, 240)
	mundo.player().dano.reaparecer(false)
	await comandos.frames(ESPERA_DA_GUARDA)
	verifica.check(feno.position.distance_to(inicio) < 1.0, "pato no comeco da fase: o feno volta (%s)" % feno.position)
	feno.position = Vector2(1000, 240)
	Game.restart_level()
	await mundo.wait_level()
	await comandos.frames(3)
	feno = mundo.node("Itens/Feno1")
	verifica.check(feno.position.distance_to(inicio) < 1.0 and feno.corpo.state == "idle", "recomecar poe o feno no lugar (%s)" % feno.position)


func _deixar(caixa: Caixa, onde: Vector2, pato: Vector2) -> void:
	caixa.position = onde
	caixa.corpo.vel = Vector2.ZERO
	mundo.reset_player(pato)
	await comandos.frames(ESPERA_DA_GUARDA)


## O Rei fugiu e largou a chave; o pato reaparece no checkpoint, fora da arena, sem ela.
func _chave_do_rei_no_chao() -> void:
	print("-- softlock: morrer com a chave do Rei no chao")
	var chave_antes := Game.progresso.chave_rei
	Game.estado.game_state = "playing"
	Game.room_goto("fase5")
	await mundo.wait_level()
	Game.progresso.chave_rei = false
	Game.partida.debug_invincible = true
	var arena: ArenaChefe = arvore.get_first_node_in_group("arena_chefe")
	var dentro := Vector2(arena.retangulo.get_center().x, 240 + SecaoFase5.Y0)
	mundo.reset_player(dentro)
	await _esperar(func() -> bool: return arena.ciclo.estado == "luta", 300)
	var rei := arena.get_node(arena.chefe)
	rei.falas._soltar_chave()
	var chave: Node2D = arvore.get_first_node_in_group("chave_rei")
	await _esperar(func() -> bool: return chave.no_chao(), 200)
	mundo.reset_player(Vector2(1096 + SecaoFase5.X0, 240 + SecaoFase5.Y0))
	await comandos.frames(5)
	verifica.check(arena.ciclo.estado == "aberta" and is_instance_valid(chave), "a arena reabre e a chave continua la")
	mundo.reset_player(dentro)
	await _esperar(func() -> bool: return arena.ciclo.estado == "luta", 300)
	mundo.reset_player(chave.position)
	await _esperar(func() -> bool: return arena.ciclo.estado == "liberada", 300)
	verifica.check(Game.progresso.chave_rei and Game.partida.chave_do_rei and arena.ciclo.estado == "liberada",
		"voltando, o pato pega a chave e a saida abre (%s)" % arena.ciclo.estado)
	Game.progresso.chave_rei = chave_antes
	Game.partida.debug_invincible = false


func _esperar(pronto: Callable, limite: int) -> void:
	for i in limite:
		if pronto.call():
			return
		await comandos.frames(1)


## A porta do topo (fase 9) so abre com a chave: quem ja concluiu a Sala do Trono sempre a tem.
func _save_depois_do_trono() -> void:
	print("-- softlock: save que passou do trono sem a chave")
	var fases := ListaFases.new()
	var trono := fases.indice("fase5")
	for caso in [[trono + 2, true], [trono + 1, false]]:
		var cfg := ConfigFile.new()
		cfg.set_value(ProgressoSalvo.SECAO, "versao", ProgressoSalvo.SAVE_VERSAO)
		cfg.set_value(ProgressoSalvo.SECAO, "unlocked", caso[0])
		cfg.save(SAVE_DE_TESTE)
		var progresso := ProgressoSalvo.new(fases)
		progresso.save_path = SAVE_DE_TESTE
		progresso.carregar()
		verifica.check(progresso.chave_rei == caso[1], "%d fases liberadas: chave do Rei = %s" % [caso[0], caso[1]])
	ArquivosTeste.apagar(SAVE_DE_TESTE)
