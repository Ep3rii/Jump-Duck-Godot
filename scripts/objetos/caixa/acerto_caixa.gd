class_name AcertoCaixa
extends RefCounted
## A caixa arremessada (caixa.gd) contra os inimigos no caminho: eles levam o golpe e a caixa
## quica para tras e cai. Quem tem acerto_de_caixa() (o Rei Gaviao, gaviao_chefe.gd) decide a
## reacao: atordoar sem tirar vida, so quicar ou deixar a caixa atravessar (""). O contrato e
## por nome porque o grupo "enemy" mistura tipos de Enemy e so o chefe responde a caixa.
## Cada voo acerta um inimigo 1 vez so: quicando ainda encostada nele, a caixa nao volta a bater
## e a virar de lado.

const QUIQUE_X := 0.3  # fracao da velocidade horizontal que volta, invertida
const QUIQUE_Y := -1.5

## Inimigo que esta caixa ja acertou neste voo (zera ao pousar ou ser arremessada de novo).
var acertado: Node = null
var _corpo: CorpoCaixa
var _listar_inimigos: Callable  # () -> Array: os nos do grupo "enemy"
var _tocar_som: Callable  # (nome: String) -> void
var _emitir_particulas: Callable  # (tipo: String, pos: Vector2, qtd: int) -> void
## So a identidade da caixa: e o argumento de acerto_de_caixa(caixa) (o chefe olha a posicao).
var _no_da_caixa: Caixa


func _init(corpo: CorpoCaixa, listar_inimigos: Callable, tocar_som: Callable,
		emitir_particulas: Callable, no_da_caixa: Caixa) -> void:
	_corpo = corpo
	_listar_inimigos = listar_inimigos
	_tocar_som = tocar_som
	_emitir_particulas = emitir_particulas
	_no_da_caixa = no_da_caixa


## Bate no primeiro inimigo do caminho (no maximo um por quadro) e quica.
func bater_no_caminho() -> void:
	for inimigo: Enemy in _listar_inimigos.call():
		if not _encostou_em(inimigo) or not _golpear(inimigo):
			continue
		acertado = inimigo
		_emitir_particulas.call("poeira", _corpo.posicao + Vector2(0, -8), 3)
		_corpo.vel.x = -_corpo.vel.x * QUIQUE_X
		_corpo.vel.y = QUIQUE_Y
		return


func _encostou_em(inimigo: Enemy) -> bool:
	if inimigo == acertado or inimigo.is_queued_for_deletion() or inimigo.hp <= 0:
		return false
	return _corpo.retangulo().intersects(inimigo.get_mask())


## Golpeia o inimigo. Devolve false se a caixa deve atravessar (sem quicar).
func _golpear(inimigo: Enemy) -> bool:
	if not inimigo.has_method("acerto_de_caixa"):
		inimigo.hit(1)
		return true
	var reacao: String = inimigo.acerto_de_caixa(_no_da_caixa)
	if reacao == "":
		return false
	if reacao == "quicou":
		_tocar_som.call("thud")
	return true
