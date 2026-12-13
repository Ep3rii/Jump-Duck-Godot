class_name CicloJacare
extends RefCounted
## Maquina de estados do jacare gigante (mini-chefe da Fase 3). Ciclo (vale para os 5 golpes):
## 1. nadando: submerso, vai para baixo do pato (NadoJacare);
## 2. aviso: bolhas na superficie marcam o ponto; salto: pula da agua contra as plataformas
##    (de 2 a 4 saltos por ciclo, mais saltos com menos vida);
##    um salto que erra o pato deixa ele tonto 2 s (MordidaJacare.atordoar) antes do proximo;
## 3. mordida presa no tronco (MordidaJacare): aviso do bote, bote e, se o pato escapou, preso.
## Pisado, mergulha ferido e o ciclo recomeca (VidaJacare); derrotado, desmaia (DesmaioJacare).
## A luta comeca pela arena (arena_chefe.gd, Mecanicas/ArenaChefe da fase 3): quando os portoes
## fecham ela chama comecar_luta(); se o pato reaparece fora, reiniciar_luta().

const DISPLAY_NAME := "JACARÉ GIGANTE"

var _corpo: CorpoJacare
var _nado: NadoJacare
var _mordida: MordidaJacare
var _vida: VidaJacare
var _desmaio: DesmaioJacare
var _partida: Partida
var _tocar_som: Callable  # (nome: String) -> void
var _achar_pato: Callable  # () -> Player (null sem pato)
var _salto_acertou := false  # o corpo do salto em curso encostou no pato


func _init(corpo: CorpoJacare, nado: NadoJacare, mordida: MordidaJacare, vida: VidaJacare,
		desmaio: DesmaioJacare) -> void:
	_corpo = corpo
	_nado = nado
	_mordida = mordida
	_vida = vida
	_desmaio = desmaio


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


## Os portoes da arena terminaram de fechar: comeca nadando para baixo do pato.
func comecar_luta() -> void:
	if _corpo.state != "espera" or _corpo.water == null:
		return
	_corpo.state = "nadando"
	_corpo.leaps_left = 2
	_nado.escolher_alvo_salto(_achar_pato.call())
	_partida.set_boss(DISPLAY_NAME, _corpo.hp, _corpo.max_hp)  # so os valores: o HUD nao desenha mais barra
	_tocar_som.call("splash")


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
	_partida.clear_boss()


## Fim de um ataque (bote que acertou, preso que soltou, ferido): volta a nadar, com mais saltos
## quanto menos vida.
func restart_cycle(p: Node2D) -> void:
	_mordida.solta_tronco()
	_corpo.state = "nadando"
	_corpo.mouth = 0.0
	_mordida.acertou = false
	_corpo.leaps_left = 2 + int((_corpo.max_hp - _corpo.hp) / 2.0)  # mais saltos com menos vida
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
		"ferido":
			_passo_ferido(p)


func _passo_nadando() -> void:
	if _nado.passo_nadando():
		_atacar()


func _passo_aviso(p: Player) -> void:
	if _corpo.timer <= 0:
		_salto_acertou = false
		_nado.start_leap(p)


func _passo_salto(p: Player) -> void:
	if p != null and _corpo.mascara().intersects(p.get_mask()):
		_salto_acertou = true
	if not _nado.passo_salto():
		return
	if not _salto_acertou:
		_mordida.atordoar()
		return
	_escolher_proximo_alvo(p)


func _passo_tonto(p: Player) -> void:
	if not _mordida.passo_tonto():
		return
	_corpo.state = "nadando"
	_corpo.carencia = MordidaJacare.SOLTOU_TIME  # afundando: nao machuca quem pisou e ficou em cima
	_escolher_proximo_alvo(p)


func _passo_mordida(p: Player) -> void:
	if _mordida.passo_mordida(p):
		restart_cycle(p)


func _passo_preso(p: Player) -> void:
	if not _mordida.passo_preso():
		return
	restart_cycle(p)
	_corpo.carencia = MordidaJacare.SOLTOU_TIME  # mergulhando: nao machuca quem ficou na ponta


func _passo_ferido(p: Player) -> void:
	if _vida.passo_ferido():
		restart_cycle(p)


## Chegou embaixo do alvo: mais um salto (bolhas de aviso) ou, sem saltos, o aviso do bote.
func _atacar() -> void:
	if _corpo.leaps_left > 0:
		_nado.comecar_aviso()
	else:
		_mordida.comecar_aviso()


## Caiu do salto: mira o proximo salto ou, sem saltos, a ponta do tronco do bote.
func _escolher_proximo_alvo(p: Player) -> void:
	if _corpo.leaps_left > 0:
		_nado.escolher_alvo_salto(p)
	else:
		_mordida.pick_bite_spot(p)
