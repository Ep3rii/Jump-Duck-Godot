extends RefCounted
## O ceu aberto: faixas chapadas da hora, estrelas (a noite), sol ou lua, nuvens que andam com o
## vento e bandinhos de passaros ao longe.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")
const HorasCeu := preload("res://scripts/cenario/parallax/horas_ceu.gd")
const CamadasMorro := preload("res://scripts/cenario/parallax/camadas_morro.gd")

## Nuvens: [arte, deslocamento x dentro do periodo, y na tela].
const NUVENS_LONGE := [["fundo/nuvem_pequena", 0.0, 34.0], ["fundo/nuvem_media", 150.0, 20.0],
	["fundo/nuvem_pequena", 310.0, 50.0]]
const NUVENS_PERTO := [["fundo/nuvem_grande", 40.0, 58.0], ["fundo/nuvem_media", 300.0, 82.0]]
## Ritmo de cada fileira: [fator da camera, vento (px por ms), periodo (px)].
const NUVENS_LONGE_RITMO := [0.04, 0.003, 420.0]
const NUVENS_PERTO_RITMO := [0.08, 0.006, 520.0]
## Passarinho distante (fundo/passaro.png: 16 quadros de 8x8, origem no centro).
const PASSARO_ARTE := "fundo/passaro"
const PASSARO_FPS := 16.0
const PASSAROS_PERIODO_MS := 14000.0


static func desenhar_faixas(v: Vista, ceu: Array) -> void:
	var faixas := HorasCeu.FAIXAS
	for i in faixas.size():
		var y0 := floorf(v.altura * faixas[i])
		var y1 := v.altura if i == faixas.size() - 1 else floorf(v.altura * faixas[i + 1])
		v.canvas.draw_rect(Rect2(v.x, v.y + y0, v.largura, y1 - y0), Vista.cor_hex(ceu[i]))


static func desenhar_estrelas(v: Vista) -> void:
	for i in 46:
		var sx := float((i * 97 + 31) % int(v.largura))
		var sy := float((i * 53 + 17) % int(v.altura * 0.6))
		var acesa := int(v.tempo_ms / 600.0 + i * 3) % 5 != 0
		# pisca trocando de cor da paleta, sem alfa
		v.canvas.draw_rect(Rect2(v.x + sx, v.y + sy, 1.0, 1.0),
			Color.WHITE if acesa else Color("#8b9bb4"))


static func desenhar_astro(v: Vista, hora: Dictionary) -> void:
	var pos: Vector2 = hora["pos"]
	var lua: bool = hora["astro"] == "lua"
	var c := Vector2(v.x + floorf(v.largura * pos.x), v.y + floorf(v.altura * pos.y))
	# o disco fica sempre acima do pico mais alto das montanhas (elas sobem e descem com o
	# parallax vertical): sem sol "se pondo" atras de um pico ao meio-dia. So o sol do
	# entardecer fica baixo de proposito, atras dos morros.
	if hora.get("sobre_morros", true):
		var topo := CamadasMorro.topo_das_montanhas(v)
		# disco do sol: c.y - 11 a c.y + 10; da lua: c.y - 10 a c.y + 11
		c.y = minf(c.y, Vista.grade(topo) - (12.0 if lua else 11.0))
	if lua:
		Sprites.draw_art(v.canvas, "fundo/lua", c.x - 16.0, c.y - 16.0)
		return
	var quadro := int(v.tempo_ms / 220.0) % 16
	Sprites.draw_art(v.canvas, "fundo/sol", c.x - 24.0, c.y - 24.0, quadro, 16, hora["astro_tinta"])


static func desenhar_nuvens_longe(v: Vista, cor: Color) -> void:
	_desenhar_nuvens(v, NUVENS_LONGE, NUVENS_LONGE_RITMO, cor)


static func desenhar_nuvens_perto(v: Vista, cor: Color) -> void:
	_desenhar_nuvens(v, NUVENS_PERTO, NUVENS_PERTO_RITMO, cor)


## Fileira de nuvens que se repete a cada 'periodo' px e anda sozinha com o vento.
static func _desenhar_nuvens(v: Vista, lista: Array, ritmo: Array, cor: Color) -> void:
	var fator: float = ritmo[0]
	var vento: float = ritmo[1]
	var periodo: float = ritmo[2]
	var x0 := v.x - fposmod(v.rolagem_x(fator) + v.tempo_ms * vento, periodo) - periodo
	while x0 < v.x + v.largura:
		for nuvem: Array in lista:
			Sprites.draw_art(v.canvas, nuvem[0], Vista.grade(x0 + nuvem[1]), v.y + nuvem[2], 0, 1, cor)
		x0 += periodo


## Bandinhos de passaros ao longe cruzando o ceu (de tempos em tempos).
static func desenhar_passaros(v: Vista, hora: int) -> void:
	var agora := v.tempo_ms
	var cor := Vista.cor_hex(0x3a4466) if hora < HorasCeu.HORA_NOITE else Vista.cor_hex(0x181425)
	var com_arte := Sprites.has_art(PASSARO_ARTE)
	for bando in 2:
		var t := fposmod(agora + bando * 6100.0, PASSAROS_PERIODO_MS) / PASSAROS_PERIODO_MS
		var bx := v.x - 40.0 + t * (v.largura + 80.0)
		var by := v.y + 26.0 + bando * 18.0 + sin(agora * 0.001 + bando) * 4.0
		_desenhar_bando(v, bx, by, bando, com_arte, cor)


## Tres passaros em V a partir de (bx, by).
static func _desenhar_bando(v: Vista, bx: float, by: float, bando: int, com_arte: bool,
		cor: Color) -> void:
	for i in 3:
		var px := floorf(bx - i * 9.0)
		var py := floorf(by + absf(i - 1) * 4.0 + (i % 2) * 2.0)
		if com_arte:
			_desenhar_passaro_arte(v, px, py, i, bando)
		else:
			_desenhar_passaro_reserva(v, px, py, i, cor)


## Cada passaro com a batida de asas defasada (nada de bando batendo junto).
static func _desenhar_passaro_arte(v: Vista, px: float, py: float, i: int, bando: int) -> void:
	var quadro := posmod(int(v.tempo_ms * PASSARO_FPS / 1000.0) + i * 5 + bando * 7, 16)
	Sprites.draw_art(v.canvas, PASSARO_ARTE, px - 4.0, py - 4.0, quadro, 16)


## Passaro de 3 retangulos (enquanto a arte do passaro nao existe).
static func _desenhar_passaro_reserva(v: Vista, px: float, py: float, i: int, cor: Color) -> void:
	var asa_em_cima := int(v.tempo_ms / 180.0 + i) % 2 == 0
	var asa_y := py - 1.0 if asa_em_cima else py + 1.0
	v.canvas.draw_rect(Rect2(px - 2, asa_y, 2, 1), cor)
	v.canvas.draw_rect(Rect2(px + 1, asa_y, 2, 1), cor)
	v.canvas.draw_rect(Rect2(px, py, 1, 1), cor)
