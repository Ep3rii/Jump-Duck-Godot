class_name CicloJacare
extends RefCounted
## Maquina de estados do jacare gigante (mini-chefe da Fase 3). 5 golpes em 3 FASES DE VIDA
## (pedido 2026-12-13, CorpoJacare.fase_de_vida). Ciclo:
## 1. nadando: submerso, vai para baixo do pato (NadoJacare);
## 2. aviso: bolhas na superficie marcam o ponto; salto: pula da agua contra os troncos
##    (2 saltos por ciclo, 1 na fase 3); o salto que erra nao abre guarda;
## 3. fase 1: mordida presa no tronco (MordidaJacare): aviso do bote, bote e, se o pato escapou,
##    preso (ABERTURA). Fase 2: antes da mordida, a rabada com a onda (RabadaJacare). Fase 3:
##    mergulho fundo e investida pela superficie (InvestidaJacare); batendo num tronco ele fica
##    tonto (ABERTURA).
## Pisado numa abertura, mergulha ferido e o ciclo recomeca (VidaJacare); derrotado, desmaia
## (DesmaioJacare).
## A luta comeca pela arena (arena_chefe.gd, Mecanicas/ArenaChefe da fase 3): quando os portoes
## fecham ela chama comecar_luta(); se o pato reaparece fora, reiniciar_luta().

const DISPLAY_NAME := "JACARÉ GIGANTE"

var _corpo: CorpoJacare
var _nado: NadoJacare
var _mordida: MordidaJacare
var _vida: VidaJacare
var _desmaio: DesmaioJacare
var _rabada: RabadaJacare
var _investida: InvestidaJacare
var _partida: Partida
var _tocar_som: Callable  # (nome: String) -> void
var _achar_pato: Callable  # () -> Player (null sem pato)
var _fase_do_rugido := 1  # ruge ao comecar a luta e a cada fase de vida nova
var _rabada_feita := false  # fase 2: a rabada deste ciclo ja saiu (agora vem a mordida)


func _init(corpo: CorpoJacare, nado: NadoJacare, mordida: MordidaJacare, vida: VidaJacare,
		desmaio: DesmaioJacare, rabada: RabadaJacare, investida: InvestidaJacare) -> void:
	_corpo = corpo
	_nado = nado
	_mordida = mordida
	_vida = vida
	_desmaio = desmaio
	_rabada = rabada
	_investida = investida


func ligar(partida: Partida, tocar_som: Callable, achar_pato: Callable) -> void:
	_partida = partida
	_tocar_som = tocar_som
	_achar_pato = achar_pato


func passo() -> void:
	_corpo.contar_quadro()
	var p: Player = _achar_pato.call()
	if _corpo.carencia > 0:
		_corpo.carencia -= 1
	_passo_estado(p)
	if _corpo.water != null:
		_rabada.passo_onda(p)


## Os portoes da arena terminaram de fechar: comeca nadando para baixo do pato.
func comecar_luta() -> void:
	if _corpo.state != "espera" or _corpo.water == null:
		return
	_corpo.state = "nadando"
	_corpo.leaps_left = 2
	_nado.escolher_alvo_salto(_achar_pato.call())
	_partida.set_boss(DISPLAY_NAME, _corpo.hp, _corpo.max_hp)  # so os valores: o HUD nao desenha mais barra
	_fase_do_rugido = _corpo.fase_de_vida()
	_tocar_som.call("jacare_rugido")


## O pato reapareceu fora da arena (checkpoint): tudo como no inicio (o no confere antes se ele
## ja nao foi derrotado: desmaiado fica boiando ate o fim da fase).
func reiniciar() -> void:
	_mordida.solta_tronco()
	_corpo.state = "espera"
	_corpo.hp = _corpo.max_hp
	_corpo.posicao = _corpo.pos0
	if _corpo.water != null:
		_corpo.posicao.y = _corpo.surface() + CorpoJacare.DEEP
	_corpo.dir = -1
	_corpo.timer = 0
	_corpo.vy = 0.0
	_corpo.mouth = 0.0
	_mordida.acertou = false
	_corpo.carencia = 0
	_corpo.caindo_ferido = false
	_corpo.leaps_left = 2
	_rabada_feita = false
	_rabada.apagar_onda()
	_partida.clear_boss()


## Fim de um ataque (bote que acertou, preso ou tonto que passou, ferido): volta a nadar para os
## saltos do proximo ciclo (1 so na fase 3, que vai logo para a investida).
func restart_cycle(p: Node2D) -> void:
	_mordida.solta_tronco()
	_corpo.state = "nadando"
	_corpo.mouth = 0.0
	_mordida.acertou = false
	_rabada_feita = false
	_corpo.leaps_left = 1 if _corpo.fase_de_vida() == 3 else 2
	_nado.escolher_alvo_salto(p)


