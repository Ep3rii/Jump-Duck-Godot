class_name ColisaoCaixa
extends RefCounted
## Perguntas de colisao da caixa (caixa.gd) contra os solidos da fase (solids.gd), sempre sem
## contar a propria caixa.

const Solids := preload("res://scripts/nucleo/solids.gd")

var _corpo: CorpoCaixa
var _solidos: Callable  # () -> Array: Solids.snapshot da fase
var _achar_pato: Callable  # () -> Player (ou null)
var _sem_a_caixa: Array  # [o no da caixa]: o que os testes de colisao ignoram


func _init(corpo: CorpoCaixa, solidos: Callable, achar_pato: Callable, no_da_caixa: Node2D) -> void:
	_corpo = corpo
	_solidos = solidos
	_achar_pato = achar_pato
	_sem_a_caixa = [no_da_caixa]


func solidos() -> Array:
	return _solidos.call()


func bate(snap: Array, r: Rect2, tambem_ignorar: Array = []) -> bool:
	if tambem_ignorar.is_empty():
		return Solids.hits(snap, r, _sem_a_caixa)
	return Solids.hits(snap, r, _sem_a_caixa + tambem_ignorar)


## A caixa caberia em 'p' (centro da base)?
func livre_em(p: Vector2) -> bool:
	return not bate(solidos(), CorpoCaixa.retangulo_em(p))


## Apoiada em algo (solido ou degrau fino) logo abaixo da base.
func apoiada(snap: Array) -> bool:
	var pos := _corpo.posicao
	return Solids.hits_pe(snap, CorpoCaixa.retangulo_em(pos + Vector2(0, 1)), roundf(pos.y), _sem_a_caixa)


## Bloqueado por solidos ou pelo pato (a caixa parada nao cai "dentro" dele).
## pe: fundo da caixa antes de mover (caindo ou parada); com ele os degraus finos (mao unica,
## solids.gd) tambem seguram a caixa. NAN = so os solidos de verdade.
func bloqueado(r: Rect2, snap: Array, pe := NAN) -> bool:
	if bate(snap, r):
		return true
	if not is_nan(pe) and not Solids.fino_em(snap, r, pe).is_empty():
		return true
	if _corpo.carrier != null or _corpo.state != "idle":
		return false
	var p: Player = _achar_pato.call()
	return p != null and r.intersects(p.get_mask())


## O pato em pe em cima dela, ou null.
func pato_em_cima() -> Player:
	var pato: Player = _achar_pato.call()
	if pato == null:
		return null
	var area := _corpo.retangulo()
	var topo := Rect2(area.position.x, area.position.y - 1.0, area.size.x, 1.0)
	var mascara := pato.get_mask()
	return pato if topo.intersects(mascara) and not area.intersects(mascara) else null


## Voando: caindo, pousa tambem nos degraus finos (mao unica) e na cabeca do pato (antes ela o
## atravessava e virava solida com ele dentro: encostado numa parede ele nao andava mais); subindo,
## atravessa.
func bate_voando(snap: Array, r: Rect2, caindo: bool) -> bool:
	if not caindo:
		return bate(snap, r)
	return Solids.hits_pe(snap, r, roundf(_corpo.posicao.y), _sem_a_caixa) or _cai_no_pato(r)


## Chega no pato por cima agora (quem ja estava sobreposto passa: ela esta saindo do colo dele).
func _cai_no_pato(r: Rect2) -> bool:
	var pato: Player = _achar_pato.call()
	if pato == null:
		return false
	var mascara := pato.get_mask()
	return r.intersects(mascara) and not _corpo.retangulo().intersects(mascara)
