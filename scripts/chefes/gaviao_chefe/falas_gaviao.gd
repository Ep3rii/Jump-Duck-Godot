class_name FalasGaviao
extends RefCounted
## Falas do Rei Gaviao e o fim do duelo da Sala do Trono (Fase 6).
##
## Antes da luta ele fala (legendas automaticas, FilaLegendas.legendar) e so ataca depois. No
## duelo, com DUELO_HP golpes ele nao cai: sobe, desafia o pato (falas_fim), deixa cair a chave
## dourada (chave_rei.tscn) e voa para o topo da torre.

const FALA_SEG := 2.8  # segundos de cada legenda das falas
const ChaveReiScene := preload("res://scenes/chave_rei.tscn")

var _corpo: CorpoGaviao
var _falas_inicio: PackedStringArray
var _falas_fim: PackedStringArray
var _legendas: FilaLegendas
var _partida: Partida
var _sala: SalaAtual
var _tocar_som: Callable  # (nome: String) -> void
var _emitir_particulas: Callable  # (tipo: String, pos: Vector2, qtd: int, dir: Vector2) -> void
var _adicionar_ao_pai: Callable  # (no: Node) -> void: poe a chave ao lado do chefe
var _remover_chefe: Callable  # () -> void: ele sumiu no alto da torre


func _init(corpo: CorpoGaviao, falas_inicio: PackedStringArray, falas_fim: PackedStringArray,
		legendas: FilaLegendas, partida: Partida, sala: SalaAtual) -> void:
	_corpo = corpo
	_falas_inicio = falas_inicio
	_falas_fim = falas_fim
	_legendas = legendas
	_partida = partida
	_sala = sala


func ligar(tocar_som: Callable, emitir_particulas: Callable, adicionar_ao_pai: Callable,
		remover_chefe: Callable) -> void:
	_tocar_som = tocar_som
	_emitir_particulas = emitir_particulas
	_adicionar_ao_pai = adicionar_ao_pai
	_remover_chefe = remover_chefe


## Comeca as falas de antes da luta. Devolve false se nao ha falas (a luta comeca na hora).
func comecar_falas() -> bool:
	if _falas_inicio.is_empty():
		return false
	_corpo.state = "fala"
	_corpo.timer = roundi(_legendas.legendar(Array(_falas_inicio), FALA_SEG) * 60.0)
	return true


## Duelo vencido: ele sobe, desafia o pato, deixa cair a chave dourada e voa para o topo.
func fugir() -> void:
	_corpo.hp = 0
	_partida.boss_hp = 0
	_partida.clear_boss()
	_tocar_som.call("screech")
	_emitir_particulas.call("pena", _corpo.posicao + Vector2(0, -8), 14, Vector2.ZERO)
	_corpo.state = "fuga"
	_corpo.timer = roundi(_legendas.legendar(Array(_falas_fim), FALA_SEG) * 60.0)


## Fugindo: paira no meio da arena enquanto fala; depois solta a chave e some no alto.
func passo_fuga(p: Node2D) -> void:
	var meio := Vector2(_corpo.meio_da_arena(), _corpo.altura_voo)
	if _corpo.timer > 0:
		_corpo.posicao = _corpo.posicao.move_toward(meio, 2.0)
		_corpo.olhar_para(p)
		return
	if not _corpo.chave_solta:
		_soltar_chave()
	# voa para o alto (rumo ao topo da torre) e some
	_corpo.dir = 1
	_corpo.posicao += Vector2(1.2, -3.5)
	if _corpo.posicao.y < -80.0 or _corpo.posicao.y < _sala.cam_pos.y - 80.0:
		_remover_chefe.call()


func _soltar_chave() -> void:
	_corpo.chave_solta = true
	var chave := ChaveReiScene.instantiate()
	chave.position = _corpo.posicao + Vector2(0, 12)
	chave.chao = _corpo.chao
	_adicionar_ao_pai.call(chave)
	_tocar_som.call("swoop")
