extends Node2D
## Particulas leves (poeira, respingos, bolhas, penas, folhas, brilhos, pedrinhas). Um no
## "Particulas" por cena, criado sob demanda; para junto com a pausa.
## Uso: Particulas.emit(get_tree(), "poeira", posicao, quantidade)
## Bolha, folha, pena, pelo, pedrinha e brilho sao desenhados por quadro das tiras 1:1 de
## tools/arte/revisao_12_ambiente.py (bolhas.png e particulas.png, celulas 8x8 com o desenho
## centrado em (4,4)) e brilho_mini.png (lote 3); a fisica e a mesma. Sem a arte, o desenho em
## codigo de reserva. Poeira, pouso, anel, respingo e vento seguem em codigo (1-3 px).

const MAX := 400
const Sprites := preload("res://scripts/nucleo/sprites.gd")

const ART_BOLHAS := "bolhas"  # linhas: 0 pequena, 1 media, 2 grande (3 = domo do jacare)
const ART_PARTICULAS := "particulas"
const ART_BRILHO := "brilho_mini"
const CELULA := Vector2(8, 8)
## linhas de particulas.png
const LINHA := {"folha": 0, "folha_outono": 1, "pena": 2, "pelo": 3, "pelo_branco": 4, "pedrinha": 5}

## [cor, cor alternativa, gravidade, arrasto, vida (frames), tamanho]
## Todas opacas e da Endesga 32 (tools/arte/pixelkit.py): nada de alfa nem cor fora da paleta.
## No desenho a posicao e arredondada e o tamanho e inteiro (bloquinhos presos a grade).
const KINDS := {
	"poeira": [Color("#ead4aa"), Color("#c0cbdc"), -0.02, 0.90, 24, 3.0],
	"pouso": [Color("#ead4aa"), Color("#c0cbdc"), -0.01, 0.88, 22, 2.5],
	"anel": [Color("#ffffff"), Color("#c0cbdc"), 0.0, 0.86, 16, 2.0],
	"respingo": [Color("#ffffff"), Color("#2ce8f5"), 0.22, 0.98, 40, 2.0],
	"bolha": [Color("#ffffff"), Color("#2ce8f5"), -0.04, 0.97, 50, 2.0],
	"pena": [Color("#b86f50"), Color("#ead4aa"), 0.03, 0.95, 90, 3.0],
	"pelo": [Color("#f77622"), Color("#ffffff"), 0.05, 0.93, 40, 2.0],
	"folha": [Color("#63c74d"), Color("#feae34"), 0.015, 0.97, 220, 2.0],
	"brilho": [Color("#fee761"), Color("#ffffff"), -0.01, 0.93, 34, 2.0],
	"pedrinha": [Color("#8b9bb4"), Color("#5a6988"), 0.25, 0.98, 50, 2.0],
	"vento": [Color("#ffffff"), Color("#c0cbdc"), 0.0, 1.0, 60, 1.0],
}

var _parts: Array = []  # cada uma: [pos, vel, vida, vida_max, tipo, cor, tamanho, fase]
var _rng := RandomNumberGenerator.new()
var _arte_bolhas := false
var _arte_particulas := false
var _arte_brilho := false


func _ready() -> void:
	z_index = -440
	_rng.seed = 4242
	_arte_bolhas = Sprites.has_art(ART_BOLHAS)
	_arte_particulas = Sprites.has_art(ART_PARTICULAS)
	_arte_brilho = Sprites.has_art(ART_BRILHO)


## Solta 'count' particulas do tipo 'kind' em 'pos'. 'dir' empurra todas numa direcao.
static func emit(tree: SceneTree, kind: String, pos: Vector2, count := 6, dir := Vector2.ZERO) -> void:
	var scene := tree.current_scene
	if scene == null or not KINDS.has(kind):
		return
	var node := scene.get_node_or_null("Particulas")
	if node == null:
		node = Node2D.new()
		node.name = "Particulas"
		node.set_script(load("res://scripts/cenario/particulas.gd"))
		scene.add_child(node)
	node.spawn(kind, pos, count, dir)


