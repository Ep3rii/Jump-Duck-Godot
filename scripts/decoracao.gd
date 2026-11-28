@tool
extends Node2D
## Decoracao de cenario. Moinho, celeiro, cerca, arvores e arbusto usam a arte de
## assets/sprites/arte/cenario/ (tools/arte/cenario.py; copa, arbusto, pas, moinho, celeiro,
## plantacoes, espantalho e trono revistos em tools/arte/revisao_04_decoracao.py), na ESCALA DO
## PATO: o pato e pequeno e o cenario e grande. Placa de saida, junco e pilar usam objetos.py e
## o tileset de pedra. Tudo que mexe troca de QUADRO PINTADO (16 desenhos), nunca desloca nem
## escala por codigo: a copa da arvore grande e o arbusto tem 16 quadros de vento (se o PNG for
## o antigo, de 1 quadro, ele aparece parado).
## Nao colide com nada. Origem = base, no chao (centro para moinho/celeiro/arvore/arbusto,
## canto esquerdo para a cerca). Nao use 'scale': a arte so fica nitida no tamanho dela.
## Tocha (tools/arte/revisao_15_tochas.py): presa na parede da torre; a origem e o ponto de
## fixacao (o meio da placa de ferro), a chama fica 9 px acima. Acende o escuro da torre (grupo
## "luz", luzes() lida por luz.gd), como as tochas antigas do parallax.

@export_enum("Moinho", "Celeiro", "Cerca", "Árvore", "Arbusto", "Placa de saída", "Junco", "Pilar de pedra", "Árvore jovem", "Milho", "Repolho", "Cenoura", "Espantalho", "Trono", "Estandarte", "Tapete", "Tocha") var tipo := 0:
	set(v):
		tipo = v
		queue_redraw()
## Largura da cerca / do pilar / do tapete em tiles de 16 px.
@export var tiles_w := 3:
	set(v):
		tiles_w = v
		queue_redraw()
## Altura do pilar de pedra em tiles (o pilar cobre por cima um paredao de terra do mapa).
@export var tiles_h := 4:
	set(v):
		tiles_h = v
		queue_redraw()

const Sprites := preload("res://scripts/sprites.gd")

## A ultima linha da arte (contorno de baixo) fica inteira em cima da borda do chao, como o pe
## do pato (arte 1:1: 1 pixel do arquivo = 1 pixel do jogo, sem meio pixel).
const BASE := 0.0
const MOINHO_CUBO_Y := 26.0  # centro das pas, a partir do topo do corpo (px do jogo)
## Comprimento da sombra deitada no chao de cada tipo (0 = sem sombra), em px.
const SOMBRA := {0: 70.0, 1: 120.0, 3: 64.0, 4: 34.0, 8: 40.0}

## Ritmo (quadros por segundo) dos loops de cenario: ambientes entre 8 e 16 fps.
const FPS_VENTO := 8.0     # plantacoes, espantalho, copa, arbusto, estandarte, trono, tapete
const FPS_JUNCO := 8.0
const FPS_PAS := 12.0      # pas do moinho (16 quadros = um quarto de volta)
const FPS_TOCHA := 12.0    # chama da tocha (o mesmo ritmo da tocha antiga do parallax)
## Quadros das tiras animadas de cenario.
const QUADROS := 16
## Defasagem do vento por x (cada peca balanca num tempo proprio).
const FASE_X := 0.13
## Largura de 1 quadro do arbusto (a tira nova tem 16 quadros lado a lado).
const ARBUSTO_W := 48.0

var _time := 0.0


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	if tipo in [3, 8]:
		add_to_group("decoracao_arvore")  # ambiente.gd solta folhas delas
	if SOMBRA.has(tipo):
		add_to_group("sombra_cenario")
	if tipo == TOCHA:
		add_to_group("luz")  # luz.gd abre uma clareira em volta da chama


func _process(delta: float) -> void:
	if tipo in [0, 3, 4, 6, 9, 10, 11, 12, 13, 14, 15, TOCHA]:  # moinho gira; copa, arbusto, junco, plantacoes, enfeites do rei e chama mexem
		_time += delta
		queue_redraw()


## Quadro (0..15) de um loop de vento a 'fps', com fase diferente para cada objeto.
func _quadro(fps: float) -> int:
	return int(fposmod(_time * fps + position.x * FASE_X, float(QUADROS)))


