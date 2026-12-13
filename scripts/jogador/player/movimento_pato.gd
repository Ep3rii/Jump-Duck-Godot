class_name MovimentoPato
extends RefCounted
## Move o pato spdh/spdv pixels por quadro contra os solidos (porte passo a passo do obj_player
## do GameMaker): encosta pixel a pixel nas paredes e no chao, sobe degraus de escada andando e
## gruda no degrau de baixo ao descer.

const Solids := preload("res://scripts/nucleo/solids.gd")

const DEGRAU_MAX := 4  # escada (blocos diagonais): degraus de ate 4 px sobem andando
## Limite de passos de 1 px encostando numa parede ou no chao (nunca deveria chegar perto).
const PASSOS_ENCOSTANDO_MAX := 256

var _corpo: CorpoPato
var _colisao: ColisaoPato


func _init(corpo: CorpoPato, colisao: ColisaoPato) -> void:
	_corpo = corpo
	_colisao = colisao


## Move spdh pixels; encostando numa parede, chega pixel a pixel e zera spdh.
func move_x() -> void:
	var pos := _corpo.posicao
	var no_chao := _corpo.spdh != 0.0 and _colisao.no_chao()
	var bate := _corpo.spdh != 0.0 and _colisao.place_meeting(pos.x + _corpo.spdh, pos.y)
	if bate and _sobe_degrau():
		return
	if bate:
		_encostar_na_parede()
	var sentido := int(signf(_corpo.spdh))
	_corpo.posicao.x += _corpo.spdh
	if no_chao:
		_sobe_fino(sentido)


func move_y() -> void:
	var pos := _corpo.posicao
	if _colisao.place_meeting(pos.x, pos.y + _corpo.spdv):
		# Encosta no pixel inteiro (sem isso o pato podia parar 0.3 px dentro do chao).
		_corpo.posicao.y = roundf(pos.y)
		_encostar_em_y(signf(_corpo.spdv))
		_corpo.spdv = 0.0
	_corpo.posicao.y += _corpo.spdv


## Anda de 1 em 1 px no sentido 'passo' ate encostar (no maximo PASSOS_ENCOSTANDO_MAX px).
func _encostar_em_y(passo: float) -> void:
	var guard := 0
	while not _colisao.place_meeting(_corpo.posicao.x, _corpo.posicao.y + passo) \
			and guard < PASSOS_ENCOSTANDO_MAX:
		_corpo.posicao.y += passo
		guard += 1


## Descendo a escada: quem estava no chao "gruda" no degrau de baixo em vez de cair 4 px.
func desce_degrau(estava_no_chao: bool) -> void:
	if not estava_no_chao or _corpo.spdv < 0.0 or _colisao.no_chao():
		return
	var pos := _corpo.posicao
	if not Solids.escada_perto(_colisao.solidos, pos):
		return
	for h in range(1, DEGRAU_MAX + 2):
		if _colisao.place_meeting(pos.x, pos.y + h + 1.0):
			_corpo.posicao.y = roundf(pos.y) + h
			return


## Levado por uma plataforma movel d pixels; 'solidos' e uma foto nova (a plataforma acabou de
## se mover) e a propria plataforma nao conta como parede.
func levar_por(d: Vector2, plataforma: Node, solidos: Array) -> void:
	var pos := _corpo.posicao
	if d.x != 0.0 and not Solids.hits(solidos, _colisao.mascara(pos.x + d.x, pos.y), [plataforma]):
		_corpo.posicao.x += d.x
	_corpo.posicao.y += d.y


func _encostar_na_parede() -> void:
	var passo := signf(_corpo.spdh)
	var guard := 0
	while not _colisao.place_meeting(_corpo.posicao.x + passo, _corpo.posicao.y) \
			and guard < PASSOS_ENCOSTANDO_MAX:
		_corpo.posicao.x += passo
		guard += 1
	_corpo.spdh = 0.0


## Degrau fino: ele nao bloqueia de lado, entao andando o pe "entra" no degrau seguinte do
## lance (ate 4 px acima); o pato sobe para o topo dele, como no _sobe_degrau. So os lances que
## sobem no sentido em que ele anda: passando pelo pe de um lance que sobe para tras (embaixo do
## X, ou no patamar onde o lance de cima comeca) ele nao "escala" os degraus de tras da mascara.
func _sobe_fino(sentido: int) -> void:
	if not _colisao.fino_conta() or sentido == 0:
		return
	var x := _corpo.posicao.x
	var pe := roundf(_corpo.posicao.y)
	for h in range(DEGRAU_MAX, 0, -1):
		var y := pe - h
		var degrau := Solids.fino_em(_colisao.solidos, _colisao.mascara(x, y + 1.0), y,
			_colisao.fino_camada, sentido)
		if degrau.is_empty():
			continue
		if not Solids.hits(_colisao.solidos, _colisao.mascara(x, y)):
			_corpo.posicao.y = y
		return  # com teto ou parede em cima, fica onde esta


## Escada (blocos diagonais): no chao, um degrau de ate 4 px na frente e subido andando.
func _sobe_degrau() -> bool:
	if _corpo.spdv < 0.0 or not _colisao.no_chao():
		return false
	var pos := _corpo.posicao
	var spdh := _corpo.spdh
	if not Solids.escada_perto(_colisao.solidos, pos + Vector2(signf(spdh) * 8.0, -2.0)):
		return false
	for h in range(1, DEGRAU_MAX + 1):
		if not _colisao.place_meeting(pos.x + spdh, pos.y - h):
			_corpo.posicao = Vector2(pos.x + spdh, pos.y - h)
			return true
	return false
