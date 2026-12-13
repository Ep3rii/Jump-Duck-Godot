@tool
extends Dica
## Animal da fazenda (galinha, porco, vaca, ovelha) e os bichos-dica (pedido 2026-12-13: sapo no
## brejo e coruja na torre, no lugar de placas; arte de revisao_40_ideias.py): enfeite sem
## colisao que conversa com o pato.
## Perto dele aparece um baloezinho "..."; apertando CIMA o animal fala a proxima frase (o
## balao das placas, dica.gd: caixa de texto com moldura e letra a letra; cada CIMA passa
## direto para a frase seguinte). Afastou, a conversa recomeca do inicio.
## Arte: tools/arte/revisao_09_bichos.py (antes animais.py). Cada bicho tem tiras de 16 quadros,
## todas olhando para a direita e com o pe na ultima linha: <bicho> (parado), <bicho>_fala
## (falando, enquanto o balao esta aberto) e <bicho>_susto (assusta()); balao_fala e o
## baloezinho "..." de 16x16. Sem uma tira, cai na parada; sem balao_fala, o balao e desenhado.
## Perto do pato o bicho vira para ele. Origem = pe do animal, no chao.

@export_enum("galinha", "porco", "vaca", "ovelha", "sapo", "coruja") var bicho := "galinha":
	set(v):
		bicho = v
		queue_redraw()
@export var olha_esquerda := false:
	set(v):
		olha_esquerda = v
		queue_redraw()
## Frases, na ordem (use "|" para quebrar linha).
@export var falas: PackedStringArray = PackedStringArray(["CÓ CÓ!"])

const QUADROS := 16
const FPS := 8.0        # parado
const FPS_FALA := 12.0  # falando
const FPS_SUSTO := 16.0
const FPS_BALAO := 10.0
## Distancia (px) em que o bicho vira para o pato.
const VIRA_DIST := 64.0

## (perto, herdado de dica.gd: o pato esta perto o bastante para conversar; player.gd nao olha
## para cima com CIMA aqui.)
var fala_atual := -1  # -1 = ainda nao falou nesta visita
var _t := 0.0
var _corpo: Node2D
## Para onde olha agora (comeca no olha_esquerda; vira para o pato quando ele chega perto).
var _olha_esq := false
var _susto := 0.0  # segundos que ainda faltam do susto


## Toca a tira de susto (se existir) por 'duracao' segundos.
func assusta(duracao := 1.0) -> void:
	_susto = duracao
	_t = 0.0


## Tira e FPS do momento: susto > fala > parado (so as que existem).
func _tira() -> Array:
	if _susto > 0.0 and Sprites.has_art(bicho + "_susto"):
		return [bicho + "_susto", FPS_SUSTO]
	if fala_atual >= 0 and Sprites.has_art(bicho + "_fala"):
		return [bicho + "_fala", FPS_FALA]
	return [bicho, FPS]


func _ready() -> void:
	super._ready()
	add_to_group("falante")
	remove_from_group("dica")
	remove_from_group("placa_leitura")
	alcance = 30.0
	# a placa de madeira da dica sai; no lugar dela, o bicho
	for c in get_children(true):
		if c.name == "Placa":
			c.queue_free()
	_corpo = Node2D.new()
	_corpo.name = "Corpo"
	_corpo.z_index = Z_PLACA
	_corpo.draw.connect(_desenha_corpo)
	add_child(_corpo, false, Node.INTERNAL_MODE_FRONT)
	_t = fposmod(position.x * 0.37, 10.0)  # cada bicho num ponto do ciclo
	_olha_esq = olha_esquerda


