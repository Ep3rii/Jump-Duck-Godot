class_name SecaoFaseFinalCaminho
extends RefCounted
## Os mecanismos do Topo da Torre (fase 10): a gaiola que so a caixa jogada abre, o bando que vira caminho, o
## Rei que caca o pato e fura os telhados, as trancas do viveiro e os dois bandos da revoada.

const BLOCO := 16.0
const LIMITE_DO_REI := 900  # quadros: descanso, procura e aviso, com folga
const LIMITE_DO_VOO := 1200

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
	mundo.parar_inimigos()
	await _gaiola()
	await _bando_leva_o_pato()
	await _mergulho()
	await _abrigo()
	await _telhas_podres()
	await _trancas()
	await _bando_espantado()


func _espera(condicao: Callable, limite: int) -> bool:
	for i in limite:
		if condicao.call():
			return true
		await comandos.frames(1)
	return condicao.call()


func _celula(coluna: float, linha: float) -> Vector2:
	return Vector2(coluna * BLOCO, linha * BLOCO)


func _gaiola() -> void:
	print("-- a gaiola do terraco e o primeiro bando")
	var gaiola: GaiolaPresa = mundo.node("Mecanicas/Gaiola1")
	var solto: Bando = mundo.node("Entidades/Bando1")
	var caixa: Caixa = mundo.node("Itens/CaixaDoTerraco")
	mundo.reset_player(gaiola.position + Vector2(-60.0, BLOCO))
	await comandos.hold(KEY_RIGHT, 40)
	verifica.check(not gaiola.aberta and solto.estado == "preso" and not solto.visible, "encostar na gaiola nao a abre")
	mundo.reset_player(caixa.position + Vector2(-15.0, 0.0))
	await comandos.hold(KEY_RIGHT, 3)
	await comandos.press_key(KEY_X)
	verifica.check(caixa.corpo.state == "carried", "o pato pega a caixa do terraco")
	await comandos.hold(KEY_RIGHT, 84)
	await comandos.press_key(KEY_X)
	verifica.check(await _espera(func(): return gaiola.aberta, 60), "a caixa jogada quebra o cadeado")
	verifica.check(await _espera(func(): return solto.estado == "pousado", 400), "o bando voa e pousa no vao")
	var fila := solto.get_rect()
	verifica.check(fila.position.x - 40 * BLOCO < 80.0 and 50 * BLOCO - fila.end.x < 80.0 and fila.position.y == 26 * BLOCO,
		"ele divide o vao em dois pulos curtos (%s)" % fila)
	mundo.reset_player(Vector2(fila.get_center().x, fila.position.y))
	await comandos.frames(20)
	verifica.check(mundo.player().position.y == fila.position.y, "o pato pisa nas aves")


func _bando_leva_o_pato() -> void:
	print("-- o bando que leva o pato por cima do vazio")
	var solto: Bando = mundo.node("Entidades/Bando2")
	(mundo.node("Mecanicas/Gaiola2") as GaiolaPresa).abrir()
	await _espera(func(): return solto.estado == "pousado", 400)
	var pouso := solto.position.x
	await comandos.frames(60)
	verifica.check(solto.position.x == pouso, "sem o pato ele espera")
	mundo.reset_player(solto.position)
	await _espera(func(): return solto.position.x >= pouso + 13 * BLOCO, 400)
	verifica.check(solto.position.x == pouso + 13 * BLOCO and absf(mundo.player().position.x - solto.position.x) < 4.0,
		"com o pato em cima ele atravessa o vazio e o leva junto (x=%.0f)" % mundo.player().position.x)
	mundo.reset_player(_celula(92, 26))
	verifica.check(await _espera(func(): return solto.position.x == pouso, 500), "e volta para buscar quem ficou")


func _mergulho() -> void:
	print("-- o Rei caca o pato: a sombra avisa 1 segundo antes")
	var rei: ReiCacador = mundo.node("Entidades/Cacada1")
	verifica.check(rei.estado == "longe", "fora dos telhados ele nao caca")
	mundo.reset_player(_celula(108, 22))
	verifica.check(await _espera(func(): return rei.estado == "aviso", LIMITE_DO_REI), "nos telhados a sombra acha o pato e para")
	var avisou := 0
	while rei.estado == "aviso" and avisou < 200:
		avisou += 1
		await comandos.frames(1)
	verifica.check(avisou >= 58, "ela avisa por 1 segundo (%d quadros)" % avisou)
	var vidas := Game.partida.player_lives
	await _espera(func(): return rei.estado == "subida", 60)
	verifica.check(Game.partida.player_lives == vidas - 1, "o mergulho tira 1 coracao (decisao do dono)")
	verifica.check(not rei.is_in_group("enemy"), "ali ele nao leva golpe: a luta e so na arena")


