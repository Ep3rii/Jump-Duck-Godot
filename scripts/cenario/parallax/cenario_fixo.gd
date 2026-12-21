extends Node2D
## O cenario de uma fase ao ar livre PRESO AO NIVEL (pedido 2026-12-21): Sprite2D parados no mundo, que
## passam junto com o chao quando a camera anda. Antes o fundo era redesenhado na tela a cada quadro e
## parecia escorregar por tras das plataformas. O ceu fica fora daqui (ceu_da_fase.gd).
##
## Do fundo para a frente: horizonte da fase (tira continua) com o marco e a torre de vez em quando,
## ou as serras e colinas de sempre (menu e cutscenes); nevoa e vaga-lumes no brejo; a margem ou as
## colinas de perto (com a estrada). 'antes_da_margem' e 'por_ultimo' recebem as pecas que o dono
## desenha a cada quadro.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")
const ArteFundo := preload("res://scripts/cenario/parallax/arte_fundo.gd")
const CamadasMorro := preload("res://scripts/cenario/parallax/camadas_morro.gd")
const HorizonteFundo := preload("res://scripts/cenario/parallax/horizonte_fundo.gd")
const BrejoParallax := preload("res://scripts/cenario/parallax/brejo_parallax.gd")
const PecasCampo := preload("res://scripts/cenario/parallax/pecas_campo.gd")
const TorreAoLonge := preload("res://scripts/cenario/parallax/torre_ao_longe.gd")
const DesenhoContinuo := preload("res://scripts/cenario/parallax/desenho_continuo.gd")

## O marco e a torre voltam a cada tantos px (5 telas): o moinho nao aparece em toda tela.
const MARCO_A_CADA := 1920.0
## Sobra (px) para cada lado da sala: menu e cutscenes mostram um pouco alem dela.
const SOBRA := 1024.0
const EMBAIXO := 1200.0  # px pintados abaixo da base (salas altas)

var _tinta: Color
var _base: float
var _origem: float
var _largura: float


## base = y do mundo da base do cenario; origem = x do mundo do comeco da primeira tela dele.
func _init(tinta: Color, base: float, origem: float, largura_da_sala: float) -> void:
	name = "CenarioFixo"
	use_parent_material = true
	_tinta = tinta
	_base = base
	_origem = origem
	_largura = largura_da_sala


## vista: (canvas: CanvasItem) -> Vista ja presa ao nivel. torre_distancia < 0 = sem torre.
func montar(pecas: Array, torre_distancia: int, vista: Callable) -> void:
	var brejo := "brejo" in pecas and Sprites.has_art(CamadasMorro.BREJO_LONGE[0])
	var horizonte := HorizonteFundo.arte_das_pecas(pecas)
	if horizonte.is_empty():
		_tira(Sprites.art(CamadasMorro.MONTANHAS[0]), CamadasMorro.MONTANHAS[1], _origem)
	else:
		_horizonte_com_marcos(horizonte)
	if brejo:
		_continuo("NevoaLonge", vista, BrejoParallax.desenhar_nevoa, BrejoParallax.NEVOA_LONGE)
	if torre_distancia >= 0:
		_torres(torre_distancia)
	if horizonte.is_empty():
		_colinas_de_longe(pecas, brejo, vista)
	if brejo:
		_continuo("NevoaMeio", vista, BrejoParallax.desenhar_nevoa, BrejoParallax.NEVOA_MEIO)
		_vagalumes("VagalumesLonge", vista, BrejoParallax.VAGALUMES_LONGE)
	if "arvores_mortas" in pecas:
		_continuo("ArvoresMortas", vista, PecasCampo.desenhar_arvores_mortas)


## Margem do brejo ou colinas de perto, na frente do que o dono pos depois de montar().
func montar_perto(pecas: Array, vista: Callable) -> void:
	if "brejo" in pecas and Sprites.has_art(CamadasMorro.BREJO_LONGE[0]):
		_tira(Sprites.art(CamadasMorro.BREJO_PERTO[0]), CamadasMorro.BREJO_PERTO[1], _origem)
		_continuo("NevoaPerto", vista, BrejoParallax.desenhar_nevoa, BrejoParallax.NEVOA_PERTO)
		_vagalumes("VagalumesPerto", vista, BrejoParallax.VAGALUMES_PERTO)
	elif not "sem_colinas" in pecas:  # no alto da torre so ha nuvens embaixo
		var estrada := "estrada" in pecas
		var arte := PecasCampo.colinas_com_estrada() if estrada else Sprites.art(CamadasMorro.COLINAS_PERTO[0])
		_tira(arte, CamadasMorro.COLINAS_PERTO[1], _origem)


