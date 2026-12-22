class_name ReiCacador
extends Node2D
## O Rei Gaviao cacando o pato antes da luta final (fase 10, telhados e revoada): a sombra dele procura o
## pato, para e avisa por 1 segundo, e ele mergulha ali. Decisao do dono (2026-12-22): o mergulho tira 1
## coracao. Ele fura o telhado fraco e espanta o bando; debaixo de uma laje o pato esta a salvo. Nao e
## inimigo: nao leva golpe. Fora de 'area' ele descansa.
## Arte: chefe_gaviao.png (TiraGaviao) e sombra_gaviao.png.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Solids := preload("res://scripts/nucleo/solids.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")

const BLOCO := 16.0
const PROCURANDO := 40  # quadros em que a sombra segue o pato
const AVISO := 60
const DESCIDA := 14
const NO_CHAO := 16
const SUBIDA := 34
const VELOCIDADE_DA_SOMBRA := 3.0
const CORPO := Vector2(34.0, 26.0)
const PE := 19.0  # do centro do corpo ate o fundo da arte
const ALTURA_DE_FORA := 90.0  # px acima da area: fora da tela
const SOMBRA := Vector2(48.0, 8.0)
const QUADROS := 16
const TREMOR := Vector2(2.0, 10.0)  # px, quadros
const Z := -445  # na frente do pato e dos bandos

## Onde ele caca (px do mundo); o topo e de onde se procura o primeiro chao.
@export var area := Rect2()
## Quadros de descanso entre dois mergulhos.
@export var descanso := 130

var estado := "longe"  # longe | procurando | aviso | descida | no_chao | subida
var _t := 0
var _anim := 0.0
var _x := 0.0  # onde a sombra esta
var _chao := 0.0
var _bando: Bando = null
var _do_meio_do_bando := 0.0


func _ready() -> void:
	z_as_relative = false
	z_index = Z
	_t = descanso


func _physics_process(_delta: float) -> void:
	if Game.estado.game_state != "playing":
		return
	var pato := get_tree().get_first_node_in_group("player") as Player
	if pato == null:
		return
	_anim += 1.0
	_t -= 1
	match estado:
		"longe":
			_passo_longe(pato)
		"procurando":
			_passo_procurando(pato)
		"aviso":
			_passo_aviso()
		"descida":
			_passo_descida(pato)
		"no_chao", "subida":
			_passo_depois()
	queue_redraw()


func _ao_alcance(pato: Player) -> bool:
	return pato.corpo.player_state == "alive" and area.has_point(pato.position)


func _muda(novo: String, quadros: int) -> void:
	estado = novo
	_t = quadros


func _passo_longe(pato: Player) -> void:
	if _t > 0 or not _ao_alcance(pato):
		return
	_x = pato.position.x
	_achar_o_chao()
	_muda("procurando", PROCURANDO)
	Game.audio.play_sfx("swoop")


func _passo_procurando(pato: Player) -> void:
	if not _ao_alcance(pato):
		_muda("longe", descanso)
		return
	_x = move_toward(_x, pato.position.x, VELOCIDADE_DA_SOMBRA)
	_achar_o_chao()
	if _t <= 0:
		_muda("aviso", AVISO)
		Game.audio.play_sfx("screech")


## Marcado um bando, a sombra vai com ele: o pato se salva pulando para o outro.
func _passo_aviso() -> void:
	if is_instance_valid(_bando):
		_x = _bando.global_position.x + _do_meio_do_bando
		_chao = _bando.global_position.y
	else:
		_achar_o_chao()
	if _t <= 0:
		_muda("descida", DESCIDA)
		Game.audio.play_sfx("swoop")


func _passo_descida(pato: Player) -> void:
	if get_mask().intersects(pato.get_mask()):
		pato.dano.tomar_dano(_x)
	if _t > 0:
		return
	_bater()
	_muda("no_chao", NO_CHAO)


func _passo_depois() -> void:
	if _t > 0:
		return
	if estado == "no_chao":
		_muda("subida", SUBIDA)
		return
	_muda("longe", descanso)


func _bater() -> void:
	Game.audio.play_sfx("thud")
	Particulas.emit(get_tree(), "pena", Vector2(_x, _chao - 8.0), 6)
	Game.sala.tremor.comecar(TREMOR.x, int(TREMOR.y))
	if is_instance_valid(_bando):
		_bando.espantar()
	var golpe := Rect2(_x - CORPO.x * 0.5, _chao - 4.0, CORPO.x, 8.0)
	for telhado: TelhadoFraco in get_tree().get_nodes_in_group("telhado_fraco"):
		if golpe.intersects(telhado.get_rect()):
			telhado.furar()


## O corpo dele agora (o centro anda do alto ate o chao marcado).
func get_mask() -> Rect2:
	return Rect2(_centro() - CORPO * 0.5, CORPO)


func _centro() -> Vector2:
	var no_alto := area.position.y - ALTURA_DE_FORA
	var embaixo := _chao - PE
	match estado:
		"descida":
			return Vector2(_x, lerpf(no_alto, embaixo, 1.0 - float(_t) / DESCIDA))
		"no_chao":
			return Vector2(_x, embaixo)
		"subida":
			return Vector2(_x, lerpf(no_alto, embaixo, float(_t) / SUBIDA))
	return Vector2(_x, no_alto)


## O primeiro chao abaixo do topo da area na coluna da sombra (laje, telhado ou bando).
func _achar_o_chao() -> void:
	var coluna := Rect2(_x - 4.0, area.position.y, 8.0, area.size.y)
	_chao = area.end.y
	_bando = null
	for solido in get_tree().get_nodes_in_group("solid"):
		var corpo: Rect2 = solido.get_rect()
		if corpo.intersects(coluna) and corpo.position.y < _chao:
			_chao = corpo.position.y
			_bando = solido as Bando
	_do_meio_do_bando = 0.0 if _bando == null else _x - _bando.global_position.x
	var camadas := [[], get_tree().get_nodes_in_group("solid_tiles")]
	var y := area.position.y
	while y < _chao:
		if Solids.hits(camadas, Rect2(coluna.position.x, y, coluna.size.x, BLOCO)):
			_chao = y
			_bando = null
			return
		y += BLOCO


func _draw() -> void:
	if estado == "longe":
		return
	if estado in ["procurando", "aviso", "descida"]:
		_desenhar_sombra()
	if estado in ["descida", "no_chao", "subida"]:
		_desenhar_rei()


## Parada, a sombra pulsa: e o aviso.
func _desenhar_sombra() -> void:
	var quadro := int(_anim * (0.8 if estado == "aviso" else 0.3)) % QUADROS
	var canto := (Vector2(_x - SOMBRA.x * 0.5, _chao - SOMBRA.y * 0.5) - global_position).round()
	Sprites.draw_art(self, "sombra_gaviao", canto.x, canto.y, quadro, QUADROS)


func _desenhar_rei() -> void:
	var bloco := TiraGaviao.B_VOO if estado == "subida" else TiraGaviao.B_MERGULHO
	var quadro := bloco + (int(_anim * 0.8) % 16 if estado == "subida" else 8 + int(_anim * 0.5) % 8)
	var medida := TiraGaviao.quadro_arte()
	var canto := (_centro() - TiraGaviao.pivo() - global_position).round()
	draw_texture_rect_region(Sprites.art(TiraGaviao.ARTE), Rect2(canto, Vector2(medida.x, medida.y)),
		Rect2(quadro * medida.x, 0.0, medida.x, medida.y))