func _abrigo() -> void:
	var rei: ReiCacador = mundo.node("Entidades/Cacada1")
	mundo.reset_player(_celula(111.5, 22))
	await _espera(func(): return rei.estado == "aviso", LIMITE_DO_REI)
	var vidas := Game.partida.player_lives
	await _espera(func(): return rei.estado == "subida", 200)
	verifica.check(Game.partida.player_lives == vidas and rei._chao == 18 * BLOCO, "debaixo do beiral o pato esta a salvo")


func _telhas_podres() -> void:
	print("-- o mergulho abre os sotaos")
	verifica.check(await _atrai("Cacada1", "Podre1", _celula(123.5, 22), _celula(118, 22)), "o mergulho fura as telhas podres")
	verifica.check(await _atrai("Cacada4", "Podre3", _celula(222.5, 20), _celula(217, 20)), "o telhado de dois andares fura em cima")
	verifica.check(await _atrai("Cacada4", "Podre4", _celula(222.5, 24), _celula(217, 24)), "e, pelo buraco, o segundo mergulho fura embaixo")
	mundo.reset_player(_celula(222.5, 20))
	await comandos.frames(80)
	verifica.check(mundo.player().position.y == 28 * BLOCO, "o caminho segue pelo porao (y=%.0f)" % mundo.player().position.y)


## Chama o Rei para cima das telhas e sai de baixo no aviso.
func _atrai(rei_nome: String, telhas_nome: String, isca: Vector2, fuga: Vector2) -> bool:
	var rei: ReiCacador = mundo.node("Entidades/" + rei_nome)
	var telhas: TelhadoFraco = mundo.node("Mecanicas/" + telhas_nome)
	await _espera(func(): return rei.estado == "longe", 200)
	mundo.reset_player(isca)
	await _espera(func(): return rei.estado == "aviso", LIMITE_DO_REI)
	if telhas.furado:
		return false
	mundo.reset_player(fuga)
	return await _espera(func(): return telhas.furado, 120)


func _trancas() -> void:
	print("-- as tres trancas do viveiro, em qualquer ordem")
	var trancas: TrancasViveiro = mundo.node("Mecanicas/Trancas")
	var grade: Node2D = mundo.node("Mecanicas/GradeDoViveiro")
	var viveiro: ViveiroFerro = mundo.node("Decoracao/Viveiro")
	verifica.check(not (mundo.node("Mecanicas/PortaDoPorao") as Node2D).is_open, "a alavanca do porao fica atras da porta da placa")
	for nome: String in ["AlavancaC", "AlavancaA"]:
		await _gira(nome)
	verifica.check(trancas.abertas == 2 and not grade.is_open and not viveiro.aberto, "com duas trancas a grade segue fechada")
	await _gira("AlavancaA")
	verifica.check(trancas.abertas == 2, "a mesma alavanca nao conta duas vezes")
	await _gira("AlavancaB")
	verifica.check(trancas.abertas == 3 and grade.is_open and viveiro.revoando(), "com a terceira a grade e o teto abrem e as aves saem")
	verifica.check((mundo.node("Entidades/Revoada6") as Bando).estado != "preso", "e os bandos da revoada vao esperar o pato")


func _gira(nome: String) -> void:
	mundo.reset_player((mundo.node("Mecanicas/" + nome) as Node2D).position)
	await comandos.frames(30)


func _bando_espantado() -> void:
	print("-- a revoada: o Rei espanta um bando, o outro segura o pato")
	var marcado: Bando = mundo.node("Entidades/Revoada1")
	var outro: Bando = mundo.node("Entidades/Revoada2")
	var rei: ReiCacador = mundo.node("Entidades/CacadaNoCeu1")
	await _espera(func(): return marcado.estado == "pousado" and outro.estado == "pousado", LIMITE_DO_VOO)
	mundo.reset_player(marcado.position)
	await _espera(func(): return rei.estado == "aviso", LIMITE_DO_REI)
	verifica.check(rei._bando == marcado and is_equal_approx(marcado.position.x + 112.0, outro.position.x),
		"os dois voam juntos e a sombra marca o bando do pato")
	mundo.reset_player(outro.position)
	var vidas := Game.partida.player_lives
	verifica.check(await _espera(func(): return marcado.estado == "espantado", 200), "o mergulho espanta o bando marcado")
	await comandos.frames(5)
	verifica.check(outro.estado == "pousado" and Game.partida.player_lives == vidas and outro.leva_o_pato(),
		"no outro bando o pato segue sem dano")
	verifica.check(await _espera(func(): return marcado.estado == "pousado", 200), "e o bando espantado se junta de novo")
