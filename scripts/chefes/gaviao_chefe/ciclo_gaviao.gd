class_name CicloGaviao
extends RefCounted
## Maquina de estados do Rei Gaviao: chama o modulo de cada estado por quadro e decide o
## proximo ataque.
##
## A luta comeca quando a arena termina de fechar (comecar_luta). Ciclo (etapa 1 com 5 de vida,
## etapa 2 com mais 5):
## 1. voo: paira no alto, seguindo o pato (VooGaviao);
## 2. sequencia de MERGULHOS: grita (aviso), mira onde o pato esta e mergulha em linha reta;
##    ao bater no chao (ou num ressalto) sobe de volta. 3 mergulhos na etapa 1, 5 na etapa 2
##    (MergulhoGaviao);
## 3. INVESTIDA: desce ate a parede do lado oposto ao pato, raspa as garras e atravessa a arena
##    rente ao chao... e bate na parede da torre (InvestidaGaviao);
## 4. atordoado: fica no chao com estrelinhas, sem machucar: a hora facil (aguenta 2 pisoes).
##    Depois de 2 pisoes, ou quando o tempo acaba, levanta voo (VidaGaviao).

const DISPLAY_NAME := "GAVIÃO"

var _corpo: CorpoGaviao
var _ritmo: RitmoGaviao
var _voo: VooGaviao
var _mergulho: MergulhoGaviao
var _investida: InvestidaGaviao
var _vida: VidaGaviao
var _queda_caixa: QuedaCaixaGaviao
var _falas: FalasGaviao
var _partida: Partida
var _tocar_som: Callable  # (nome: String) -> void
var _emitir_particulas: Callable  # (tipo: String, pos: Vector2, qtd: int, dir: Vector2) -> void
var _achar_pato: Callable  # () -> Player (null sem pato)
var _tem_arena: Callable  # () -> bool: a fase tem arena_chefe.gd (quem acorda o chefe e ela)


func _init(corpo: CorpoGaviao, ritmo: RitmoGaviao, voo: VooGaviao, mergulho: MergulhoGaviao,
		investida: InvestidaGaviao, vida: VidaGaviao) -> void:
	_corpo = corpo
	_ritmo = ritmo
	_voo = voo
	_mergulho = mergulho
	_investida = investida
	_vida = vida


func ligar(queda_caixa: QuedaCaixaGaviao, falas: FalasGaviao, partida: Partida, tocar_som: Callable,
		emitir_particulas: Callable, achar_pato: Callable, tem_arena: Callable) -> void:
	_queda_caixa = queda_caixa
	_falas = falas
	_partida = partida
	_tocar_som = tocar_som
	_emitir_particulas = emitir_particulas
	_achar_pato = achar_pato
	_tem_arena = tem_arena


func passo() -> void:
	_corpo.contar_quadro()
	var p: Player = _achar_pato.call()
	if _corpo.state != "espera":
		_perder_penas()
	_passo_estado(p)


## A arena terminou de fechar (grade da entrada e da saida descidas): falas e depois a luta.
func comecar_luta() -> void:
	if _corpo.state != "espera":
		return
	if _falas.comecar_entrada() or _falas.comecar_falas():
		return
	comecar_ataques()


func comecar_ataques() -> void:
	_corpo.state = "voo"
	_corpo.comecar_ataque()
	_corpo.timer = _ritmo.hover_time()
	_corpo.dives_left = _ritmo.dives()
	_partida.set_boss(DISPLAY_NAME, _corpo.hp, _corpo.max_hp)  # so os valores: o HUD nao desenha barra de chefe
	_tocar_som.call("rei_grito")


## O pato reapareceu fora da arena: tudo volta ao comeco (vida cheia, etapa 1, no lugar).
func reiniciar() -> void:
	_corpo.state = "espera"
	_corpo.stage = 1
	_corpo.hp = _corpo.max_hp
	_corpo.hits_in_stun = 0
	_corpo.comecar_ataque()
	_corpo.dives_left = _ritmo.dives()
	_corpo.timer = 0
	_corpo.vel = Vector2.ZERO
	_corpo.posicao = _corpo.posicao_de_espera()
	_falas.reiniciar()
	_vida.tirar_coracao()
	_partida.clear_boss()


## Usado pelos testes para pular direto para um estado.
func force_state(s: String, frames := 999) -> void:
	_corpo.state = s
	_corpo.timer = frames
	_corpo.comecar_ataque()
	if s == "atordoado":
		_corpo.posicao.y = _corpo.chao - 8.0
		_corpo.hits_in_stun = 0


## Ferido, perde penas o tempo todo (mais vezes quanto mais machucado).
func _perder_penas() -> void:
	var g := _corpo.golpes()
	if g >= 3 and int(_corpo.anim) % maxi(24, 110 - g * 9) == 0:
		_emitir_particulas.call("pena", _corpo.posicao + Vector2(-_corpo.dir * 10.0, -4.0), 1, Vector2.ZERO)


func _passo_estado(p: Player) -> void:
	match _corpo.state:
		"entrada":
			_passo_entrada(p)
		"fala":
			_passo_fala(p)
		"fuga":
			_falas.passo_fuga(p)
		"espera":
			_passo_espera(p)
		"voo":
			_passo_voo(p)
		"aviso":
			_passo_aviso(p)
		"mergulho":
			_mergulho.passo_mergulho()
		"queda":
			_mergulho.passo_queda()
		"subida":
			_voo.passo_subida()
		"preparar":
			_investida.passo_preparar()
		"carga_aviso":
			_investida.passo_carga_aviso()
		"investida":
			_investida.passo_investida()
		"caindo":
			_queda_caixa.passo_caindo()
		"atordoado":
			_passo_atordoado()
		"transicao":
			_voo.passo_transicao()


func _passo_entrada(p: Player) -> void:
	if not _falas.passo_entrada(p):
		return
	if not _falas.comecar_falas():
		comecar_ataques()


func _passo_fala(p: Player) -> void:
	_corpo.olhar_para(p)
	if _corpo.timer <= 0:
		comecar_ataques()


## Sem arena (cena de teste antiga): comeca quando o pato entra entre as paredes.
func _passo_espera(p: Player) -> void:
	if not _tem_arena.call() and _pato_entre_as_paredes(p):
		comecar_ataques()


func _passo_voo(p: Player) -> void:
	_voo.passo_voo(p)
	if _corpo.timer <= 0:
		_fim_do_voo(p)


func _passo_aviso(p: Player) -> void:
	_corpo.olhar_para(p)
	if _corpo.timer <= 0:
		_mergulho.comecar(p)


func _passo_atordoado() -> void:
	if _corpo.timer <= 0:
		_vida.levantar_voo()


## Fim do tempo pairando: mais um mergulho (grito de aviso) ou, sem mergulhos, a investida.
func _fim_do_voo(p: Player) -> void:
	if _corpo.dives_left <= 0:
		_investida.preparar(p)
		return
	_corpo.state = "aviso"
	_corpo.timer = _ritmo.warn_time()
	_corpo.comecar_ataque()
	_tocar_som.call("rei_aviso")


func _pato_entre_as_paredes(p: Player) -> bool:
	return p != null and p.position.x > _corpo.limite_esq + 24.0 and p.position.x < _corpo.limite_dir
