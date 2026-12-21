class_name SecaoFase6Subida
extends RefCounted
## Fase 7 do jogo (id fase6), 2026-12-21: os tres trechos novos da Escadaria. Contrapesos (a caixa pesa
## mais que o pato), rodas do relogio (so plataforma) e o sino, cuja badalada derruba as pedras soltas e
## empurra o pato (decisao do dono), sempre depois de balancar.

const T := 16.0
const PRIMEIRO_PISO := 172
const LINHAS_POR_ANDAR := 9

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
	Game.partida.player_lives = Game.partida.max_lives
	_trechos()
	mundo.park_birds()
	await _prato_desce_e_ergue_o_outro()
	await _so_a_caixa_segura_o_prato()
	_sem_atalho_pelo_prato_de_cima()
	await _pena_pede_o_prato_erguido()
	await _estrado_leva_ao_andar_de_cima()
	await _estrado_nao_prensa_o_pato()
	await _estrado_deixa_pular_por_baixo()
	await _sino_avisa_derruba_e_empurra()
	await _sino_longe_fica_quieto()


## y (px) do piso do andar.
func _piso(andar: int) -> float:
	return (PRIMEIRO_PISO - LINHAS_POR_ANDAR * andar) * T


func _do_grupo_com_cena(grupo: String, cena: String) -> int:
	return arvore.get_nodes_in_group(grupo).filter(func(n: Node) -> bool: return n.scene_file_path.ends_with(cena)).size()


func _trechos() -> void:
	print("-- fase 7: a subida longa")
	verifica.check(Game.sala.room_height == 3792, "torre alta (%d px)" % Game.sala.room_height)
	verifica.check(arvore.get_nodes_in_group("checkpoint").size() == 6, "seis checkpoints")
	verifica.check(arvore.current_scene.find_children("Vida*", "", true, false).size() == 2, "duas vidas")
	verifica.check(_do_grupo_com_cena("enemy", "aguia.tscn") == 0 and _do_grupo_com_cena("enemy", "corvo.tscn") == 2
		and _do_grupo_com_cena("enemy", "gaviaozinho.tscn") == 5, "cinco gavioezinhos, dois corvos e nenhuma aguia")
	verifica.check(arvore.get_nodes_in_group("sino").size() == 6, "um sino por andar do campanario")


func _prato_desce_e_ergue_o_outro() -> void:
	print("-- fase 7: o peso do pato desce um prato e ergue o outro")
	var par: Contrapeso = mundo.node("Mecanicas/Contrapeso2")
	var p := mundo.player()
	mundo.reset_player(par.global_position)
	var de_cima := par.prato(0).position.y
	var de_baixo := par.prato(1).position.y
	await comandos.frames(80)
	verifica.check(par.erguido() and par.prato(0).position.y > de_cima and par.prato(1).position.y < de_baixo,
		"um desce e o outro sobe")
	verifica.check(p.position.y == par.prato(0).global_position.y, "o pato desce em pe no prato (y=%.0f)" % p.position.y)
	mundo.reset_player(Vector2(300, _piso(0)))
	await comandos.frames(80)
	verifica.check(par.prato(0).position.y == de_cima, "vazio, volta ao repouso")


func _so_a_caixa_segura_o_prato() -> void:
	print("-- fase 7: a caixa pesa mais que o pato")
	var par: Contrapeso = mundo.node("Mecanicas/Contrapeso1")
	var caixa: Caixa = mundo.node("Itens/CaixaPeso0")
	mundo.reset_player(par.prato(1).global_position)
	await comandos.frames(60)
	verifica.check(not par.erguido(), "so com o pato o segundo prato nao sobe")
	caixa.position = par.global_position
	mundo.reset_player(Vector2(300, _piso(0)))
	await comandos.frames(90)
	verifica.check(par.erguido() and caixa.position.y == par.prato(0).global_position.y, "a caixa desce o prato (y=%.0f)" % caixa.position.y)
	mundo.reset_player(par.prato(1).global_position)
	await comandos.frames(60)
	verifica.check(par.erguido() and mundo.player().position.y == par.prato(1).global_position.y, "e segura o outro com o pato em cima")
	caixa.reset_to_start()
	mundo.reset_player(Vector2(300, _piso(0)))
	await comandos.frames(90)


## O prato baixo da travessia fica por cima da prateleira da caixa (4 blocos do piso): se o pulo duplo
## (3 blocos) o alcancasse, daria para subir sem o contrapeso.
func _sem_atalho_pelo_prato_de_cima() -> void:
	for i: int in [1, 3, 5]:
		var travessia: Contrapeso = mundo.node("Mecanicas/Contrapeso%d" % (i + 1))
		var alcance := _piso(i - 1) - 7.0 * T
		verifica.check(travessia.prato(1).global_position.y < alcance, "andar %d: o prato de baixo fica fora do pulo de quem esta na prateleira" % i)


