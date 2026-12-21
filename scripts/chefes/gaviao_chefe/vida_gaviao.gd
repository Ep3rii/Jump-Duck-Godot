class_name VidaGaviao
extends RefCounted
## Pisao, golpes e etapas do Rei Gaviao.
##
## O PISAO VALE ate no meio do ataque (mergulho, queda, preparar, raspar as garras, investida):
## tira 1, ele pisca (sem machucar) e o ataque e interrompido -- recua para o alto (recuar). No
## maximo 1 golpe por ataque fora do atordoado (golpe_no_ataque, zerado so no proximo
## aviso/carga_aviso). Atordoado ele aguenta 2 pisoes (HITS_PER_STUN) e levanta voo. Pairando no
## alto (voo, aviso, subida) ele NAO e pisavel: pular nele por baixo ou de um ressalto machuca o
## pato (senao a luta final virava malabarismo: do ressalto o pulo duplo alcanca e o quique caia
## nele de novo a cada ~50 quadros). Tambem nao conta nas falas, na fuga do duelo e na transicao.
## Com 5 de vida perdida passa para a etapa 2 (grita, pisca vermelho, deixa cair um coracao).
##
## Sem barra de vida: o dano aparece no proprio gaviao e se acumula (nivel_dano escolhe a linha
## da tira: topete arrepiado, penas faltando, olho roxo, cores apagadas, falhas de pele) e cada
## golpe solta um punhado de penas.

const STAGE_HP := 5
const HITS_PER_STUN := 2
const TRANSITION_TIME := 100
const VidaScene := preload("res://scenes/vida.tscn")
## Estados em que ele nao leva golpe: fora da luta (espera), falas, fuga do duelo e a transicao
## de etapa (grito da furia).
const ESTADOS_SEM_GOLPE: Array[String] = ["espera", "fala", "fuga", "transicao"]
## Estados pairando no alto: nao e pisavel (so machuca quem encosta). O pisao vale nos ataques.
const ESTADOS_NO_ALTO: Array[String] = ["voo", "aviso", "subida"]

var _corpo: CorpoGaviao
var _ritmo: RitmoGaviao
var _partida: Partida
var _tocar_som: Callable  # (nome: String) -> void
var _emitir_particulas: Callable  # (tipo: String, pos: Vector2, qtd: int, dir: Vector2) -> void
var _adicionar_ao_pai: Callable  # (no: Node) -> void: poe o coracao ao lado do chefe
var _coracao: Node2D = null  ## coracao solto na etapa 2 (tirar_coracao o tira)


func _init(corpo: CorpoGaviao, ritmo: RitmoGaviao, partida: Partida, tocar_som: Callable,
		emitir_particulas: Callable, adicionar_ao_pai: Callable) -> void:
	_corpo = corpo
	_ritmo = ritmo
	_partida = partida
	_tocar_som = tocar_som
	_emitir_particulas = emitir_particulas
	_adicionar_ao_pai = adicionar_ao_pai


## Linha da arte com o dano acumulado: uma a cada 2 golpes (1 golpe ja muda), 0..4.
func nivel_dano() -> int:
	return clampi(floori((_corpo.golpes() + 1) / 2.0), 0, TiraGaviao.LINHAS_DANO - 1)


## Pode levar golpe (pisao) agora? Atordoado sempre; nos ataques (mergulho, queda, preparar,
## carga_aviso, investida) 1 vez por ataque; pairando no alto, nas falas, na transicao e
## despencando depois da caixa (caindo), nunca. A caixa nao tira vida (QuedaCaixaGaviao).
func pode_levar_golpe() -> bool:
	var s := _corpo.state
	if _corpo.hp <= 0 or _corpo.derrotado or s in ESTADOS_SEM_GOLPE or s == "caindo":
		return false
	if s == "atordoado":
		return true
	if s in ESTADOS_NO_ALTO:
		return false
	return not _corpo.golpe_no_ataque


## Depois do golpe que nao derrota ('estava' = o estado na hora do pisao).
func apos_golpe(estava: String) -> void:
	_partida.boss_hp = _corpo.hp
	# penas voando a cada golpe (o dano fica no desenho: nivel_dano)
	_emitir_particulas.call("pena", _corpo.posicao + Vector2(0, -8), 6 + _corpo.golpes(), Vector2.ZERO)
	if estava != "atordoado":
		# golpe no meio do ataque: o ataque acaba e ele recua (ou muda de etapa)
		if not _corpo.duelo and _corpo.hp == STAGE_HP:
			start_transition()
		else:
			recuar(estava)
		return
	_corpo.hits_in_stun += 1
	if _corpo.duelo:
		levantar_voo()  # um golpe por mergulho
	elif _corpo.hp == STAGE_HP:
		start_transition()
	elif _corpo.hits_in_stun >= HITS_PER_STUN:
		levantar_voo()


## Pisado no meio do ataque: o ataque e interrompido e ele sobe de volta ao voo (subida),
## piscando e sem machucar por HURT_TIME. O ciclo segue de onde estava: o mergulho interrompido
## conta como feito; a investida interrompida (ou a preparacao dela) fecha o ciclo e os
## mergulhos recomecam. Ate o proximo aviso/carga_aviso nao leva outro golpe.
func recuar(estava: String) -> void:
	match estava:
		"mergulho", "queda":
			_corpo.dives_left = maxi(_corpo.dives_left - 1, 0)
		"preparar", "carga_aviso", "investida":
			_corpo.dives_left = _ritmo.dives()
	_corpo.golpe_no_ataque = true
	_corpo.state = "subida"
	_corpo.vel = Vector2.ZERO
	_corpo.hits_in_stun = 0
	_tocar_som.call("rei_dor")


func levantar_voo() -> void:
	_corpo.state = "subida"
	_corpo.dives_left = _ritmo.dives()
	_corpo.hits_in_stun = 0


## Etapa 2: grita, pisca vermelho e deixa cair um coracao no meio da arena (um so: se o de
## antes ainda esta la, nao solta outro).
func start_transition() -> void:
	_corpo.stage = 2
	_corpo.state = "transicao"
	_corpo.timer = TRANSITION_TIME
	_corpo.hits_in_stun = 0
	_tocar_som.call("rei_grito")
	if _coracao_no_chao():
		return
	var heart: Node2D = VidaScene.instantiate()
	heart.position = Vector2(_corpo.meio_da_arena(), _corpo.chao)
	_adicionar_ao_pai.call(heart)
	_coracao = heart


## A luta recomeca do zero (reiniciar_luta): o coracao da etapa 2 que ficou no chao some (e a
## proxima etapa 2 soltara outro).
func tirar_coracao() -> void:
	if _coracao_no_chao():
		_coracao.queue_free()
	_coracao = null


func _coracao_no_chao() -> bool:
	return is_instance_valid(_coracao) and not _coracao.is_queued_for_deletion()
