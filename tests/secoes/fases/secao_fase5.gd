class_name SecaoFase5
extends RefCounted
## Fase 6 do jogo (id fase5): a sala do trono, duelo com o Rei Gaviao e a chave dourada. Os trechos antes
## do duelo (banquete, adega, claustro e antessala, 2026-12-21) ficam em SecaoFase5Caminho.

## Onde a arena andou desde a fase antiga (trono_longo.py): as coordenadas dos testes do duelo sao as de
## antes somadas a estes.
const X0 := 4576.0
const Y0 := 16.0
const ENTRADA_Y := 512.0  # o pato chega dois andares abaixo do andar nobre

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var percurso: PercursoTeste
var torre: ConferenciaTorreTeste
var espera_chefe: EsperaChefeTeste
var _rei: Node2D
var _arena: ArenaChefe
var _saida_fase: Node2D
var _caminho: SecaoFase5Caminho


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	percurso = contexto.percurso
	torre = contexto.torre
	espera_chefe = contexto.espera_chefe
	_caminho = SecaoFase5Caminho.new(contexto)


func rodar() -> void:
	await _sala_do_trono()
	await _caminho.rodar()
	await _subida_ate_a_saida()
	await _falas_antes_do_duelo()
	await _so_mergulhos()
	await _pisao_no_mergulho()
	await _fuga_e_chave_dourada()
	await _arena_liberada()


func _sala_do_trono() -> void:
	print("-- fase 6: a sala do trono (duelo com o Rei Gaviao)")
	verifica.check(Game.estado.current_level_name == "fase5" and Game.partida.total_collectibles == 6, "sala do trono carregada com 6 flores")
	Game.progresso.chave_rei = false
	_rei = mundo.node("Entidades/Gaviao")
	_arena = mundo.node("Mecanicas/ArenaChefe")
	verifica.check(_rei.duelo and _rei.max_hp == 5, "o duelo tem 5 golpes")
	var portao_x: float = _arena.retangulo.position.x
	var checkpoint_antes := false
	for c in arvore.get_nodes_in_group("checkpoint"):
		checkpoint_antes = checkpoint_antes or (c.position.x < portao_x and c.position.x > portao_x - 128.0)
	verifica.check(checkpoint_antes, "checkpoint logo antes da sala do Rei (portao em x=%.0f)" % portao_x)
	verifica.check(_rei.position.y < _arena.retangulo.position.y, "antes da luta o Rei esta fora da sala, no alto (y=%.0f)" % _rei.position.y)
	await torre.confere_chegada(Vector2(72, ENTRADA_Y))
	mundo.parar_inimigos()
	_saida_fase = mundo.node("Itens/Saida")
	mundo.reset_player(_saida_fase.position + Vector2(4, 0))  # ja passou da placa
	await comandos.frames(10)
	verifica.check(Game.estado.game_state == "playing" and mundo.player().corpo.player_state == "alive" and not Game.legendas.fila.is_empty(),
		"sem a chave dourada a saida nao leva adiante (e avisa)")
	Game.legendas.pular_todas()


func _subida_ate_a_saida() -> void:
	print("-- depois do Rei, uma pequena subida ate a saida")
	mundo.reset_player(Vector2(1578 + X0, 240 + Y0))
	var sub := await percurso.andar_ate(KEY_RIGHT, func(): return mundo.player().position.x >= 1700.0 + X0, 120)
	verifica.check(_saida_fase.position.y == 192.0 + Y0 and mundo.player().position.y == 192.0 + Y0 and sub["no_ar"] == 0,
		"escada de 3 degraus depois da arena ate o patamar da placa (%s, %d no ar)" % [mundo.player().position, sub["no_ar"]])
	Game.legendas.pular_todas()


func _falas_antes_do_duelo() -> void:
	print("-- falas antes do duelo")
	mundo.reset_player(Vector2(1260 + X0, 240 + Y0))
	var viu_entrada := false
	var falou_antes_de_pousar := false
	for i in 400:
		if _rei.corpo.state == "fala":
			break
		viu_entrada = viu_entrada or _rei.corpo.state == "entrada"
		falou_antes_de_pousar = falou_antes_de_pousar or not Game.legendas.fila.is_empty()
		await comandos.frames(1)
	verifica.check(viu_entrada and not falou_antes_de_pousar and _rei.position == _rei.corpo.ponto_da_fala(),
		"o Rei entra voando e para no alto antes de falar (%s)" % _rei.position)
	var fala: String = Game.legendas.atual().get("texto", "")
	verifica.check(_rei.corpo.state == "fala" and not _rei.harmful() and fala.begins_with("REI GAVIÃO"),
		"o Rei fala antes do duelo, na caixa de texto (%s)" % fala)
	await _bate_asas_na_fala()
	await _dialogo(_rei)
	verifica.check(await espera_chefe.falas_ate(func(): return _rei.corpo.state == "voo", 900), "depois das falas o duelo comeca")


