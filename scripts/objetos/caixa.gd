@tool
class_name Caixa
extends Node2D
## Caixa de madeira 16x16 (decisoes D1/D2): cai com gravidade, e solida (da para subir nela),
## o pato empurra andando contra ela, pega com X/J e arremessa com X/J de novo
## (BAIXO + X/J pousa a caixa na frente). Arremessada, derrota inimigos e pressiona placas.
## No Rei Gaviao a caixa nao tira vida: ATORDOA (gaviao_chefe.gd acerto_de_caixa) e quica.
## Origem = centro da base, no chao (igual ao jogador).
## Se cair para fora do mapa, volta para onde comecou (o puzzle nunca trava).
##
## Este no e a borda com o autoload Game e a arvore: monta os modulos de
## scripts/objetos/caixa/ e chama a queda ou o voo por quadro. Quem esta de fora usa o modulo
## direto (caixa.corpo.state, caixa.corpo.vel, caixa.corpo.inicio, caixa.acerto.acertado);
## aqui ficam so os contratos com outros objetos: solido e peso (get_rect, get_mask), o pato
## (push, pick_up, release, drop, reset_to_start, is_free_at, CARRY_OFFSET), o vento (push) e
## as plataformas (carry_by).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Solids := preload("res://scripts/nucleo/solids.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")

const THROW_SPEED := Vector2(3.5, -2.5)
const CARRY_OFFSET := Vector2(0, -15)  # acima da cabeca do pato
const LARGURA := 16.0
const Z_NO_COLO := -450  # na frente do jogador
## Abaixo do fundo da sala (px) a caixa conta como perdida e volta ao inicio.
const SOBRA_ABAIXO_DA_SALA := 64

## So muda o desenho: caixa de madeira ou fardo de feno (fazenda).
@export_enum("Caixa", "Feno") var aparencia := 0:
	set(v):
		aparencia = v
		queue_redraw()

var corpo: CorpoCaixa
var acerto: AcertoCaixa
var _colisao: ColisaoCaixa
var _boia: BoiaCaixa
var _queda: QuedaCaixa
var _voo: VooCaixa
var _desvio := Vector2.ZERO  # do desenho, em cima do que se move


func _ready() -> void:
	add_to_group("caixa")
	add_to_group("weight")
	add_to_group("sombra")
	_montar_modulos()
	_set_solid(true)


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	match corpo.state:
		"carried":
			_seguir_quem_carrega()
		"thrown":
			_voo.passo()
		_:
			_queda.passo()
	if position.y > Game.sala.room_height + SOBRA_ABAIXO_DA_SALA:
		reset_to_start()


func _process(_delta: float) -> void:
	if Engine.is_editor_hint():
		return
	var novo := desvio_do_desenho()
	if novo != _desvio:
		_desvio = novo
		queue_redraw()


## Contrato de PassageirosPlataforma: no colo, a do pato; parada, a de quem a segura.
func desvio_do_desenho() -> Vector2:
	match corpo.state:
		"carried":
			return (corpo.carrier as Player).desvio_do_desenho() if is_instance_valid(corpo.carrier) else Vector2.ZERO
		"idle":
			return PassageirosPlataforma.desvio_do_apoio(get_tree(), get_mask())
	return Vector2.ZERO


## Som do passo do pato em cima (contrato de PassosPato).
func som_do_chao() -> String:
	return "madeira"


## Retangulo solido (grupo "solid").
func get_rect() -> Rect2:
	return corpo.retangulo()


## Mesma area, para placas de pressao e inimigos.
func get_mask() -> Rect2:
	return corpo.retangulo()


func is_free_at(p: Vector2) -> bool:
	return _colisao.livre_em(p)


# ---------------------------------------------------------------- jogador e cenario
## Empurrada pelo pato ou pelo vento: anda dx (pixel a pixel, para encostar certinho). Devolve
## se andou. Caindo nao empurra (boiando pode).
func push(dx: float) -> bool:
	if corpo.state != "idle" or dx == 0.0:
		return false
	var snap := _colisao.solidos()
	if not _colisao.apoiada(snap) and _boia.agua_aqui() == null:
		return false
	var start := position.x
	var step := signf(dx)
	var remaining := absf(dx)
	while remaining > 0.0:
		var s := minf(1.0, remaining) * step
		if _colisao.bate(snap, CorpoCaixa.retangulo_em(position + Vector2(s, 0))):
			break
		position.x += s
		remaining -= absf(s)
	return position.x != start


