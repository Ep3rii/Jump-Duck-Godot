extends Node2D
## Sombras projetadas no chao. A luz vem de cima e da ESQUERDA (o sol fica a esquerda no ceu),
## entao a sombra cai embaixo e um pouco a direita de quem a faz, e encolhe conforme o bicho
## sobe. Em pixel: formas em degraus de 1 px e UM so nivel de sombra, sem alfa nem degrade.
## Cada pixel embaixo da sombra vira o tom de sombra da propria cor na Endesga 32 (grama ->
## grama escura, terra -> terra escura; PixelFx.material_sombra()), entao tudo continua na paleta.
##
## Quem faz sombra:
## - nos do grupo "sombra" (pato, inimigos, caixas, itens): a sombra fica embaixo da mascara
##   de colisao (get_mask); sombra_largura() -> float muda a largura (0 = sem sombra agora);
## - nos do grupo "sombra_cenario" (arvore, moinho, celeiro...) com sombra_chao() -> Rect2
##   (x inicial, y do chao, comprimento): uma faixa de sombra deitada na grama.

const Solids := preload("res://scripts/nucleo/solids.gd")
const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")

## Cor do desenho (o shader troca pelo tom de sombra do que esta embaixo; sem o shader, a
## sombra fica no tom mais escuro da paleta, #181425).
const COR := Color("#181425")
const ALCANCE := 112.0  # altura maxima em que ainda aparece sombra no chao
const DESVIO := 0.22  # quanto a sombra anda para a direita por px de altura

var _snap: Array = []


func _ready() -> void:
	material = PixelFx.material_sombra()


func _process(_delta: float) -> void:
	queue_redraw()


## Y do primeiro chao solido abaixo de (x, y), ou -1 se nao houver ate ALCANCE.
func chao_abaixo(x: float, y: float, exclude: Array) -> float:
	var passo := 8.0
	var d := 0.0
	while d < ALCANCE:
		if Solids.hits(_snap, Rect2(x - 1.0, y + d, 2.0, passo), exclude):
			return _chao_no_pixel(x, y + d, passo, exclude)
		d += passo
	return -1.0


## Dentro do trecho [topo, topo + passo) que ja colide: o primeiro pixel solido.
func _chao_no_pixel(x: float, topo: float, passo: float, exclude: Array) -> float:
	var fino := 0.0
	while fino < passo and not Solids.hits(_snap, Rect2(x - 1.0, topo + fino, 2.0, 1.0), exclude):
		fino += 1.0
	return floorf(topo + fino)


func _draw() -> void:
	_snap = Solids.snapshot(get_tree())
	var cam := Rect2(Game.sala.cam_pos - Vector2(48, 48), Game.sala.view_size + Vector2(96, 96))
	for node: Decoracao in get_tree().get_nodes_in_group("sombra_cenario"):
		var faixa: Rect2 = node.sombra_chao()
		if faixa.size.x > 0.0 and cam.intersects(Rect2(faixa.position.x, faixa.position.y - 4.0, faixa.size.x, 8.0)):
			_draw_strip(faixa)
	for node in get_tree().get_nodes_in_group("sombra"):
		var n2 := node as Node2D
		if n2 == null or n2.is_queued_for_deletion() or not n2.is_visible_in_tree():
			continue
		var w := 12.0
		var p := n2.global_position
		if n2.has_method("get_mask"):  # embaixo da mascara de colisao (os pes / a base)
			var m: Rect2 = n2.get_mask()
			p = Vector2(m.get_center().x, m.end.y)
			w = minf(m.size.x * 0.85, 14.0)
		if n2.has_method("sombra_largura"):
			w = n2.sombra_largura()
		if w <= 0.0 or not cam.has_point(p):
			continue
		var gy := chao_abaixo(p.x, p.y - 2.0, [n2])
		if gy < 0.0:
			continue
		var alt := maxf(0.0, gy - p.y)
		# a mascara e de pixel inteiro; o corpo e o chao que se move sao desenhados com a fracao
		var fracao := PassageirosPlataforma.desvio_do_apoio(get_tree(), Rect2(p.x - 1.0, gy - 1.0, 2.0, 1.0))
		fracao.x += n2.global_position.x - roundf(n2.global_position.x)
		w = floorf(w * (1.0 - 0.5 * alt / ALCANCE))
		_draw_blob(Vector2(floorf(p.x + alt * DESVIO), gy) + fracao, w)


## Sombra de quem esta em cima (ou acima) do chao: uma elipse achatada em degraus de 1 px na
## superficie (as pontas da linha de cima recuam 1 px nas sombras largas).
func _draw_blob(meio: Vector2, w: float) -> void:
	if w < 3.0:
		return
	var x := meio.x - floorf(w * 0.5)
	var ponta := 1.0 if w >= 8.0 else 0.0
	draw_rect(Rect2(x + ponta, meio.y + 1.0, w - 2.0 * ponta, 1.0), COR)
	draw_rect(Rect2(x + 1.0 + ponta, meio.y + 2.0, w - 2.0 - 2.0 * ponta, 1.0), COR)


## Faixa de sombra do cenario deitada no chao (so onde ha chao embaixo), afinando na ponta.
func _draw_strip(faixa: Rect2) -> void:
	var x := faixa.position.x
	var fim := faixa.end.x
	var y := faixa.position.y
	while x < fim:
		var w := minf(4.0, fim - x)
		if Solids.hits(_snap, Rect2(x, y + 1.0, w, 2.0)) and not Solids.hits(_snap, Rect2(x, y - 3.0, w, 2.0)):
			var ponta := fim - x <= 8.0
			draw_rect(Rect2(x, y + 1.0, w, 1.0 if ponta else 2.0), COR)
		x += 4.0
