class_name MordidaJacare
extends RefCounted
## MORDIDA PRESA NO TRONCO do jacare gigante: ele escolhe o tronco do pato (o tronco em que o
## pato esta, ou o mais perto dele) e a ponta desse tronco do lado do pato, nada submerso ate ali
## e faz o aviso (mordida_aviso, BITE_WARN_TIME = 0,9 s): bolhas em cima da cabeca, sobe ate a
## superficie com a boca abrindo. Entao da o bote (mordida): avanca BITE_REACH e fecha a boca na
## ponta do tronco. Se o pato ainda esta no tronco (ou encostado na bocarra), leva dano normal e
## o jacare solta e mergulha (recomeca o ciclo). Se o pato pulou fora a tempo, a boca CRAVA NA
## MADEIRA: preso (PRESO_TIME, ~4 s) se debatendo, puxando o tronco (tronco.mordido(true): ele
## afunda e treme), com estrelinhas de atordoado. Preso ele NAO machuca quem encosta: a hora
## facil do pisao. Acabou o tempo, solta o tronco e recomeca o ciclo (SOLTOU_TIME quadros sem
## machucar enquanto mergulha).
##
## TONTO (fase de vida 3, InvestidaJacare): a investida bateu num tronco; ele fica tonto
## (TONTO_TIME) na ponta dele, se debatendo como no preso, sem machucar e pisavel; o tronco treme
## e afunda como mordido. As duas aberturas do pisao sao o preso e o tonto (VidaJacare).

const BITE_WARN_TIME := 54  # 0,9 s de aviso antes do bote (bolhas + boca abrindo)
const BITE_TIME := 10  # bote: avanca e fecha a boca
const MORDEU_TIME := 18  # acertou o pato: segura a boca fechada um instante e mergulha
const PRESO_TIME := 240  # boca cravada no tronco (4 s; menos 15 quadros a cada golpe levado)
## Preso: a barriga fica PRESO_DEPTH px abaixo da origem do tronco (a superficie dele); com isso
## a maxila passa por cima da madeira e a mandibula por baixo (arte: VAO_PRESO / LIFT_PRESO em
## tools/arte/revisao_32_jacare.py).
const PRESO_DEPTH := 8.0
const BITE_REACH := 10.0  # o bote avanca ate 10 px
const BITE_SPEED := 4.0
## Do pivo ate a coluna da arte em que fica a ponta do tronco mordido (VAO_PRESO - PIVO.x).
const PRESO_ALCANCE := 27.0
## Depois de soltar o tronco (fim do preso), quadros sem machucar enquanto ele mergulha: o pivo
## esta a 27 px da ponta e a mascara (HALF_W 30) entra 3 px no tronco em que o pato pode estar.
const SOLTOU_TIME := 20
const TONTO_TIME := 150  # 2,5 s atordoado depois de bater num tronco

## O tronco escolhido (null = sem tronco na agua: morde a agua do lado do pato), o x final do
## bote (pivo com a boca na ponta do tronco), para onde ele olha no bote e se o bote pegou o pato.
var tronco: TroncoBoiando = null
var bite_x: float = 0.0
var bite_dir: int = 1
var acertou: bool = false

var _corpo: CorpoJacare
var _tocar_som: Callable  # (nome: String) -> void
var _emitir_particulas: Callable  # (tipo: String, pos: Vector2, qtd: int) -> void
var _listar_troncos: Callable  # () -> Array: os nos do grupo "tronco_boiando" (TroncoBoiando)


func _init(corpo: CorpoJacare, tocar_som: Callable, emitir_particulas: Callable,
		listar_troncos: Callable) -> void:
	_corpo = corpo
	_tocar_som = tocar_som
	_emitir_particulas = emitir_particulas
	_listar_troncos = listar_troncos