## Usado pelos testes para pular direto para um estado. "mordida_aviso", "mordida" e "preso"
## escolhem antes o tronco mais perto do pato (como no ciclo). "mordida_aviso" fica onde ele
## emerge (target_x, BITE_REACH antes da ponta); "mordida" e "preso" ja ficam no fim do bote
## (bite_x), com a boca na ponta do tronco ("mordida" fecha no proximo quadro, "preso" crava).
func force_state(s: String, frames := 999) -> void:
	if s == "dor":
		s = "preso"  # nome antigo (o estado "dor de dente" virou a mordida presa no tronco)
	_corpo.carencia = 0
	_mordida.solta_tronco()  # saindo de um preso: o tronco mordido volta a boiar
	if s in ["mordida_aviso", "mordida", "preso"]:
		_mordida.pick_bite_spot(_achar_pato.call())
		_corpo.dir = _mordida.bite_dir
		_corpo.posicao.x = _corpo.target_x if s == "mordida_aviso" else _mordida.bite_x
	if s == "rabada":
		_rabada.comecar(_achar_pato.call())
		return
	if s == "mergulho":
		_investida.comecar_mergulho(_achar_pato.call())
		_corpo.timer = mini(frames, InvestidaJacare.MERGULHO_TIME)
		return
	_corpo.state = s
	_corpo.timer = frames
	if s == "mordida_aviso" or s == "mordida":
		_corpo.posicao.y = _corpo.surface()
		_mordida.acertou = false
		if s == "mordida":
			_corpo.mouth = 1.0
	elif s == "preso":
		_mordida.prende()
		_corpo.timer = frames


func _passo_estado(p: Player) -> void:
	match _corpo.state:
		"espera":
			pass  # quem acorda o chefe e a arena (comecar_luta)
		"desmaio":
			_desmaio.passo_desmaio()
		"desmaiado":
			_desmaio.passo_desmaiado()
		"nadando":
			_passo_nadando()
		"aviso":
			_passo_aviso(p)
		"salto":
			_passo_salto(p)
		"mordida_aviso":
			_mordida.passo_aviso()
		"mordida":
			_passo_mordida(p)
		"preso":
			_passo_preso(p)
		"tonto":
			_passo_tonto(p)
		"rabada":
			_passo_rabada()
		"mergulho":
			if _investida.passo_mergulho():
				_investida.comecar_investida()
		"investida":
			if _investida.passo_investida():
				restart_cycle(p)
		"ferido":
			_passo_ferido(p)


func _passo_nadando() -> void:
	if _nado.passo_nadando():
		_atacar()


func _passo_aviso(p: Player) -> void:
	if _corpo.timer <= 0:
		_nado.start_leap(p)


func _passo_salto(p: Player) -> void:
	if _nado.passo_salto():
		_escolher_proximo_alvo(p)


## Tonto (bateu no tronco): passou o tempo, solta o tronco e recomeca o ciclo.
func _passo_tonto(p: Player) -> void:
	if not _mordida.passo_tonto():
		return
	restart_cycle(p)
	_corpo.carencia = MordidaJacare.SOLTOU_TIME  # afundando: nao machuca quem pisou e ficou em cima


## Acabou a rabada: volta a nadar ate a ponta do tronco do bote (a mordida vem em seguida).
func _passo_rabada() -> void:
	if not _rabada.passo():
		return
	_corpo.state = "nadando"
	_corpo.mouth = 0.0


func _passo_mordida(p: Player) -> void:
	if _mordida.passo_mordida(p):
		restart_cycle(p)


func _passo_preso(p: Player) -> void:
	if not _mordida.passo_preso():
		return
	restart_cycle(p)
	_corpo.carencia = MordidaJacare.SOLTOU_TIME  # mergulhando: nao machuca quem ficou na ponta


func _passo_ferido(p: Player) -> void:
	if not _vida.passo_ferido():
		return
	restart_cycle(p)
	if _corpo.fase_de_vida() != _fase_do_rugido:
		_fase_do_rugido = _corpo.fase_de_vida()
		_tocar_som.call("jacare_rugido")


## Chegou embaixo do alvo: mais um salto (bolhas de aviso) ou, sem saltos, o ataque da fase de
## vida: fase 1 o bote, fase 2 a rabada e depois o bote, fase 3 o mergulho e a investida.
func _atacar() -> void:
	if _corpo.leaps_left > 0:
		_nado.comecar_aviso()
		return
	var fase := _corpo.fase_de_vida()
	var p: Player = _achar_pato.call()
	if fase == 3:
		_investida.comecar_mergulho(p)
		return
	if fase == 2 and not _rabada_feita:
		_rabada_feita = true
		_rabada.comecar(p)
		return
	_mordida.comecar_aviso()


## Caiu do salto: mira o proximo salto ou, sem saltos, a ponta do tronco do bote.
func _escolher_proximo_alvo(p: Player) -> void:
	if _corpo.leaps_left > 0:
		_nado.escolher_alvo_salto(p)
	else:
		_mordida.pick_bite_spot(p)
