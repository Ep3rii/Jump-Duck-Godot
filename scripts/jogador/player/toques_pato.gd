class_name ToquesPato
extends RefCounted
## O que a mascara do pato toca no fim do quadro: itens, checkpoints, inimigos (pisao ou dano),
## perigos (volta ao checkpoint) e a saida da fase.

var _corpo: CorpoPato
var _colisao: ColisaoPato
var _dano: DanoPato
var _caminhada: CaminhadaPato
var _estado: EstadoJogo
var _listar_grupo: Callable  # (grupo: StringName) -> Array[Node]
var _coletar: Callable  # (item: Node) -> void: item.collect(pato)
var _concluir_fase: Callable  # () -> void: Game.finish_level


func _init(corpo: CorpoPato, colisao: ColisaoPato, dano: DanoPato,
		caminhada: CaminhadaPato) -> void:
	_corpo = corpo
	_colisao = colisao
	_dano = dano
	_caminhada = caminhada


func ligar(estado: EstadoJogo, listar_grupo: Callable, coletar: Callable,
		concluir_fase: Callable) -> void:
	_estado = estado
	_listar_grupo = listar_grupo
	_coletar = coletar
	_concluir_fase = concluir_fase


## Derrotado, o pato cai atravessando tudo sem pegar nem acionar nada.
func verificar() -> void:
	if _corpo.player_state == "dead":
		return
	var m := _colisao.mascara_atual()
	if not _itens(m):
		return
	# checkpoints invisiveis: pegar nao toca som nem mostra nada (checkpoint.gd)
	for checkpoint: Node in _listar_grupo.call(&"checkpoint"):
		if m.intersects(checkpoint.get_mask()):
			checkpoint.activate()
	if not _inimigos(m) or _perigos(m):
		return
	_saidas(m)


## Devolve false se o jogo saiu de "playing" (um item pode encerrar a fase).
func _itens(m: Rect2) -> bool:
	for item: Node in _listar_grupo.call(&"item"):
		if _estado.game_state != "playing":
			return false
		if not item.is_queued_for_deletion() and m.intersects(item.get_mask()):
			_coletar.call(item)
	return true


## Devolve false se o jogo saiu de "playing" ou o pato morreu no meio da conta.
func _inimigos(m: Rect2) -> bool:
	for inimigo: Node2D in _listar_grupo.call(&"enemy"):
		if _estado.game_state != "playing" or _corpo.player_state == "dead":
			return false
		if not inimigo.is_queued_for_deletion() and m.intersects(inimigo.get_mask()):
			_dano.no_inimigo(inimigo)
	return true


## Encostou num perigo (grupo "hazard"): volta ao checkpoint custando 1 vida. Devolve se voltou.
func _perigos(m: Rect2) -> bool:
	if _corpo.player_state != "alive":
		return false
	for perigo: Node in _listar_grupo.call(&"hazard"):
		if m.intersects(perigo.get_rect()):
			_dano.reaparecer(true)
			return true
	return false


## Contrato do grupo "exit" (saida.gd): get_mask(),
## liberada() e sentido().
func _saidas(m: Rect2) -> void:
	for saida: Node in _listar_grupo.call(&"exit"):
		if _estado.game_state != "playing" or not m.intersects(saida.get_mask()):
			continue
		if saida.has_method("liberada") and not saida.liberada():
			continue
		# Machucado, morrendo ou andando sozinho (entrada da fase, cena do Rei) nao conclui a
		# fase: ao voltar a "alive" ainda alem da placa, o pato a retoma. Nenhuma cena leva o
		# pato em "auto" ate uma saida, entao "auto" tambem espera.
		var st := _corpo.player_state
		if st == "hurt" or st == "dead" or st == "auto":
			continue
		if st == "alive":
			_entrar_na_saida(saida)
		return


func _entrar_na_saida(saida: Node) -> void:
	if saida.has_method("sentido"):
		_caminhada.comecar_saida(saida.sentido())
		return
	_concluir_fase.call()