func spawn(kind: String, pos: Vector2, count: int, dir: Vector2) -> void:
	var k: Array = KINDS[kind]
	for i in count:
		if _parts.size() >= MAX:
			_parts.pop_front()
		var v := _velocidade_inicial(kind, i, count) + dir
		var col: Color = k[0] if _rng.randf() < 0.6 else k[1]
		var life: int = int(k[4] * _rng.randf_range(0.75, 1.25))
		_parts.append([pos + Vector2(_rng.randf_range(-2, 2), _rng.randf_range(-1, 1)), v, life,
			life, kind, col, k[5] * _rng.randf_range(0.7, 1.3), _rng.randf() * TAU])


## Velocidade de saida da particula i (de count) do tipo 'kind' (antes do empurrao 'dir').
func _velocidade_inicial(kind: String, i: int, count: int) -> Vector2:
	match kind:
		"poeira":
			return Vector2(_rng.randf_range(-0.6, 0.6), _rng.randf_range(-0.6, -0.1))
		"pouso":
			var side := -1.0 if i % 2 == 0 else 1.0
			return Vector2(side * _rng.randf_range(0.6, 1.6), _rng.randf_range(-0.4, -0.1))
		"anel":
			var a := TAU * i / maxf(1.0, count)
			return Vector2(cos(a), sin(a) * 0.5) * 1.6
		"respingo":
			return Vector2(_rng.randf_range(-1.4, 1.4), _rng.randf_range(-3.2, -1.2))
		"bolha":
			return Vector2(_rng.randf_range(-0.2, 0.2), _rng.randf_range(-0.8, -0.4))
		"pena", "pelo":
			return Vector2(_rng.randf_range(-1.6, 1.6), _rng.randf_range(-2.0, -0.4))
		"folha":
			return Vector2(_rng.randf_range(-0.3, 0.3), _rng.randf_range(0.1, 0.3))
		"brilho":
			var a := _rng.randf() * TAU
			return Vector2(cos(a), sin(a)) * _rng.randf_range(0.5, 1.6)
		"pedrinha":
			return Vector2(_rng.randf_range(-1.5, 1.5), _rng.randf_range(-2.5, -0.5))
	return Vector2.ZERO  # vento


func _process(_delta: float) -> void:
	var i := 0
	while i < _parts.size():
		var p: Array = _parts[i]
		var k: Array = KINDS[p[4]]
		p[2] -= 1
		if p[2] <= 0:
			_parts.remove_at(i)
			continue
		var v: Vector2 = p[1]
		v.y += k[2]
		v *= k[3]
		if p[4] in ["pena", "folha"]:
			# cai balancando de um lado para o outro
			p[7] += 0.08
			v.x += sin(p[7]) * 0.05
			v.y = minf(v.y, 0.6)
		p[1] = v
		p[0] += v
		i += 1
	queue_redraw()


## Quadro q (0..15) da linha 'linha' de uma tira de celulas 8x8, centrado em o (1:1).
func _celula(nome: String, linha: int, q: int, o: Vector2) -> void:
	draw_texture_rect_region(Sprites.art(nome), Rect2(o - Vector2(4, 4), CELULA),
		Rect2(posmod(q, 16) * CELULA.x, linha * CELULA.y, CELULA.x, CELULA.y))


## Desenha pela arte as particulas que tem tira; devolve false para cair no desenho em codigo.
func _draw_arte(p: Array, t: float, o: Vector2) -> bool:
	var kind: String = p[4]
	if not _tem_arte_de(kind):
		return false
	var vida := clampi(int((1.0 - t) * 16.0), 0, 15)  # vida inteira em 16 quadros
	match kind:
		"bolha":
			# nasce, sobe oscilando (o balanco ja esta no desenho) e estoura no fim da vida
			var s: float = p[6]
			_celula(ART_BOLHAS, 0 if s < 1.8 else (1 if s < 2.4 else 2), vida, o)
		"brilho":
			_celula(ART_BRILHO, 0, vida, o)
		"folha", "pena":
			# o quadro acompanha o giro (a mesma fase que faz cair balancando)
			var giro: float = p[7] * (1.0 if kind == "pena" else 1.3)
			_celula(ART_PARTICULAS, _linha_da_arte(p), floori(giro / TAU * 16.0), o)
		"pelo", "pedrinha":
			_celula(ART_PARTICULAS, _linha_da_arte(p), floori((p[3] - p[2]) * 0.6 + p[7] * 2.5), o)
	return true