## Com a fala na tela a fase congela, mas o Rei continua batendo as asas no alto (o quadro
## da tira muda) ate as falas acabarem.
func _bate_asas_na_fala() -> void:
	for i in 30:
		if Game.estado.dialogo_congelado:
			break
		await comandos.frames(1)
	var q0: int = _rei.desenho.quadro()
	var pos0: Vector2 = _rei.position
	for i in 20:
		await arvore.process_frame
	verifica.check(Game.estado.dialogo_congelado and _rei.desenho.quadro() != q0 and _rei.position == pos0,
		"na fala congelada o Rei segue batendo as asas no alto (quadro %d -> %d)" % [q0, _rei.desenho.quadro()])


func _so_mergulhos() -> void:
	print("-- so mergulhos; tonto depois de cada um")
	Game.partida.debug_invincible = true
	var seen := {}
	for i in 900:
		await comandos.frames(1)
		seen[_rei.corpo.state] = true
		if _rei.corpo.state == "atordoado":
			break
	Game.partida.debug_invincible = false
	verifica.check(_rei.corpo.state == "atordoado" and _rei.position.y == 232.0 + Y0 and not seen.has("investida") and seen.has("mergulho"),
		"mergulho e ele fica atordoado no chao, sem investida (%s)" % [seen.keys()])


func _pisao_no_mergulho() -> void:
	print("-- duelo: o pisao vale tambem no meio do mergulho")
	_rei._hurt_until = -1
	_rei.position = Vector2(1376 + X0, 180 + Y0)
	_rei.corpo.vel = Vector2(0, 4)
	_rei.ciclo.force_state("mergulho", 999)
	mundo.reset_player(Vector2(1376 + X0, 167 + Y0))
	mundo.player().corpo.spdv = 6.0
	await comandos.frames(4)
	verifica.check(_rei.hp == 4 and _rei.corpo.state == "subida" and Game.partida.player_lives == Game.partida.max_lives,
		"pisar no Rei mergulhando tira 1 e ele levanta voo (hp %d, %s)" % [_rei.hp, _rei.corpo.state])
	_rei.hp = 5
	Game.partida.boss_hp = 5
	await comandos.frames(30)
	for k in 5:
		if not is_instance_valid(_rei) or _rei.corpo.state == "fuga":
			break
		_rei._hurt_until = -1
		_rei.position = Vector2(1376 + X0, 232 + Y0)
		_rei.ciclo.force_state("atordoado", 999)
		mundo.reset_player(Vector2(1376 + X0, 198 + Y0))
		mundo.player().corpo.spdv = 2.0
		await comandos.frames(14)
		if k == 0:
			verifica.check(is_instance_valid(_rei) and _rei.hp == 4 and _rei.corpo.state == "subida", "1 golpe por mergulho: ele levanta voo")
			# piscando depois do golpe ele nao machuca: subir logo depois do pisao nao fere o pato
			await comandos.frames(20)
			verifica.check(Game.partida.player_lives == Game.partida.max_lives, "o Rei levantando voo depois do golpe nao machuca o pato")


