class_name FalasGaviao
extends RefCounted
## Falas do Rei Gaviao e a coreografia do duelo da Sala do Trono (Fase 6).
##
## Antes da luta ele fala (legendas automaticas, FilaLegendas.legendar) e so ataca depois. No
## duelo (pedidos de 2026-12-13: cada fala so depois da animacao) ele primeiro ENTRA voando do
## alto, para pairando no alto da sala (CorpoGaviao.ponto_da_fala) e grita; so entao fala,
## batendo as asas ate as falas acabarem (gaviao_chefe.gd anima mesmo com a fase congelada). Com DUELO_HP golpes ele nao cai: sobe ate o centro da
## sala, SO ENTAO desafia o pato (falas_fim), deixa cair a chave dourada (chave_rei.tscn) e voa
## para o topo da torre.

const FALA_SEG := 2.8  # segundos de cada legenda das falas
const VEL_ENTRADA := 2.5  # px por quadro descendo ate o lugar dele
const POSE_ENTRADA := 40  # quadros gritando depois de pousar, antes da primeira fala
const VEL_FUGA := 2.0  # px por quadro subindo ate o centro da sala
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
var _pousou := false  # entrada: ja chegou ao lugar (fazendo a pose)
var _desafiou := false  # fuga: ja chegou ao centro e comecou as falas_fim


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


## Duelo: comeca a entrada voando. Devolve false fora do duelo (sem entrada).
func comecar_entrada() -> bool:
	if not _corpo.duelo:
		return false
	_corpo.state = "entrada"
	_corpo.timer = 9999  # descendo: o tempo so conta depois de pousar
	_pousou = false
	_tocar_som.call("swoop")
	return true


## Desce ate o ponto da fala e grita. Devolve true quando acaba a pose (hora das falas).
func passo_entrada(p: Node2D) -> bool:
	_corpo.olhar_para(p)
	if _pousou:
		return _corpo.timer <= 0
	var alvo := _corpo.ponto_da_fala()
	_corpo.posicao = _corpo.posicao.move_toward(alvo, VEL_ENTRADA)
	if _corpo.posicao != alvo:
		return false
	_pousou = true
	_corpo.timer = POSE_ENTRADA
	_tocar_som.call("rei_grito")
	_emitir_particulas.call("pena", _corpo.posicao + Vector2(0, 6), 6, Vector2.ZERO)
	return false


## Parado no alto, gritando (o desenho troca o voo pelo grito).
func fazendo_pose() -> bool:
	return _corpo.state == "entrada" and _pousou


## O pato reapareceu fora da arena: a entrada e o desafio voltam a acontecer.
func reiniciar() -> void:
	_pousou = false
	_desafiou = false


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
	_tocar_som.call("rei_grito")
	_emitir_particulas.call("pena", _corpo.posicao + Vector2(0, -8), 14, Vector2.ZERO)
	_corpo.state = "fuga"
	_corpo.timer = 9999  # subindo: as falas so comecam no centro
	_desafiou = false


## Fugindo: sobe ate o centro da sala, desafia o pato (falas_fim); depois solta a chave e some
## no alto.
func passo_fuga(p: Node2D) -> void:
	var meio := Vector2(_corpo.meio_da_arena(), _corpo.altura_voo)
	_corpo.olhar_para(p)
	if not _desafiou:
		_corpo.posicao = _corpo.posicao.move_toward(meio, VEL_FUGA)
		if _corpo.posicao == meio:
			_desafiou = true
			_corpo.timer = roundi(_legendas.legendar(Array(_falas_fim), FALA_SEG) * 60.0)
		return
	if _corpo.timer > 0:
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
