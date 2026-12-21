class_name RabadaJacare
extends RefCounted
## RABADA do jacare gigante (fase de vida 2, pedido 2026-12-13): na superficie ele vira a cauda
## para o pato, ergue a cauda (quadros 0-5 de chefe_jacare_rabada.png), bate na agua (6-9) e se
## recompoe (10-15). A batida solta uma ONDA que corre pela superficie na direcao do pato ate a
## margem: quem esta na linha d'agua ou em pe num tronco leva dano; tem de pular por cima dela.
## A onda continua correndo depois que ele volta a nadar (passo_onda vale em qualquer estado).
## Rabada nao e abertura: o pisao so vale preso ou tonto (VidaJacare).

const RABADA_TIME := 64  # 16 quadros de 4 quadros de fisica
const QUADRO_BATIDA := 7  # quadro da arte em que a cauda bate na agua (a onda sai dali)
const ONDA_SPEED := 1.75
const ONDA_W := 24.0  # largura que machuca (a arte tem 32, a crista e o rastro de espuma)
const ONDA_H := 14.0  # altura acima da linha d'agua
const CAUDA_X := 40.0  # do pivo ate a ponta da cauda (meia arte de 88)

var onda_ativa := false
var onda_x := 0.0
var onda_dir := 1

var _corpo: CorpoJacare
var _tocar_som: Callable  # (nome: String) -> void
var _emitir_particulas: Callable  # (tipo: String, pos: Vector2, qtd: int) -> void


func _init(corpo: CorpoJacare, tocar_som: Callable, emitir_particulas: Callable) -> void:
	_corpo = corpo
	_tocar_som = tocar_som
	_emitir_particulas = emitir_particulas


## Sobe a superficie de costas para o pato (a cauda aponta para ele) e comeca a erguer a cauda.
func comecar(p: Node2D) -> void:
	var px := p.position.x if p != null else _corpo.posicao.x + 1.0
	_corpo.dir = -1 if px > _corpo.posicao.x else 1
	_corpo.state = "rabada"
	_corpo.timer = RABADA_TIME
	_corpo.mouth = 0.0
	_tocar_som.call("jacare_rabo")


## Quadro da arte (0..15) pelo tempo que passou.
func quadro() -> int:
	return clampi(int((RABADA_TIME - _corpo.timer) * 16.0 / RABADA_TIME), 0, 15)


## Rabada em curso. Devolve true quando acaba (volta a nadar).
func passo() -> bool:
	_corpo.posicao.y = move_toward(_corpo.posicao.y, _corpo.surface(), 1.5)
	var batida_em := RABADA_TIME - int(QUADRO_BATIDA * RABADA_TIME / 16.0)
	if _corpo.timer == batida_em:
		_soltar_onda()
	return _corpo.timer <= 0


## A onda andando (chamado todo quadro): machuca o pato que ela pega e some na margem.
func passo_onda(p: Player) -> void:
	if not onda_ativa:
		return
	onda_x += ONDA_SPEED * onda_dir
	var lago := _corpo.water.get_rect()
	if onda_x < lago.position.x + ONDA_W * 0.5 or onda_x > lago.end.x - ONDA_W * 0.5:
		onda_ativa = false
		_emitir_particulas.call("respingo", Vector2(onda_x, _corpo.water.surface_y()), 6)
		return
	if p != null and p.corpo.player_state == "alive" and onda_rect().intersects(p.get_mask()):
		p.dano.tomar_dano(onda_x - onda_dir * 8.0)


func onda_rect() -> Rect2:
	var topo := _corpo.water.surface_y() - ONDA_H
	return Rect2(onda_x - ONDA_W * 0.5, topo, ONDA_W, ONDA_H)


func apagar_onda() -> void:
	onda_ativa = false


func _soltar_onda() -> void:
	onda_dir = -_corpo.dir  # a cauda aponta para o pato: a onda vai para la
	onda_x = _corpo.posicao.x + CAUDA_X * onda_dir
	onda_ativa = true
	_tocar_som.call("splash")
	_emitir_particulas.call("respingo", Vector2(onda_x, _corpo.water.surface_y()), 10)