## Escolhe o tronco do bote (o do pato ou o mais perto dele) e a ponta do lado do pato: bite_x
## e o pivo com a boca cravada na ponta; target_x e onde ele emerge (BITE_REACH antes, para o
## bote). Uma ponta sem espaco na agua para o corpo (colada na margem) troca pela outra.
func pick_bite_spot(p: Node2D) -> void:
	tronco = null
	var px := p.position.x if p != null else _corpo.posicao.x
	var melhor := _tronco_mais_perto(px)
	if melhor == null:
		# sem tronco: morde do lado do pato, como se houvesse uma ponta de tronco ali
		_mirar(1 if px > _corpo.posicao.x else -1, px, PRESO_ALCANCE + 6.0)
		return
	tronco = melhor
	var ponta := _ponta_com_espaco(melhor.get_rect(), px)
	_mirar(ponta[1], ponta[0], PRESO_ALCANCE)


## Chegou do lado da ponta do tronco: vira para ela e comeca o aviso do bote.
func comecar_aviso() -> void:
	_corpo.dir = bite_dir
	_corpo.state = "mordida_aviso"
	_corpo.timer = BITE_WARN_TIME
	acertou = false
	_tocar_som.call("jacare_rosnado")


## Sobe ate a superficie com a boca abrindo (bolhas em cima da cabeca); no fim, o bote.
func passo_aviso() -> void:
	_corpo.posicao.y = move_toward(_corpo.posicao.y, _corpo.surface(), 0.6)
	_corpo.mouth = clampf(1.0 - float(_corpo.timer) / BITE_WARN_TIME, 0.0, 1.0)
	if _corpo.timer > 0:
		return
	_corpo.posicao.y = _corpo.surface()
	_corpo.state = "mordida"
	_corpo.timer = BITE_TIME
	_corpo.mouth = 1.0
	_tocar_som.call("bite")


## O bote. Devolve true quando o ciclo recomeca (pegou o pato e ja segurou a boca fechada).
func passo_mordida(p: Player) -> bool:
	if acertou:
		# pegou o pato: segura a boca fechada e depois mergulha
		_corpo.mouth = 0.0
		return _corpo.timer <= 0
	_corpo.posicao.x = move_toward(_corpo.posicao.x, bite_x, BITE_SPEED)
	if absf(_corpo.posicao.x - bite_x) < 0.5 or _corpo.timer <= 0:
		_fecha_boca(p)
	return false


## Preso no tronco. Devolve true quando acaba o tempo e ele solta (o ciclo recomeca).
func passo_preso() -> bool:
	_corpo.posicao.y = preso_y()
	if _corpo.timer > 0:
		return false
	solta_tronco()
	var x := _corpo.posicao.x + CorpoJacare.FOCINHO_X * 0.5 * _corpo.dir
	_emitir_particulas.call("respingo", Vector2(x, _corpo.water.surface_y()), 6)
	return true


## Bateu no tronco (null = em nada): fica tonto na superficie, o tronco treme e afunda.
func atordoar(batido: TroncoBoiando = null) -> void:
	tronco = batido
	_corpo.state = "tonto"
	_corpo.timer = TONTO_TIME
	_corpo.mouth = 0.0
	if _tronco_valido():
		tronco.mordido(true)
	_corpo.posicao.y = preso_y()
	_tocar_som.call("stomp")
	_tocar_som.call("jacare_gemido")


## Tonto. Devolve true quando passa (volta a nadar).
func passo_tonto() -> bool:
	_corpo.posicao.y = preso_y()
	return _corpo.timer <= 0


## Crava a boca no tronco escolhido (preso).
func prende() -> void:
	_corpo.state = "preso"
	_corpo.timer = PRESO_TIME - 15 * _corpo.dano()
	_corpo.mouth = 1.0
	if not _tronco_valido():
		_corpo.posicao.y = _corpo.surface()
		_tocar_som.call("stomp")
		return
	tronco.mordido(true)
	_corpo.posicao.y = preso_y()
	_tocar_som.call("stomp")


func solta_tronco() -> void:
	if _tronco_valido():
		tronco.mordido(false)


## Altura da barriga presa no tronco (acompanha o tronco afundando e tremendo).
func preso_y() -> float:
	if _tronco_valido():
		return tronco.position.y + PRESO_DEPTH
	return _corpo.surface()


