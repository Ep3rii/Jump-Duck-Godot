class_name CargaPato
extends RefCounted
## Caixas (D1/D2): andando contra uma, o pato a empurra; X/J pega a da frente e, carregando,
## arremessa (com BAIXO, pousa na frente).

const PUSH_SPEED := 1.0  # velocidade andando contra uma caixa
## Faixa (px) depois da mascara em que uma caixa conta como "na frente" para pegar.
const ALCANCE_PEGAR := 4.0

var _corpo: CorpoPato
var _colisao: ColisaoPato
var _arte: ArtePato
var _entrada: EntradaPato
var _listar_grupo: Callable  # (grupo: StringName) -> Array[Node]
var _tocar_som: Callable  # (nome: String) -> void
var _levantar: Callable  # (caixa: Caixa) -> void: a caixa passa a seguir o pato


func _init(corpo: CorpoPato, colisao: ColisaoPato, arte: ArtePato, entrada: EntradaPato,
		listar_grupo: Callable, tocar_som: Callable, levantar: Callable) -> void:
	_corpo = corpo
	_colisao = colisao
	_arte = arte
	_entrada = entrada
	_listar_grupo = listar_grupo
	_tocar_som = tocar_som
	_levantar = levantar


## Andando contra uma caixa parada (ou a carroca da fase 2): anda mais devagar e a empurra.
func empurrar_caixas() -> void:
	var pos := _corpo.posicao
	var sonda := _colisao.mascara(pos.x + _corpo.spdh, pos.y)
	for caixa: Caixa in _listar_grupo.call(&"caixa"):
		if caixa.corpo.state == "idle" and sonda.intersects(caixa.get_rect()):
			_corpo.spdh = signf(_corpo.spdh) * PUSH_SPEED
			caixa.push(_corpo.spdh)
			_arte.empurrando = true
	for carroca: Carroca in _listar_grupo.call(&"carroca"):
		var passo := signf(_corpo.spdh) * PUSH_SPEED
		if sonda.intersects(carroca.get_rect()) and carroca.empurrar(passo):
			_corpo.spdh = passo
			_arte.empurrando = true


## X/J: pega a caixa da frente; carregando, arremessa (com BAIXO, pousa na frente).
func tratar_botao() -> void:
	if not _entrada.pegar_agora:
		return
	if _corpo.carrying != null:
		_arremessar()
		return
	var caixa := _caixa_ao_alcance()
	if caixa == null:
		return
	if not caixa.is_free_at(_corpo.posicao + Caixa.CARRY_OFFSET):
		_tocar_som.call("denied")  # sem espaco acima da cabeca
		return
	_levantar.call(caixa)
	_corpo.carrying = caixa
	_tocar_som.call("pickup")


## Solta a caixa onde ela esta (dano, agua, cenas).
func soltar() -> void:
	if _corpo.carrying != null and is_instance_valid(_corpo.carrying):
		_corpo.carrying.drop()
	_corpo.carrying = null


## Reapareceu no checkpoint carregando: a caixa volta para onde comecou.
func devolver_ao_inicio() -> void:
	if _corpo.carrying != null and is_instance_valid(_corpo.carrying):
		_corpo.carrying.reset_to_start()
	_corpo.carrying = null


func _arremessar() -> void:
	if _corpo.carrying.release(_corpo.xscale, _entrada.baixo):
		_corpo.carrying = null
		return
	_tocar_som.call("denied")


## Caixa encostada na frente do pato (faixa de 4 px depois da mascara).
func _caixa_ao_alcance() -> Caixa:
	var m := _colisao.mascara_atual()
	var zona := Rect2(m.end.x, m.position.y, ALCANCE_PEGAR, m.size.y)
	if _corpo.xscale < 0:
		zona = Rect2(m.position.x - ALCANCE_PEGAR, m.position.y, ALCANCE_PEGAR, m.size.y)
	for caixa: Caixa in _listar_grupo.call(&"caixa"):
		if caixa.corpo.state == "idle" and zona.intersects(caixa.get_rect()):
			return caixa
	return null
