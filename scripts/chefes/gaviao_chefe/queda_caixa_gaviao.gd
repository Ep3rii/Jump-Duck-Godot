class_name QuedaCaixaGaviao
extends RefCounted
## CAIXA ARREMESSADA no Rei Gaviao (caixa.gd -> gaviao_chefe.gd acerto_de_caixa): nao tira
## vida, ATORDOA. Vale no voo, aviso, mergulho, subida e nos 3 passos da investida (preparar,
## carga_aviso, investida); nas falas, na fuga do duelo, na transicao de etapa, ja atordoado ou
## caindo, nao. Acertado, ele despenca (estado "caindo": sem machucar e sem levar golpe, com um
## empurraozinho para o lado da caixa) ate o chao ou um ressalto e fica atordoado como depois da
## investida: a hora do pisao. Para nao virar laco infinito, so outra caixa o atordoa depois que
## ele volta a atacar (proximo aviso ou carga_aviso: caixa_pronta).

const Solids := preload("res://scripts/nucleo/solids.gd")

## Estados em que a caixa arremessada o atordoa (se caixa_pronta).
const ESTADOS_CAIXA_ATORDOA: Array[String] = ["voo", "aviso", "mergulho", "subida", "preparar",
	"carga_aviso", "investida"]
## Queda depois da caixa: gravidade, velocidade maxima e o empurrao para o lado da caixa.
const QUEDA_GRAVIDADE := 0.35
const QUEDA_MAX := 6.0
const QUEDA_EMPURRAO := 1.2
const QUEDA_ATRITO := 0.92

var _corpo: CorpoGaviao
var _ritmo: RitmoGaviao
var _solidos: Callable  # () -> Array: Solids.snapshot da fase
var _caixas: Callable  # () -> Array: as caixas (nao o seguram: cai por cima delas ate o piso)
var _tocar_som: Callable  # (nome: String) -> void
var _emitir_particulas: Callable  # (tipo: String, pos: Vector2, qtd: int, dir: Vector2) -> void


func _init(corpo: CorpoGaviao, ritmo: RitmoGaviao, solidos: Callable, caixas: Callable,
		tocar_som: Callable, emitir_particulas: Callable) -> void:
	_corpo = corpo
	_ritmo = ritmo
	_solidos = solidos
	_caixas = caixas
	_tocar_som = tocar_som
	_emitir_particulas = emitir_particulas


## A caixa pode atordoa-lo agora?
func caixa_atordoa() -> bool:
	return _corpo.hp > 0 and not _corpo.derrotado and _corpo.caixa_pronta \
		and _corpo.state in ESTADOS_CAIXA_ATORDOA


## A caixa arremessada encostou no corpo. NAO tira vida. Devolve o que a caixa deve fazer:
## "atordoou" = acertou e ele despenca atordoado (a caixa quica e cai);
## "quicou"   = bateu nele sem efeito (ja atordoado/caindo, ou caixa ainda nao liberada);
## ""         = atravessa (falas, fuga, transicao, espera: ele nao esta na luta).
func acerto_de_caixa(caixa: Caixa) -> String:
	if _corpo.hp <= 0 or _corpo.derrotado or _corpo.state in VidaGaviao.ESTADOS_SEM_GOLPE:
		return ""
	if not caixa_atordoa():
		return "quicou"
	_derrubar(_lado_da_caixa(caixa))
	return "atordoou"


## Despencando depois da caixa: cai com gravidade ate o chao da arena ou o topo de um ressalto
## (solido ou degrau fino); as caixas nao seguram (ele cai por cima delas ate o piso). Se a
## caixa o pegou com o corpo dentro de um ressalto (subindo atravessa), so o chao segura ate
## ele sair de dentro.
func passo_caindo() -> void:
	var snap: Array = _solidos.call()
	var caixas: Array = _caixas.call()
	_empurrar_de_lado(snap, caixas)
	_corpo.vel.y = minf(_corpo.vel.y + QUEDA_GRAVIDADE, QUEDA_MAX)
	var alvo := _corpo.chao - 8.0
	var passo := ceili(_corpo.vel.y)
	var dy := _corpo.vel.y / maxf(1.0, float(passo))
	for _k in passo:
		if _toca_ressalto(snap, caixas, dy, alvo):
			_encostar_no_ressalto(snap, caixas)
			_pousar_caido()
			return
		_corpo.posicao = Vector2(_corpo.posicao.x, minf(_corpo.posicao.y + dy, alvo))
		if _corpo.posicao.y >= alvo:
			_corpo.posicao.y = alvo
			_pousar_caido()
			return


