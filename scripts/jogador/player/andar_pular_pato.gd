class_name AndarPularPato
extends RefCounted
## Um quadro do pato no controle ("alive"): anda (com vento e caixas), sobe e desce escadas,
## cai, pousa (dano por queda longa), pula com buffer e pulo duplo, e passa a vez para o nado
## quando e o caso. Porte do obj_player do GameMaker (60 passos por segundo).

const FALL_DAMAGE_HEIGHT := 96.0  # queda (px) que causa dano ao pousar
const LIFT_MAX := 2.5  # velocidade maxima subindo numa corrente de ar
## Degrau fino (solids.gd): BAIXO + PULO em cima dele desce atraves, ignorando os finos por
## estes quadros.
const FINO_DESCE := 14
## Aperto de PULO guardado por estes quadros: aperta um pouco antes de pousar e o pulo sai.
const JUMP_BUFFER_QUADROS := 6
## Queda (px) a partir da qual o pouso levanta poeira e toca "land"; e a partir da qual a
## poeira dobra.
const QUEDA_POUSO := 10.0
const QUEDA_POUSO_FORTE := 40.0
## Na lama funda (fase 2, decisao do dono: so atrasa) o pato anda na metade da velocidade e o pulo sai
## mais fraco: sobe 19 px, o bastante para sair da poca de 1 bloco.
const LAMA_ANDAR := 0.5
const LAMA_PULO := 0.8
## Quadros entre os tufos de poeira correndo.
const POEIRA_CORRENDO_QUADROS := 12

var _corpo: CorpoPato
var _colisao: ColisaoPato
var _movimento: MovimentoPato
var _entrada: EntradaPato
var _arte: ArtePato
var _nado: NadoPato
var _carga: CargaPato
var _vento_em: Callable  # (mascara: Rect2) -> Vector2: soma das correntes de ar
var _na_lama: Callable  # (mascara: Rect2) -> bool: o pe esta em lama funda?
var _tocar_som: Callable  # (nome: String) -> void
var _emitir_particulas: Callable  # (tipo: String, onde: Vector2, quantidade: int) -> void
var _tomar_dano: Callable  # () -> void
var _poeira_espera := 0


func _init(corpo: CorpoPato, colisao: ColisaoPato, movimento: MovimentoPato,
		entrada: EntradaPato, arte: ArtePato) -> void:
	_corpo = corpo
	_colisao = colisao
	_movimento = movimento
	_entrada = entrada
	_arte = arte


func ligar(nado: NadoPato, carga: CargaPato, vento_em: Callable, na_lama: Callable,
		tocar_som: Callable, emitir_particulas: Callable, tomar_dano: Callable) -> void:
	_nado = nado
	_carga = carga
	_vento_em = vento_em
	_na_lama = na_lama
	_tocar_som = tocar_som
	_emitir_particulas = emitir_particulas
	_tomar_dano = tomar_dano


func passo() -> void:
	_corpo.move = _entrada.move
	var agua := _nado.agua_aqui()
	if agua != null:
		_nado.passo(agua)
		return
	_corpo.swim = "none"
	_arte.empurrando = false
	var vento: Vector2 = _vento_em.call(_colisao.mascara_atual())
	_andar(vento.x)
	_cair_ou_pousar()
	if vento.y < 0.0:
		# corrente de ar para cima: levanta e amortece a queda
		_corpo.spdv = maxf(_corpo.spdv + vento.y, -LIFT_MAX)
		_corpo.fall_start_y = -1.0
	if _corpo.player_state != "alive":  # a queda acabou de machucar
		_movimento.move_y()
		return
	_tratar_pulo()
	_movimento.move_y()
	_colisao.atualiza_camada_fino()
	_colisao.virar(_corpo.move)
	_carga.tratar_botao()


func _andar(vento_x: float) -> void:
	var velocidade := CorpoPato.SPD_ANDANDO * (CorpoPato.PICO_ANDAR if _corpo.pico_restante > 0 else 1.0)
	if _na_lama.call(_colisao.mascara_atual()):
		velocidade *= LAMA_ANDAR
	_corpo.spdh = _corpo.move * velocidade + vento_x
	if _corpo.carrying == null and _corpo.move != 0 and _corpo.spdh != 0.0:
		_carga.empurrar_caixas()
	var no_chao := _colisao.no_chao()
	_movimento.move_x()
	_movimento.desce_degrau(no_chao)


func _cair_ou_pousar() -> void:
	if _colisao.no_chao():
		_pousar()
		_corpo.pulos = 2
		_corpo.pico_restante = 0
		_poeira_correndo()
		return
	if _corpo.spdv >= 0.0 and _corpo.fall_start_y < 0.0:
		_corpo.fall_start_y = _corpo.posicao.y
	_corpo.cair_com_pico(_entrada.pulo_segurado)


## No chao depois de uma queda: dano se foi alta, poeira e "land" se passou de 10 px.
func _pousar() -> void:
	if _corpo.fall_start_y < 0.0:
		return
	var queda := _corpo.posicao.y - _corpo.fall_start_y
	if queda >= FALL_DAMAGE_HEIGHT:
		_tomar_dano.call()
	if queda > QUEDA_POUSO:
		var tufos := 4 if queda < QUEDA_POUSO_FORTE else 8
		_emitir_particulas.call("pouso", _corpo.posicao, tufos)
		_arte.comecar_pouso()
	_corpo.fall_start_y = -1.0


func _poeira_correndo() -> void:
	if _corpo.move == 0:
		return
	_poeira_espera -= 1
	if _poeira_espera > 0:
		return
	_poeira_espera = POEIRA_CORRENDO_QUADROS
	_emitir_particulas.call("poeira", _corpo.posicao + Vector2(-_corpo.move * 5.0, 0), 1)


## Buffer de pulo: aperta um pouco antes de pousar e o pulo sai ao tocar o chao.
func _tratar_pulo() -> void:
	var apertou := _entrada.pulo_agora
	# BAIXO + PULO em cima de um degrau fino: desce atraves dele em vez de pular
	if apertou and _entrada.baixo and not _colisao.fino_sob_os_pes().is_empty():
		_colisao.descer_pelo_fino(FINO_DESCE)
		apertou = false
		_corpo.jump_buffer = 0
	_corpo.jump_buffer = JUMP_BUFFER_QUADROS if apertou else maxi(0, _corpo.jump_buffer - 1)
	if _corpo.jump_buffer > 0 and _corpo.pulos > 0:
		_pular()


func _pular() -> void:
	_corpo.spdv = CorpoPato.SPD_PULO * (LAMA_PULO if _na_lama.call(_colisao.mascara_atual()) else 1.0)
	_corpo.pulos -= 1
	_corpo.jump_buffer = 0
	_tocar_som.call("jump")
	var duplo := _corpo.pulos != 1
	if duplo:  # anelzinho de ar embaixo do pato e a batida forte de asas
		_emitir_particulas.call("anel", _corpo.posicao + Vector2(0, -2), 8)
	else:
		_emitir_particulas.call("poeira", _corpo.posicao, 3)
	_arte.comecar_pulo(duplo)
	_corpo.fall_start_y = -1.0  # o pulo duplo "amortece" a queda (B4)
