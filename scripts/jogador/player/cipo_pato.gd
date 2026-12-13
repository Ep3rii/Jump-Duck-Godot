class_name CipoPato
extends RefCounted
## Cipo (grupo "escalavel"): CIMA agarra, CIMA/BAIXO sobem e descem, PULO solta. Carregando
## caixa nao agarra.

const CLIMB_SPEED := 1.0  # subindo/descendo cipo

var _corpo: CorpoPato
var _colisao: ColisaoPato
var _movimento: MovimentoPato
var _entrada: EntradaPato
var _listar_grupo: Callable  # (grupo: StringName) -> Array[Node]
var _tocar_som: Callable  # (nome: String) -> void


func _init(corpo: CorpoPato, colisao: ColisaoPato, movimento: MovimentoPato,
		entrada: EntradaPato, listar_grupo: Callable, tocar_som: Callable) -> void:
	_corpo = corpo
	_colisao = colisao
	_movimento = movimento
	_entrada = entrada
	_listar_grupo = listar_grupo
	_tocar_som = tocar_som


## Escalando (ou comecando a escalar) neste quadro? Devolve true se tratou o movimento.
func passo() -> bool:
	var cipo := _cipo_ao_alcance()
	if cipo == null:
		_corpo.climbing = false
		return false
	if not _corpo.climbing and not _quer_agarrar(cipo):
		return false
	_corpo.climbing = true
	_corpo.pulos = 2
	_corpo.fall_start_y = -1.0
	_ir_para_o_meio(cipo)
	if _entrada.pulo_agora:
		_pular_do_cipo()
		return true
	_subir_ou_descer(cipo.top_y())
	_colisao.virar(_corpo.move)
	return true


## grow: conta tambem o cipo logo abaixo do pe (no topo o pe so encosta na ponta do cipo).
func _cipo_ao_alcance() -> Node2D:
	if _corpo.carrying != null:
		return null
	var m := _colisao.mascara_atual()
	if _corpo.climbing or _entrada.baixo:
		m = m.grow_side(SIDE_BOTTOM, 1.0)
	for cipo: Node2D in _listar_grupo.call(&"escalavel"):
		if m.intersects(cipo.get_rect()):
			return cipo
	return null


## CIMA agarra; BAIXO agarra no ar ou em pe no topo (para descer).
func _quer_agarrar(cipo: Node2D) -> bool:
	if _entrada.cima:
		return true
	if not _entrada.baixo:
		return false
	var no_topo: bool = _corpo.posicao.y <= cipo.top_y()
	return not _colisao.no_chao() or no_topo


## Sem andar para os lados, o pato vai para o meio do cipo (na beira do penhasco ele agarra
## ainda meio em cima do chao, que impediria a descida).
func _ir_para_o_meio(cipo: Node2D) -> void:
	var meio: float = cipo.get_rect().get_center().x
	var falta := meio - _corpo.posicao.x
	if _corpo.move != 0 or absf(falta) <= 0.5:
		return
	var passo_x := signf(falta) * minf(1.0, absf(falta))
	if not _colisao.place_meeting(_corpo.posicao.x + passo_x, _corpo.posicao.y):
		_corpo.posicao.x += passo_x


func _pular_do_cipo() -> void:
	_corpo.climbing = false
	_corpo.spdv = CorpoPato.SPD_PULO
	_corpo.pulos = 1
	_tocar_som.call("jump")
	_movimento.move_y()


## No topo o pe para na altura do topo do cipo.
func _subir_ou_descer(topo: float) -> void:
	_corpo.spdv = (int(_entrada.baixo) - int(_entrada.cima)) * CLIMB_SPEED
	if _corpo.posicao.y + _corpo.spdv < topo:
		_corpo.spdv = topo - _corpo.posicao.y
	_movimento.move_y()
