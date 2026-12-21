class_name InvestidaGaviao
extends RefCounted
## Investida do Rei Gaviao, depois da serie de mergulhos: desce ate a parede do lado oposto ao
## pato (preparar), raspa as garras (carga_aviso) e atravessa a arena rente ao chao (pule por
## cima ou suba num ressalto)... e bate na parede da torre: fica atordoado no chao.

const Solids := preload("res://scripts/nucleo/solids.gd")

var _corpo: CorpoGaviao
var _ritmo: RitmoGaviao
var _solidos: Callable  # () -> Array: Solids.snapshot da fase
var _tocar_som: Callable  # (nome: String) -> void
var _emitir_particulas: Callable  # (tipo: String, pos: Vector2, qtd: int, dir: Vector2) -> void


func _init(corpo: CorpoGaviao, ritmo: RitmoGaviao, solidos: Callable, tocar_som: Callable,
		emitir_particulas: Callable) -> void:
	_corpo = corpo
	_ritmo = ritmo
	_solidos = solidos
	_tocar_som = tocar_som
	_emitir_particulas = emitir_particulas


## Fim do voo sem mergulhos: vai para perto da parede do lado oposto ao pato.
func preparar(p: Node2D) -> void:
	_corpo.state = "preparar"
	var side := -1.0 if (p != null and p.position.x > _corpo.meio_da_arena()) else 1.0
	var x_esq := _corpo.limite_esq + CorpoGaviao.MARGEM_PAREDE + 8.0
	var x_dir := _corpo.limite_dir - CorpoGaviao.MARGEM_PAREDE - 8.0
	_corpo.alvo = Vector2(x_esq if side < 0 else x_dir, _ritmo.charge_y())


func passo_preparar() -> void:
	_corpo.dir = 1 if _corpo.alvo.x > _corpo.posicao.x else -1
	_corpo.posicao = _corpo.posicao.move_toward(_corpo.alvo, 3.0)
	if _corpo.posicao.distance_to(_corpo.alvo) >= 1.0:
		return
	_corpo.state = "carga_aviso"
	_corpo.timer = _ritmo.charge_warn()
	_corpo.comecar_ataque()
	_corpo.dir = 1 if _corpo.posicao.x < _corpo.meio_da_arena() else -1
	_tocar_som.call("rei_garras")


## Raspando as garras no chao: no fim do aviso dispara para o outro lado.
func passo_carga_aviso() -> void:
	if _corpo.timer > 0:
		return
	_corpo.state = "investida"
	_corpo.vel = Vector2(_corpo.dir * _ritmo.charge_speed(), 0)
	_tocar_som.call("swoop")


func passo_investida() -> void:
	var snap: Array = _solidos.call()
	var next := _corpo.posicao + _corpo.vel
	var na_parede := next.x < _corpo.limite_esq + CorpoGaviao.MARGEM_PAREDE \
		or next.x > _corpo.limite_dir - CorpoGaviao.MARGEM_PAREDE
	if na_parede or Solids.hits(snap, _corpo.mascara_em(next)):
		_bater(na_parede)
		return
	_corpo.posicao = next


## Bateu na parede da torre (ou numa caixa no caminho): atordoado no chao.
func _bater(na_parede: bool) -> void:
	if na_parede:
		var x_esq := _corpo.limite_esq + CorpoGaviao.MARGEM_PAREDE
		_corpo.posicao.x = x_esq if _corpo.vel.x < 0.0 else _corpo.limite_dir - CorpoGaviao.MARGEM_PAREDE
	_corpo.posicao.y = _corpo.chao - 8.0
	_corpo.state = "atordoado"
	_corpo.timer = _ritmo.stun_time()
	_corpo.hits_in_stun = 0
	_soltar_pedrinhas_e_poeira()
	_tocar_som.call("thud")
	_tocar_som.call("crack")


## Pedrinhas da parede e poeira no chao. O no Particulas (z_index -440) desenha NA FRENTE das
## Entidades e dos portoes, entao a poeira so sai atras do corpo caido, a 34 px do centro (a
## cauda vai ate ~24 px) e empurrada para longe dele.
func _soltar_pedrinhas_e_poeira() -> void:
	var x := _corpo.posicao.x
	var d := float(_corpo.dir)
	_emitir_particulas.call("pedrinha", Vector2(x + d * 24.0, _corpo.chao - 2.0), 12, Vector2(d * 1.6, 0.0))
	_emitir_particulas.call("pouso", Vector2(x - d * 34.0, _corpo.chao - 1.0), 4, Vector2(-d * 1.0, 0.0))
	if _corpo.golpes() > 0:  # ferido, a pancada arranca mais penas
		_emitir_particulas.call("pena", _corpo.posicao + Vector2(0, -10), 2 + floori(_corpo.golpes() / 2.0),
			Vector2.ZERO)