func _desenha_corpo() -> void:
	if not Sprites.has_art(bicho):
		return
	var tira := _tira()
	var arte: String = tira[0]
	var tam := Sprites.art_size(arte, QUADROS)
	var q := int(_t * float(tira[1])) % QUADROS
	var esq := olha_esquerda if Engine.is_editor_hint() else _olha_esq
	# pivo: meio da largura e a ultima linha (o contorno dos pes) sobre a borda do chao
	Sprites.draw_bicho(_corpo, arte, q, QUADROS, Vector2(floorf(tam.x * 0.5), tam.y - 1.0), esq)
	if perto and fala_atual < 0 and not Engine.is_editor_hint():
		# baloezinho "..." chamando para conversar (bico no centro-baixo do quadro de 16x16)
		if Sprites.has_art("balao_fala"):
			Sprites.draw_art(_corpo, "balao_fala", -8.0, -tam.y - 13.0, int(_t * FPS_BALAO) % 16, 16)
			return
		var y := -tam.y - 12.0 - floorf(absf(sin(_t * 4.0)) * 2.0)
		_corpo.draw_rect(Rect2(-8, y, 16, 9), COL_BUBBLE_EDGE)
		_corpo.draw_rect(Rect2(-7, y + 1, 14, 7), COL_BUBBLE)
		for i in 3:
			_corpo.draw_rect(Rect2(-5 + i * 4, y + 4, 2, 2), Color.WHITE)
		_corpo.draw_rect(Rect2(-1, y + 9, 3, 1), COL_BUBBLE_EDGE)
		_corpo.draw_rect(Rect2(0, y + 10, 1, 1), COL_BUBBLE_EDGE)


func _lines() -> PackedStringArray:
	if fala_atual < 0 or falas.is_empty():
		return PackedStringArray([""])
	# mesmo corte de linha das placas (frases longas quebram dentro da caixa)
	return TextoCaixa.quebra(falas[fala_atual], LARGURA_BALAO)


func _process(delta: float) -> void:
	_t += delta
	_susto = maxf(_susto - delta, 0.0)
	if _corpo != null:
		_corpo.queue_redraw()
	var target := 0.0
	if Engine.is_editor_hint():
		_aberto_no_editor()
		target = 1.0
	elif _conversa(get_tree().get_first_node_in_group("player") as Player):
		target = 1.0
	var before := _show
	_show = move_toward(_show, target, delta * 6.0)
	_escreve(delta)
	_redesenha_balao(before)


## No editor o balao fica aberto na primeira fala, inteira.
func _aberto_no_editor() -> void:
	perto = false
	fala_atual = 0
	_letras = 1e9


## Pato perto: o bicho vira para ele e CIMA passa para a proxima fala. Devolve se o balao abre.
func _conversa(p: Player) -> bool:
	perto = p != null and Game.estado.game_state == "playing" \
		and absf(p.position.x - position.x) < alcance and absf(p.position.y - position.y) < 32.0
	_vira_para(p)
	if not perto:
		fala_atual = -1
	elif Input.is_action_just_pressed("up") and not falas.is_empty():
		fala_atual = (fala_atual + 1) % falas.size()
		_letras = 0.0  # a frase nova e escrita letra a letra (dica.gd _escreve)
		Game.audio.play_sfx("select")
	aberta = perto and fala_atual >= 0
	return aberta


## Vira para o pato quando ele chega perto (longe, volta a olhar para onde estava posto).
func _vira_para(p: Player) -> void:
	if p == null or absf(p.position.x - position.x) >= VIRA_DIST or absf(p.position.y - position.y) >= 48.0:
		_olha_esq = olha_esquerda
		return
	if absf(p.position.x - position.x) > 2.0:
		_olha_esq = p.position.x < position.x


## Sem a seta de ler da placa: so redesenha enquanto o balao aparece ou some.
func _redesenha_balao(before: float, _icone_antes: float = 0.0) -> void:
	if _balao == null:
		if _show != before or Engine.is_editor_hint():
			queue_redraw()
		return
	_balao.visible = is_visible_in_tree()
	if _show > 0.0 or before > 0.0:
		_balao.global_transform = global_transform
		_balao.queue_redraw()


## O balao fica acima da cabeca do bicho (a dica o poe acima da placa, 22 px).
func _desenha_balao(n: CanvasItem) -> void:
	if _show <= 0.01:
		return  # o convite para conversar e o baloezinho "..." (_desenha_corpo), nao a seta da placa
	var dy := 0.0
	if Sprites.has_art(bicho):
		dy = Sprites.art_size(bicho, QUADROS).y - 20.0
	n.draw_set_transform(Vector2(0, -dy))
	super._desenha_balao(n)
	n.draw_set_transform(Vector2.ZERO)