func _fuga_e_chave_dourada() -> void:
	verifica.check(is_instance_valid(_rei) and _rei.corpo.state == "fuga" and _rei.hp == 0,
		"5 golpes: o Rei desiste e foge (nao morre)")
	verifica.check(Game.legendas.fila.is_empty(), "logo depois do ultimo pisao ainda nao ha fala")
	var meio := Vector2(_rei.corpo.meio_da_arena(), _rei.corpo.altura_voo)
	for i in 300:
		if not Game.legendas.fila.is_empty():
			break
		await comandos.frames(1)
	var fala: String = Game.legendas.atual().get("texto", "")
	verifica.check(fala.begins_with("REI GAVIÃO") and _rei.position == meio,
		"ele sobe ao centro da sala e so entao desafia o pato (%s em %s)" % [fala, _rei.position])
	var chave: Node2D = null
	for i in 900:
		if Game.estado.dialogo_congelado:
			Game.legendas.pular_todas()
		await comandos.frames(1)
		chave = arvore.get_first_node_in_group("chave_rei")
		if (chave != null and chave.no_chao()) or Game.progresso.chave_rei:
			break  # (o pato pode estar bem embaixo e pegar a chave assim que ela pousa)
	verifica.check((chave != null and chave.no_chao()) or Game.progresso.chave_rei, "ele deixa cair a chave dourada")
	for i in 60:  # a chave no chao e o Rei ja longe: a saida espera o pato pegar a chave
		if Game.estado.dialogo_congelado:
			Game.legendas.pular_todas()
		await comandos.frames(1)
	verifica.check(Game.progresso.chave_rei or _arena.ciclo.estado == "luta",
		"sem pegar a chave a saida nao abre sozinha (%s)" % _arena.ciclo.estado)
	if is_instance_valid(chave):
		mundo.reset_player(chave.position)
	await comandos.frames(3)
	var cfg := ConfigFile.new()
	cfg.load(Game.progresso.save_path)
	verifica.check(Game.progresso.chave_rei and cfg.get_value("progress", "chave_rei", false), "o pato pega a chave dourada (fica no save)")


func _arena_liberada() -> void:
	var siga := false
	for i in 150:
		siga = siga or Game.legendas.fila.any(func(l): return String(l.get("texto", "")).contains("SIGA EM FRENTE"))
		if _arena.ciclo.estado == "liberada":
			break
		if Game.estado.dialogo_congelado:
			Game.legendas.pular_todas()
		await comandos.frames(1)
	verifica.check(_arena.ciclo.estado == "liberada" and (not is_instance_valid(_rei) or _rei.is_queued_for_deletion()),
		"pegou a chave: a saida da arena abre logo")
	verifica.check(siga, "e um aviso manda seguir em frente")
	await mundo.concluir()
	verifica.check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase5"), "com a chave a escadaria conclui a fase 6")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await mundo.wait_level()


## Caixa de texto das falas (game.gd/ui.gd): letra a letra, espera a tecla, congela a fase, a
## tecla que passa a fala nao vira pulo e a pausa no meio da fala nao solta a fase.
func _dialogo(boss: Node2D) -> void:
	print("-- caixa de texto: falas esperam a tecla e congelam a fase")
	var p := mundo.player()
	var l: Dictionary = Game.legendas.atual()
	verifica.check(l.get("espera", false) and Game.estado.dialogo_congelado and arvore.paused,
		"a fala do Rei espera o jogador e a fase congela")
	verifica.check(MolduraCaixa.tema_da_cena(arvore) == MolduraCaixa.PEDRA, "na torre a caixa de texto e de pedra")
	var pos0 := p.position
	var l0: float = l["letras"]
	await comandos.frames(10)
	var l1: float = Game.legendas.atual()["letras"]
	verifica.check(l1 > l0, "o texto aparece letra a letra (%.1f -> %.1f)" % [l0, l1])
	await comandos.frames(30)
	verifica.check(p.position == pos0 and boss.corpo.state == "fala", "com a fala na tela nada anda")
	# pausa no meio da fala: continua congelada e a maquina de escrever para
	Game.estado.game_state = "pause"
	Game.estado.atualizar_pausa()
	var lp: float = Game.legendas.atual()["letras"]
	await comandos.frames(10)
	Game.estado.game_state = "settings"
	await comandos.frames(10)
	verifica.check(Game.estado.dialogo_congelado and float(Game.legendas.atual()["letras"]) == lp,
		"na pausa (e nas configuracoes) a fala segue congelada e nao escreve")
	Game.estado.game_state = "playing"
	Game.estado.atualizar_pausa()
	verifica.check(arvore.paused and Game.estado.dialogo_congelado, "voltando da pausa a fase continua congelada pela fala")
	var texto: String = Game.legendas.atual()["texto"]
	var total := MaquinaEscrever.total_letras(Game.legendas.linhas(Game.legendas.atual()))
	Game.legendas.atual()["letras"] = 1.0
	Game.legendas.avancar()
	verifica.check(Game.legendas.atual().get("texto", "") == texto and int(Game.legendas.atual()["letras"]) == total,
		"a primeira tecla completa o texto")
	var y0 := p.position.y
	await comandos.press_key(KEY_SPACE)
	verifica.check(Game.legendas.atual().get("texto", "") != texto, "a segunda tecla passa a fala")
	await comandos.frames(5)
	verifica.check(p.position.y == y0 or boss.corpo.state == "fala", "o PULO que passou a fala nao faz o pato pular (y %.0f -> %.0f)" % [y0, p.position.y])
