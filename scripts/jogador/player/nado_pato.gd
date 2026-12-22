class_name NadoPato
extends RefCounted
## Nado: boia na superficie (ESPACO sai, BAIXO mergulha); mergulhado nada nas 4 direcoes e,
## sem apertar nada, sobe devagar. O folego so gasta mergulhado; acabou, perde 1 coracao.

const SWIM_SPEED := 1.5  # nadando na superficie
const DIVE_SPEED := 1.2  # nadando debaixo d'agua
const FLOAT_DEPTH := 6.0  # o pe fica 6 px abaixo da linha d'agua (meio pato submerso)
## Subindo sozinho mergulhado (sem apertar CIMA nem BAIXO).
const SUBIDA_LENTA := -0.6
## Folego recuperado por quadro na superficie ou fora d'agua.
const FOLEGO_POR_QUADRO := 4
## Coberto por mais que isto com uma laje em cima, o pato boiando passa a mergulhado (a agua do poco sobe
## e o prende sob um andar): o folego conta e ele nada para sair.
const COBERTO_SOB_LAJE := 8.0

var _corpo: CorpoPato
var _colisao: ColisaoPato
var _movimento: MovimentoPato
var _entrada: EntradaPato
var _carga: CargaPato
var _partida: Partida
var _listar_grupo: Callable  # (grupo: StringName) -> Array[Node]
var _tocar_som: Callable  # (nome: String) -> void
var _emitir_particulas: Callable  # (tipo: String, onde: Vector2, quantidade: int) -> void
var _reaparecer: Callable  # (perde_vida: bool) -> void
var _tomar_dano: Callable  # () -> void


func _init(corpo: CorpoPato, colisao: ColisaoPato, movimento: MovimentoPato,
		entrada: EntradaPato, carga: CargaPato, partida: Partida) -> void:
	_corpo = corpo
	_colisao = colisao
	_movimento = movimento
	_entrada = entrada
	_carga = carga
	_partida = partida


func ligar(listar_grupo: Callable, tocar_som: Callable, emitir_particulas: Callable,
		reaparecer: Callable, tomar_dano: Callable) -> void:
	_listar_grupo = listar_grupo
	_tocar_som = tocar_som
	_emitir_particulas = emitir_particulas
	_reaparecer = reaparecer
	_tomar_dano = tomar_dano


## Agua em que o pe do pato esta (3 px abaixo da linha d'agua ja conta).
func agua_aqui() -> AguaFase:
	var pes := _corpo.posicao + Vector2(0.0, -3.0)
	for agua: AguaFase in _listar_grupo.call(&"agua"):
		if agua.get_rect().has_point(pes):
			return agua
	return null


## Um quadro dentro d'agua (estado "alive").
func passo(agua: AguaFase) -> void:
	_carga.soltar()
	_corpo.fall_start_y = -1.0  # cair na agua nao machuca
	_corpo.pulos = 2
	var superficie := agua.surface_y()
	if _corpo.swim == "none":
		_cair_na_agua(superficie)
	if _corpo.swim == "surface" and _boiar(superficie + FLOAT_DEPTH):
		return  # pulou para fora d'agua
	if _corpo.swim == "dive":
		_mergulhar(superficie + FLOAT_DEPTH)
	_colisao.virar(_corpo.move)


## Respira na superficie / fora d'agua e mostra o folego no HUD.
func respirar() -> void:
	if _corpo.swim != "dive":
		_corpo.air = mini(CorpoPato.AIR_MAX, _corpo.air + FOLEGO_POR_QUADRO)
	_partida.air_ratio = float(_corpo.air) / CorpoPato.AIR_MAX
	_partida.show_air = _corpo.swim == "dive" or _corpo.air < CorpoPato.AIR_MAX


## Machucado na agua: boia ate a superficie. Devolve false fora d'agua.
func boiar_machucado() -> bool:
	var agua := agua_aqui()
	if agua == null:
		return false
	var alvo := agua.surface_y() + FLOAT_DEPTH
	_corpo.spdv = clampf(alvo - _corpo.posicao.y, -1.0, 1.0)
	return true


func _cair_na_agua(superficie: float) -> void:
	_corpo.swim = "dive" if _entrada.baixo else "surface"
	_corpo.spdv = minf(_corpo.spdv, 1.5)
	_tocar_som.call("splash")
	_emitir_particulas.call("respingo", Vector2(_corpo.posicao.x, superficie), 10)


## Boiando: rema, pula para fora (devolve true) ou mergulha com BAIXO.
func _boiar(linha: float) -> bool:
	_corpo.spdh = _corpo.move * SWIM_SPEED
	if _corpo.spdh != 0.0:
		_carga.empurrar_caixas()
	_movimento.move_x()
	if _entrada.pulo_agora:
		_corpo.swim = "none"
		_corpo.spdv = CorpoPato.SPD_PULO
		_corpo.pulos = 1
		_tocar_som.call("jump")
		_movimento.move_y()
		_colisao.virar(_corpo.move)
		return true
	if _entrada.baixo:
		_corpo.swim = "dive"
		_tocar_som.call("dive")
		return false
	_corpo.spdv = clampf(linha - _corpo.posicao.y, -1.5, 1.5)
	_movimento.move_y()
	if _corpo.posicao.y - linha > COBERTO_SOB_LAJE and _colisao.place_meeting(_corpo.posicao.x, _corpo.posicao.y - 1.0):
		_corpo.swim = "dive"
	return false


func _mergulhar(linha: float) -> void:
	_corpo.spdh = _corpo.move * DIVE_SPEED
	_movimento.move_x()
	var baixo := _entrada.baixo
	var cima := _entrada.cima
	_corpo.spdv = (int(baixo) - int(cima)) * DIVE_SPEED
	if not baixo and not cima:
		_corpo.spdv = SUBIDA_LENTA
	_movimento.move_y()
	if _corpo.posicao.y <= linha:
		_corpo.posicao.y = linha
		_corpo.swim = "surface"
	_corpo.air -= 1
	if _corpo.air % 30 == 0:
		# no bico do pato deitado
		_emitir_particulas.call("bolha", _corpo.posicao + Vector2(_corpo.xscale * 6.0, -8), 1)
	if _corpo.air <= 0:
		_afogar(linha)


## Sem folego: perde 1 coracao e volta a superficie (ou ao checkpoint, se em cima for parede).
func _afogar(linha: float) -> void:
	_corpo.air = CorpoPato.AIR_MAX
	if _colisao.place_meeting(_corpo.posicao.x, linha):
		_reaparecer.call(true)
		return
	_corpo.posicao.y = linha
	_corpo.swim = "surface"
	_corpo.spdv = 0.0
	_tomar_dano.call()