func _draw() -> void:
	match tipo:
		0:
			_draw_moinho()
		1:
			_draw_celeiro()
		2:
			_draw_cerca()
		3:
			_draw_arvore("cenario/arvore")
		8:
			_draw_arvore("cenario/arvore_jovem")
		4:
			_draw_arbusto()
		5:
			_draw_placa_saida()
		6:
			_draw_junco()
		7:
			_draw_pilar()
		9, 10, 11, 12, 13, 15:
			_draw_plantacao()
		14:
			_draw_estandarte()
		TOCHA:
			_draw_tocha()


## Plantacoes e espantalho da fazenda (tools/arte/fazenda.py): 16 quadros de vento, centradas
## na origem, com o pe na borda do chao. Cada peca balanca num tempo proprio.
const PLANTACOES := {9: "cenario/plantacao_milho", 10: "cenario/plantacao_repolho",
	11: "cenario/plantacao_cenoura", 12: "cenario/espantalho",
	13: "cenario/trono", 15: "cenario/tapete"}  # torre do rei (tools/arte/torre_rei.py)


func _draw_plantacao() -> void:
	var arte: String = PLANTACOES[tipo]
	if not Sprites.has_art(arte):
		return
	var tam := Sprites.art_size(arte, QUADROS)
	var q := _quadro(FPS_VENTO)
	for i in maxi(1, tiles_w if tipo in [9, 10, 11, 15] else 1):
		var x := -floorf(tam.x * 0.5) + i * tam.x
		Sprites.draw_art(self, arte, x, -tam.y + BASE, (q + (0 if tipo == 15 else i * 5)) % QUADROS, QUADROS)


## Estandarte do rei: pende da parede; a origem e o ponto de cima (onde ele fica preso).
func _draw_estandarte() -> void:
	if not Sprites.has_art("cenario/estandarte"):
		return
	Sprites.draw_art(self, "cenario/estandarte", -8.0, 0.0, _quadro(FPS_VENTO), QUADROS)


## Tocha de parede (cenario/tocha_parede.png: 16 quadros de 8x16). A origem e o ponto de
## fixacao na parede, o pixel (4, 13) do quadro; ferro e cabo ficam parados, so a chama muda.
const TOCHA := 16
const TOCHA_ARTE := "cenario/tocha_parede"
const TOCHA_FIXACAO := Vector2(4.0, 13.0)
## Chama em relacao a origem (onde a luz nasce) e a luz dela, iguais as da tocha antiga.
const TOCHA_CHAMA := Vector2(0.0, -9.0)
const TOCHA_RAIO := 60.0
const TOCHA_PISCA := 3.0      # px a mais no raio quando a chama sobe
const TOCHA_PISCA_S := 0.17   # cada passo do piscar (s)
const LUZ_TOCHA := Color(1.0, 0.86, 0.6)


func _draw_tocha() -> void:
	if not Sprites.has_art(TOCHA_ARTE):
		return
	var q := int(fposmod(_time * FPS_TOCHA + position.x * 0.37, float(QUADROS)))
	Sprites.draw_art(self, TOCHA_ARTE, -TOCHA_FIXACAO.x, -TOCHA_FIXACAO.y, q, QUADROS)


## Luz da tocha para luz.gd: [posicao (mundo), raio, cor, forca, true]. O ultimo campo marca
## luz da parede (como as tochas e janelas do parallax): as pedras que caem nao se deixam
## clarear por ela (plataforma_cai.gd). Outros tipos nao entram no grupo "luz".
func luzes() -> Array:
	if tipo != TOCHA or not is_visible_in_tree():
		return []
	var p := global_position + TOCHA_CHAMA
	var pisca := TOCHA_PISCA if int(_time / TOCHA_PISCA_S + p.x) % 3 == 0 else 0.0
	return [[p, TOCHA_RAIO + pisca, LUZ_TOCHA, 1.0, true]]


## Faixa de sombra no chao (sombras.gd): comeca embaixo da peca e se estende para a direita,
## porque a luz vem de cima e da esquerda. Rect2(x inicial, y do chao, comprimento, 0).
func sombra_chao() -> Rect2:
	var comp: float = SOMBRA.get(tipo, 0.0)
	return Rect2(global_position.x - comp * 0.3, global_position.y, comp, 0.0)