## O lado do empurrao: para onde a caixa ia (ou, parada, para longe dela).
func _lado_da_caixa(caixa: Caixa) -> float:
	if caixa == null:
		return 1.0
	var vx: float = caixa.corpo.vel.x
	var lado := signf(vx) if vx != 0.0 else signf(_corpo.posicao.x - caixa.position.x)
	return 1.0 if lado == 0.0 else lado


## Acertado pela caixa: despenca (estado caindo) com um empurraozinho para o lado dela. Ao tocar
## o chao (ou um ressalto) fica atordoado (_pousar_caido).
func _derrubar(lado: float) -> void:
	_corpo.caixa_pronta = false
	_corpo.atordoado_por_caixa += 1
	_corpo.state = "caindo"
	_corpo.vel = Vector2(lado * QUEDA_EMPURRAO, 0.0)
	_corpo.hits_in_stun = 0
	_corpo.dir = -int(lado)  # a cabeca vira para o lado de onde a caixa veio
	_emitir_particulas.call("pena", _corpo.posicao + Vector2(0, -8), 6 + _corpo.golpes(), Vector2.ZERO)
	_emitir_particulas.call("brilho", _corpo.posicao + Vector2(-lado * 12.0, -10.0), 5, Vector2.ZERO)
	_tocar_som.call("crack")
	_tocar_som.call("rei_dor")


## Empurrao para o lado, parando nas paredes e nos solidos.
func _empurrar_de_lado(snap: Array, caixas: Array) -> void:
	_corpo.vel.x *= QUEDA_ATRITO
	if absf(_corpo.vel.x) < 0.05:
		_corpo.vel.x = 0.0
	if _corpo.vel.x == 0.0:
		return
	var x_min := _corpo.limite_esq + CorpoGaviao.MARGEM_PAREDE
	var x_max := _corpo.limite_dir - CorpoGaviao.MARGEM_PAREDE
	var nx := clampf(_corpo.posicao.x + _corpo.vel.x, x_min, x_max)
	var dentro_x := Solids.hits(snap, _corpo.caixa_do_mergulho(_corpo.posicao), caixas)
	if dentro_x or not Solids.hits(snap, _corpo.caixa_do_mergulho(Vector2(nx, _corpo.posicao.y)), caixas):
		_corpo.posicao.x = nx
	else:
		_corpo.vel.x = 0.0


## O proximo passo da queda pousa no topo de um ressalto? Com o corpo dentro de um, nao.
func _toca_ressalto(snap: Array, caixas: Array, dy: float, alvo: float) -> bool:
	if Solids.hits(snap, _corpo.caixa_do_mergulho(_corpo.posicao), caixas):
		return false
	var pe := roundf(_corpo.posicao.y) + 8.0
	var next := Vector2(_corpo.posicao.x, minf(_corpo.posicao.y + dy, alvo))
	return Solids.hits_pe(snap, _corpo.caixa_do_mergulho(next), pe, caixas)


## Desce de 1 em 1 px ate o pe encostar no topo do ressalto (no maximo 8 px).
func _encostar_no_ressalto(snap: Array, caixas: Array) -> void:
	_corpo.posicao.y = roundf(_corpo.posicao.y)
	var guarda := 0
	while guarda < 8 and not Solids.hits_pe(snap, _corpo.caixa_do_mergulho(_corpo.posicao + Vector2(0, 1)),
			roundf(_corpo.posicao.y) + 8.0, caixas):
		_corpo.posicao.y += 1.0
		guarda += 1


## Fim da queda da caixa: atordoado (o tempo do atordoado da investida; no duelo, DUELO_TONTO).
func _pousar_caido() -> void:
	_corpo.vel = Vector2.ZERO
	_corpo.state = "atordoado"
	_corpo.timer = _ritmo.tonto_depois_da_queda()
	_corpo.hits_in_stun = 0
	var d := float(_corpo.dir)
	_emitir_particulas.call("pouso", Vector2(_corpo.posicao.x - d * 30.0, _corpo.posicao.y + 7.0), 6,
		Vector2(-d * 1.0, 0.0))
	if _corpo.golpes() > 0:
		_emitir_particulas.call("pena", _corpo.posicao + Vector2(0, -10), 2 + floori(_corpo.golpes() / 2.0),
			Vector2.ZERO)
	_tocar_som.call("thud")