## Peca desenhada a cada quadro pelo dono, na ordem em que e posta. desenhar: (canvas) -> void.
func por_continuo(nome: String, desenhar: Callable) -> void:
	var no := DesenhoContinuo.new(desenhar)
	no.name = nome
	add_child(no)


func _horizonte_com_marcos(arte: String) -> void:
	var tamanho := Sprites.art_size(arte)
	# (o meio da pintura fica no meio da primeira tela)
	var x0 := _origem - floorf((tamanho.x - TelaJanela.TELA.x) * 0.5)
	_tira(Sprites.art(arte), 0.0, x0)
	var marco := HorizonteFundo.arte_do_marco(arte)
	if marco.is_empty():
		return
	for x in _lugares(x0):
		_peca(Sprites.art(marco), Vector2(x, _base - tamanho.y))


func _torres(distancia: int) -> void:
	var arte: String = TorreAoLonge.TORRES[distancia]
	if not Sprites.has_art(arte):
		return
	var tamanho := Sprites.art_size(arte)
	for x in _lugares(_origem + TelaJanela.TELA.x - TorreAoLonge.DA_BORDA - floorf(tamanho.x * 0.5)):
		_peca(Sprites.art(arte), Vector2(x, _base - TorreAoLonge.TORRE_BASE[distancia] - tamanho.y))


func _colinas_de_longe(pecas: Array, brejo: bool, vista: Callable) -> void:
	if "agua_longe" in pecas and not brejo:
		_continuo("AguaLonge", vista, PecasCampo.desenhar_agua_longe)
		return
	var camada: Array = CamadasMorro.BREJO_LONGE if brejo else CamadasMorro.COLINAS_LONGE
	_tira(Sprites.art(camada[0]), camada[1], _origem)


## X do mundo do primeiro lugar e de cada repeticao dentro da sala.
func _lugares(primeiro: float) -> Array[float]:
	var lugares: Array[float] = []
	var x := primeiro
	while x - MARCO_A_CADA > -SOBRA:
		x -= MARCO_A_CADA
	while x < _largura + SOBRA:
		lugares.append(x)
		x += MARCO_A_CADA
	return lugares


## Uma textura que emenda dos lados, repetida pela sala toda num Sprite2D so, com a cor da base dela
## pintada embaixo. x0 = x do mundo onde uma das repeticoes comeca.
func _tira(textura: Texture2D, acima: float, x0: float) -> void:
	var tamanho := textura.get_size()
	var inicio := x0 - ceilf((x0 + SOBRA) / tamanho.x) * tamanho.x
	var largura := _largura + SOBRA - inicio
	var sprite := _peca(textura, Vector2(inicio, _base - acima - tamanho.y))
	sprite.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	sprite.region_enabled = true
	sprite.region_rect = Rect2(0.0, 0.0, largura, tamanho.y)
	var embaixo := Polygon2D.new()
	embaixo.use_parent_material = true
	embaixo.color = ArteFundo.cor_da_base_da_textura(textura) * _tinta
	embaixo.polygon = PackedVector2Array([Vector2(inicio, _base - acima), Vector2(inicio + largura, _base - acima),
		Vector2(inicio + largura, _base + EMBAIXO), Vector2(inicio, _base + EMBAIXO)])
	add_child(embaixo)


func _peca(textura: Texture2D, canto: Vector2) -> Sprite2D:
	var sprite := Sprite2D.new()
	sprite.texture = textura
	sprite.texture_filter = Sprites.ART_FILTER
	sprite.centered = false
	sprite.position = canto.floor()
	sprite.modulate = _tinta
	sprite.use_parent_material = true
	add_child(sprite)
	return sprite


func _continuo(nome: String, vista: Callable, desenhar: Callable, camada: Array = []) -> void:
	por_continuo(nome, func(canvas: CanvasItem) -> void:
		var v: Vista = vista.call(canvas)
		if camada.is_empty():
			desenhar.call(v, _tinta)
		else:
			desenhar.call(v, camada, _tinta))


func _vagalumes(nome: String, vista: Callable, bando: Array) -> void:
	por_continuo(nome, func(canvas: CanvasItem) -> void:
		BrejoParallax.desenhar_vagalumes(vista.call(canvas) as Vista, bando))
