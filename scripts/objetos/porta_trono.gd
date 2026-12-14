@tool
extends Node2D
## Porta grande do topo da torre (fim da fase 9, fase8.tscn; pedido 2026-12-13): arte assets/sprites/arte/porta_trono_grande.png
## (16 quadros de 64x96; 0 = fechada e trancada, 1..3 a fechadura solta, 4..15 abrindo).
## Fechada, e solida e a camera nao passa dela (Game.sala.camera_limit = o corredor ate a porta):
## o que ha do outro lado so aparece quando ela abre. Abre quando o pato chega nela com a
## chave dourada do Rei (Game.progresso.chave_rei, ganha na Sala do Trono): a fechadura gira, as folhas
## abrem, a camera e solta e o pato entra sozinho (player.caminhada.conduzir) ate 'entrar_ate' px depois
## da porta, onde a arena do chefe final fecha. Sem a chave, uma legenda avisa.
## Origem = centro de baixo (a soleira, no chao).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const ARTE := "porta_trono_grande"
const QUADROS := 16
const LARGURA_SOLIDA := 24.0
const ALCANCE := 22.0  # px antes da porta em que o pato "usa" a chave
const ABRIR_QUADROS := 96  # quadros de fisica da animacao inteira

## Quantos px depois da porta o pato anda sozinho ao entrar.
@export var entrar_ate := 96.0
## A camera fica presa ao corredor (nao mostra o outro lado) enquanto a porta esta fechada.
@export var esconde_o_outro_lado := true

var estado := "fechada"  # fechada | abrindo | aberta
var _t := 0
var _aviso_ate := 0
var _camera_presa := false
var _time := 0.0


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	add_to_group("solid")
	add_to_group("porta_trono")
	add_to_group("luz")


func luzes() -> Array:
	if estado == "fechada":
		return [[global_position + Vector2(0, -48), 30.0, Color(1.0, 0.9, 0.6), 0.6]]
	return [[global_position + Vector2(0, -40), 60.0, Color(1.0, 0.95, 0.8), 0.9]]


## Solido enquanto nao abriu por completo (solids.gd).
func get_rect() -> Rect2:
	if estado == "aberta":
		return Rect2()
	return Rect2(roundf(position.x) - LARGURA_SOLIDA * 0.5, roundf(position.y) - 96.0, LARGURA_SOLIDA, 96.0)


func quadro() -> int:
	if estado == "fechada":
		return 0
	if estado == "aberta":
		return QUADROS - 1
	return clampi(int(float(_t) / ABRIR_QUADROS * QUADROS), 0, QUADROS - 1)


func aberta() -> bool:
	return estado == "aberta"


## Abre na hora (testes) ou com a animacao.
func abrir(na_hora := false) -> void:
	if estado != "fechada":
		return
	estado = "aberta" if na_hora else "abrindo"
	_t = 0
	Game.audio.play_sfx("unlock")
	if na_hora:
		_soltar_camera()


func _soltar_camera() -> void:
	if _camera_presa:
		_camera_presa = false
		Game.sala.camera_soltar_quadros = 50
		Game.sala.camera_limit = Rect2()


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	if estado == "fechada" and esconde_o_outro_lado and not _camera_presa and Game.sala.camera_limit == Rect2():
		# corredor ate a porta (a fase mede o resto); begin_level ja zerou o limite antes
		_camera_presa = true
		Game.sala.camera_limit = Rect2(0, 0, position.x + LARGURA_SOLIDA * 0.5, Game.sala.room_height)
	var p := get_tree().get_first_node_in_group("player") as Player
	match estado:
		"fechada":
			_passo_fechada(p)
		"abrindo":
			_passo_abrindo(p)


## Pato encostado na porta: com a chave do Rei ela abre; sem, o aviso (no maximo a cada 4 s).
func _passo_fechada(p: Player) -> void:
	if p == null or p.corpo.player_state != "alive":
		return
	var perto: bool = absf(p.position.y - position.y) < 8.0 and p.position.x < position.x \
		and p.position.x > position.x - LARGURA_SOLIDA * 0.5 - ALCANCE
	if not perto:
		return
	if Game.progresso.chave_rei:
		abrir()
		p.caminhada.conduzir(p.position.x, ABRIR_QUADROS + 30)  # para o pato enquanto a porta abre
	elif Engine.get_physics_frames() > _aviso_ate:
		_aviso_ate = Engine.get_physics_frames() + 240
		Game.audio.play_sfx("denied")
		Game.legendas.legendar(["A PORTA ESTÁ TRANCADA... FALTA A CHAVE DOURADA DO REI!"], 3.0, false)


func _passo_abrindo(p: Player) -> void:
	_t += 1
	if _t == 12:
		Game.audio.play_sfx("key")
	if _t == 40:
		Game.audio.play_sfx("door")
	if _t < ABRIR_QUADROS:
		return
	estado = "aberta"
	_soltar_camera()
	if p != null:
		p.caminhada.conduzir(position.x + entrar_ate)


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


func _draw() -> void:
	if not Sprites.has_art(ARTE):
		draw_rect(Rect2(-32, -96, 64, 96), Color("#3e2731"))
		return
	Sprites.draw_art(self, ARTE, -32.0, -96.0, quadro(), QUADROS)