## Altura da copa (px acima da base): ambiente.gd solta as folhas dali.
func altura_copa() -> float:
	return 78.0 if tipo == 3 else 46.0


func _draw_moinho() -> void:
	var tam := Sprites.art_size("cenario/moinho_corpo")
	var topo := -tam.y + BASE
	Sprites.draw_art(self, "cenario/moinho_corpo", -floorf(tam.x * 0.5), topo)
	# pas: 16 quadros desenhados para um quarto de volta (as 4 pas sao iguais), sem girar pixel
	var quadro := int(fposmod(_time * FPS_PAS, float(QUADROS)))
	var pas := Sprites.art_size("cenario/moinho_pas", QUADROS)
	Sprites.draw_art(self, "cenario/moinho_pas", -floorf(pas.x * 0.5), topo + MOINHO_CUBO_Y - floorf(pas.y * 0.5), quadro, QUADROS)


func _draw_celeiro() -> void:
	var tam := Sprites.art_size("cenario/celeiro")
	Sprites.draw_art(self, "cenario/celeiro", -floorf(tam.x * 0.5), -tam.y + BASE)


## Um mourao por bloco; as pontas fecham as tabuas.
func _draw_cerca() -> void:
	for i in tiles_w:
		var quadro := 1
		if tiles_w > 1 and i == 0:
			quadro = 0
		elif tiles_w > 1 and i == tiles_w - 1:
			quadro = 2
		Sprites.draw_art(self, "cenario/cerca", i * 16.0, -24.0 + BASE, quadro, 3)


## Tronco parado e copa com 16 quadros de vento pintados (tronco e quadro da copa tem o mesmo
## tamanho e o mesmo canto). A copa antiga, de 1 quadro (a arvore jovem), fica parada.
func _draw_arvore(nome: String) -> void:
	var tronco := Sprites.art_size(nome + "_tronco")
	var n := QUADROS if Sprites.art_size(nome + "_copa").x >= tronco.x * QUADROS else 1
	var x := -floorf(tronco.x * 0.5)
	var y := -tronco.y + BASE
	Sprites.draw_art(self, nome + "_tronco", x, y)
	Sprites.draw_art(self, nome + "_copa", x, y, _quadro(FPS_VENTO) if n > 1 else 0, n)


## Arbusto: 16 quadros de vento com a base presa (o PNG antigo, de 1 quadro, fica parado).
func _draw_arbusto() -> void:
	var n := QUADROS if Sprites.art_size("cenario/arbusto").x >= ARBUSTO_W * QUADROS else 1
	var tam := Sprites.art_size("cenario/arbusto", n)
	Sprites.draw_art(self, "cenario/arbusto", -floorf(tam.x * 0.5), -tam.y + BASE,
		_quadro(FPS_VENTO) if n > 1 else 0, n)


func _draw_placa_saida() -> void:
	# seta.png e a tira de 16 quadros de 20x24 da placa de saida (saida.gd), balancando a 8 fps
	Sprites.draw_art(self, "seta", -10.0, -24.0 + BASE, _quadro(8.0), QUADROS)


func _draw_junco() -> void:
	# moita de juncos com taboas, balancando com o vento (junco.png, 16 quadros)
	Sprites.draw_art(self, "junco", -8.0, -28.0 + BASE, _quadro(FPS_JUNCO), QUADROS)


## Pilar de pedra com musgo (cobre os paredoes no meio dos lagos, que no tileset de grama
## pareciam uma coluna de terra). Origem no canto inferior esquerdo.
func _draw_pilar() -> void:
	# pilar de pedra com os blocos do tileset de pedra (topo com laje, miolo em alvenaria)
	var tiles := Sprites.art("tileset_pedra")
	var h := 16.0 * tiles_h
	for j in tiles_h:
		for i in tiles_w:
			var idx := 13
			if tiles_w == 1:
				idx = 25 if j == 0 else 26
			else:
				var lado := 0 if i == 0 else (2 if i == tiles_w - 1 else 1)
				idx = (4 if j == 0 else 12) + lado
			draw_texture_rect_region(tiles, Rect2(i * 16.0, -h + j * 16.0, 16, 16),
				Rect2((idx % 4) * 16.0, (idx / 4) * 16.0, 16, 16))