## Linha (y do mundo) do pe do pato em pe no tronco mordido (o topo do tronco): a camada da
## frente do preso so desenha dela para baixo. Sem tronco, a linha d'agua (nao desenha nada).
func y_pe_tronco() -> float:
	if _tronco_valido():
		return tronco.get_rect().position.y
	return _corpo.water.surface_y() if _corpo.water != null else _corpo.posicao.y


## Troncos boiando neste lago.
func troncos() -> Array[TroncoBoiando]:
	var r := _corpo.water.get_rect()
	var out: Array[TroncoBoiando] = []
	for t: TroncoBoiando in _listar_troncos.call():
		var tr := t.get_rect()
		var no_lago: bool = tr.end.x > r.position.x and tr.position.x < r.end.x
		if no_lago and absf(t.position.y - _corpo.water.surface_y()) <= 8.0:
			out.append(t)
	return out


func _tronco_valido() -> bool:
	return tronco != null and is_instance_valid(tronco)


func _tronco_mais_perto(px: float) -> TroncoBoiando:
	var melhor: TroncoBoiando = null
	var melhor_d := INF
	for t in troncos():
		var tr := t.get_rect()
		var d: float = 0.0 if t.pato_em_cima() else absf(clampf(px, tr.position.x, tr.end.x) - px)
		if d < melhor_d:
			melhor_d = d
			melhor = t
	return melhor


## Pontas do tronco [x da ponta, lado para onde ele olha]: a do lado do pato primeiro; fica com
## a primeira em que o corpo cabe na agua.
func _ponta_com_espaco(r: Rect2, px: float) -> Array:
	# pontas: esquerda (jacare a esquerda olhando para a direita) e direita
	var opcoes := [[r.position.x, 1], [r.end.x, -1]]
	if absf(px - r.end.x) < absf(px - r.position.x):
		opcoes.reverse()
	for o: Array in opcoes:
		var bx: float = o[0] - PRESO_ALCANCE * o[1]
		if is_equal_approx(_corpo.clamp_x(bx), bx):
			return o
	return opcoes[0]


## Vira para 'lado' e marca o fim do bote ('alcance' antes de ponta_x) e onde emergir.
func _mirar(lado: int, ponta_x: float, alcance: float) -> void:
	_corpo.dir = lado
	bite_dir = lado
	bite_x = _corpo.clamp_x(ponta_x - alcance * lado)
	_corpo.target_x = _corpo.clamp_x(bite_x - BITE_REACH * lado)


## Fim do bote: a boca fecha na ponta do tronco. Pegou o pato (ainda no tronco ou encostado na
## bocarra): dano normal e ele solta. Senao crava na madeira e fica preso.
func _fecha_boca(p: Player) -> void:
	_corpo.posicao.x = bite_x
	var pegou := _pegou_o_pato(p)
	var x := _corpo.posicao.x + CorpoJacare.FOCINHO_X * 0.7 * _corpo.dir
	_emitir_particulas.call("respingo", Vector2(x, _corpo.water.surface_y()), 8)
	if not pegou:
		prende()
		return
	acertou = true
	_corpo.timer = MORDEU_TIME
	_corpo.mouth = 0.0
	p.dano.tomar_dano(_corpo.posicao.x)


func _pegou_o_pato(p: Player) -> bool:
	if p == null or not is_instance_valid(p) or p.corpo.player_state != "alive":
		return false
	if _tronco_valido() and tronco.pato_em_cima():
		return true
	return _boca_rect().intersects(p.get_mask())


## Retangulo da bocarra fechando (do comeco da cabeca ate a ponta do focinho).
func _boca_rect() -> Rect2:
	var x0 := _corpo.posicao.x + CorpoJacare.CABECA_X * _corpo.dir
	var x1 := _corpo.posicao.x + CorpoJacare.FOCINHO_X * _corpo.dir
	var y0 := _corpo.water.surface_y() - 16.0
	return Rect2(minf(x0, x1), y0, absf(x1 - x0), 22.0)