func _pena_pede_o_prato_erguido() -> void:
	print("-- fase 7: a pena fica num vao que so o prato erguido alcanca")
	var par: Contrapeso = mundo.node("Mecanicas/Contrapeso5")
	var pena: Node2D = mundo.node("Itens/PenaDourada")
	var em_repouso := par.prato(1).global_position.y - pena.position.y
	verifica.check(em_repouso >= 4.0 * T and em_repouso - par.curso <= 2.0 * T,
		"4 blocos acima do prato em repouso e 1 do erguido (%.0f px)" % em_repouso)
	Game.progresso.penas.erase("fase6")
	mundo.reset_player(pena.position + Vector2(-20.0, 0.0))
	await comandos.hold(KEY_RIGHT, 14)
	verifica.check(Game.progresso.tem_pena("fase6"), "o pato entra andando pela parede falsa e pega a pena")
	Game.legendas.pular_todas()


func _estrado_leva_ao_andar_de_cima() -> void:
	print("-- fase 7: a roda do relogio leva ao andar de cima")
	var roda: RodaRelogio = mundo.node("Mecanicas/Rodarelogio1")
	var vidas := Game.partida.player_lives
	var p := mundo.player()
	for i in roda.periodo:
		await comandos.frames(1)
		if roda.lugar_do_estrado(0, 0).y >= roda.raio - 2.0:
			break
	mundo.reset_player(roda.estrado(0).global_position)
	var sempre_em_cima := true
	for i in roda.periodo / 2:
		await comandos.frames(1)
		sempre_em_cima = sempre_em_cima and absf(p.position.y - roda.estrado(0).global_position.y) < 1.5
	verifica.check(sempre_em_cima and p.position.y < _piso(7), "o pato sobe em pe no estrado ate passar do piso de cima (y=%.0f)" % p.position.y)
	verifica.check(Game.partida.player_lives == vidas, "sem machucar")


func _estrado_nao_prensa_o_pato() -> void:
	var roda: RodaRelogio = mundo.node("Mecanicas/Rodarelogio1")
	var p := mundo.player()
	mundo.reset_player(Vector2(roda.position.x, _piso(6)))
	var ficou := true
	for i in 240:
		await comandos.frames(1)
		ficou = ficou and absf(p.position.x - roda.position.x) < 2.0 and p.position.y == _piso(6)
	verifica.check(ficou, "parado embaixo da roda, os estrados passam por ele (%s)" % p.position)


func _estrado_deixa_pular_por_baixo() -> void:
	var roda: RodaRelogio = mundo.node("Mecanicas/Rodarelogio1")
	var p := mundo.player()
	mundo.reset_player(Vector2(roda.position.x, _piso(6)))
	await comandos.frames(3)
	var em_cima_da_cabeca := range(roda.estrados).filter(func(i: int) -> bool:
		return roda.estrado(i).global_position.y < p.position.y and roda.estrado(i).is_in_group("solid"))
	verifica.check(em_cima_da_cabeca.is_empty(), "estrado acima do pato nao segura (mao unica): da para pular atraves dele")


func _sino_avisa_derruba_e_empurra() -> void:
	print("-- fase 7: a badalada derruba as pedras e empurra o pato")
	var sino: Sino = mundo.node("Mecanicas/Sino12")
	var pedra: Node2D = mundo.node("Mecanicas/PedraSino1")
	var p := mundo.player()
	var vidas := Game.partida.player_lives
	mundo.reset_player(Vector2(sino.position.x - 40.0, _piso(12)))
	await comandos.frames(2)
	var x0 := p.position.x
	var quadros_de_aviso := 0
	while sino.falta() > 1:
		await comandos.frames(1)
		quadros_de_aviso += int(sino.avisando())
	verifica.check(quadros_de_aviso >= 60 and p.position.x == x0 and pedra.state == "parada",
		"primeiro ele balanca em silencio (%d quadros)" % quadros_de_aviso)
	await comandos.frames(Sino.EMPURRA_QUADROS + 4)
	verifica.check(p.position.x <= x0 - 30.0, "a badalada empurra o pato para longe do sino (x %.0f -> %.0f)" % [x0, p.position.x])
	verifica.check(pedra.state == "caindo", "e derruba as pedras soltas, mesmo sem ninguem em cima (%s)" % pedra.state)
	verifica.check(Game.partida.player_lives == vidas, "sem tirar coracao")


func _sino_longe_fica_quieto() -> void:
	var sino: Sino = mundo.node("Mecanicas/Sino17")
	mundo.reset_player(Vector2(300, _piso(0)))
	var antes := sino.falta()
	await comandos.frames(60)
	verifica.check(sino.falta() == antes, "com o pato em outro andar o sino nao toca")