## A tira de arte do tipo 'kind' existe (bolhas.png, brilho_mini.png ou particulas.png)?
func _tem_arte_de(kind: String) -> bool:
	match kind:
		"bolha":
			return _arte_bolhas
		"brilho":
			return _arte_brilho
		"folha", "pena", "pelo", "pedrinha":
			return _arte_particulas
	return false


## Linha de particulas.png: a cor sorteada separa a folha verde da de outono e o pelo laranja
## do branco.
func _linha_da_arte(p: Array) -> int:
	var kind: String = p[4]
	if kind == "folha":
		return LINHA["folha"] if p[5] == KINDS["folha"][0] else LINHA["folha_outono"]
	if kind == "pelo":
		return LINHA["pelo"] if p[5] == KINDS["pelo"][0] else LINHA["pelo_branco"]
	return LINHA[kind]


func _draw() -> void:
	for p: Array in _parts:
		var t: float = float(p[2]) / float(p[3])  # 1 -> 0
		var o: Vector2 = (p[0] as Vector2).round()
		if not _draw_arte(p, t, o):
			_draw_codigo(p, t, o)


## Desenho em codigo (sem tira de arte): bloquinhos de 1-3 px presos a grade.
func _draw_codigo(p: Array, t: float, o: Vector2) -> void:
	var c: Color = p[5]
	var s: float = p[6]
	match p[4]:
		"poeira", "pouso":
			# bloquinho que encolhe em degraus (3 -> 2 -> 1 px)
			_bloquinho(o, clampi(int(ceil(s * t * 1.2)), 1, 3), c)
		"anel":
			var q := 2 if t > 0.5 else 1
			draw_rect(Rect2(o.x - 1, o.y - 1, q, q), c)
		"bolha":
			_bolha(o + Vector2(roundf(sin(p[7] + p[2] * 0.15)), 0.0), s >= 1.5 and t > 0.25, c)
		"pena", "folha":
			# gira no ar: a largura vai de 3 a 1 px (inteira), sempre 2 de altura
			var giro: float = p[7] * (1.0 if p[4] == "pena" else 1.3)
			var w := clampi(roundi(absf(3.0 * cos(giro))), 1, 3)
			draw_rect(Rect2(o.x - floorf(w * 0.5), o.y - 1, w, 2), c)
		"brilho":
			_bloquinho(o, 3 if t > 0.35 else 1, c)
		"vento":
			draw_rect(Rect2(o.x - 3, o.y, 6 if t > 0.3 else 3, 1), c)
		_:
			var q := clampi(roundi(s * (1.0 if t > 0.3 else 0.5)), 1, 3)
			draw_rect(Rect2(o.x - floorf(q * 0.5), o.y - floorf(q * 0.5), q, q), c)


## Bloquinho de q x q px em o; com q = 3 vira um "+" de 3x3 (bolinha de poeira, brilho).
func _bloquinho(o: Vector2, q: int, c: Color) -> void:
	if q != 3:
		draw_rect(Rect2(o.x, o.y, q, q), c)
		return
	draw_rect(Rect2(o.x - 1, o.y, 3, 1), c)
	draw_rect(Rect2(o.x, o.y - 1, 1, 3), c)


## Bolha em codigo: anel de 3x3 sem o meio (bolinha oca); no fim da vida, 1 px.
func _bolha(b: Vector2, oca: bool, c: Color) -> void:
	if not oca:
		draw_rect(Rect2(b.x, b.y, 1, 1), c)
		return
	draw_rect(Rect2(b.x - 1, b.y, 1, 1), c)
	draw_rect(Rect2(b.x + 1, b.y, 1, 1), c)
	draw_rect(Rect2(b.x, b.y - 1, 1, 1), c)
	draw_rect(Rect2(b.x, b.y + 1, 1, 1), c)