## Levada por uma plataforma movel (plataforma.gd, tronco_boiando.gd).
func carry_by(d: Vector2, platform: Node) -> void:
	if corpo.state != "idle":
		return
	var snap := _colisao.solidos()
	if d.x != 0.0 and not _colisao.bate(snap, CorpoCaixa.retangulo_em(position + Vector2(d.x, 0)), [platform]):
		position.x += d.x
	position.y += d.y


func pick_up(by: Node2D) -> void:
	corpo.state = "carried"
	corpo.carrier = by
	corpo.vel = Vector2.ZERO
	_set_solid(false)
	z_as_relative = false
	z_index = Z_NO_COLO
	position = by.position + CARRY_OFFSET


## Solta a partir de onde esta (acima da cabeca). dir = -1/1; gentle = so pousar na frente.
## Devolve false se nao havia espaco.
func release(dir: int, gentle: bool) -> bool:
	if gentle:
		return _pousar_na_frente(dir)
	if not is_free_at(position):
		return false
	corpo.vel = Vector2(THROW_SPEED.x * dir, THROW_SPEED.y)
	corpo.state = "thrown"
	acerto.acertado = null
	corpo.carrier = null
	z_as_relative = true
	z_index = 0
	Game.audio.play_sfx("throw")
	return true


## Pato machucou/reapareceu: a caixa cai de onde esta, do lado dele se ali em cima nao cabe, ou volta
## ao inicio se presa.
func drop() -> void:
	position = _lugar_para_largar()
	corpo.vel = Vector2.ZERO
	_pousar()


## Volta para onde comecou (pato reapareceu no checkpoint carregando a caixa, ou caiu do mapa).
func reset_to_start() -> void:
	position = corpo.inicio
	corpo.vel = Vector2.ZERO
	_pousar()


# ---------------------------------------------------------------- desenho
func _draw() -> void:
	var bob := _boia.deslocamento_desenho() if _boia != null else 0.0
	Sprites.draw_frame(self, "feno" if aparencia == 1 else "caixa", Rect2(_desvio.x - 8.0, _desvio.y - 16.0 + bob, 16, 16))


# ---------------------------------------------------------------- interno
func _pousar_na_frente(dir: int) -> bool:
	var spot := corpo.carrier.position + Vector2(dir * LARGURA, 0)
	if not is_free_at(spot):
		return false
	position = spot
	corpo.vel = Vector2.ZERO
	_pousar()
	return true


func _lugar_para_largar() -> Vector2:
	if is_free_at(position):
		return position
	if not is_instance_valid(corpo.carrier):
		return corpo.inicio
	for lado: float in [-LARGURA, LARGURA]:
		var ao_lado := corpo.carrier.position + Vector2(lado, 0.0)
		if is_free_at(ao_lado):
			return ao_lado
	return corpo.inicio


func _seguir_quem_carrega() -> void:
	if not is_instance_valid(corpo.carrier):
		drop()
		return
	position = corpo.carrier.position + CARRY_OFFSET


func _pousar() -> void:
	corpo.state = "idle"
	acerto.acertado = null
	corpo.carrier = null
	z_as_relative = true
	z_index = 0
	_set_solid(true)


func _set_solid(on: bool) -> void:
	if on:
		add_to_group("solid")
	elif is_in_group("solid"):
		remove_from_group("solid")


func _montar_modulos() -> void:
	corpo = CorpoCaixa.new(self)
	_colisao = ColisaoCaixa.new(corpo, _solidos, _achar_pato, self)
	_boia = BoiaCaixa.new(corpo, _listar_aguas)
	_queda = QuedaCaixa.new(corpo, _colisao, _boia, queue_redraw)
	acerto = AcertoCaixa.new(corpo, _listar_inimigos, _tocar_som, _emitir_particulas, self)
	_voo = VooCaixa.new(corpo, _colisao, acerto, _pousar, _tocar_som, _emitir_particulas)


func _solidos() -> Array:
	return Solids.snapshot(get_tree())


func _achar_pato() -> Player:
	return get_tree().get_first_node_in_group("player") as Player


func _listar_aguas() -> Array:
	return get_tree().get_nodes_in_group("agua")


func _listar_inimigos() -> Array:
	return get_tree().get_nodes_in_group("enemy")


func _tocar_som(nome: String) -> void:
	Game.audio.play_sfx(nome)


func _emitir_particulas(tipo: String, pos: Vector2, qtd: int) -> void:
	Particulas.emit(get_tree(), tipo, pos, qtd)
