extends RefCounted
## Pecas extras dos temas de ceu aberto (TEMAS em temas_parallax.gd): a estrada de terra pela
## crista das colinas de perto, o lago ao longe e as arvores secas do pantano.

const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")
const Sprites := preload("res://scripts/nucleo/sprites.gd")
const ArteFundo := preload("res://scripts/cenario/parallax/arte_fundo.gd")
const CamadasMorro := preload("res://scripts/cenario/parallax/camadas_morro.gd")

## Estrada: 3 linhas de terra batida a ESTRADA_FUNDO px abaixo da crista das colinas de perto.
const ESTRADA_FUNDO := 7.0
const COR_TERRA_LUZ := 0xe4a672
const COR_TERRA := 0xb86f50
const COR_TERRA_SOMBRA := 0x733e39
## Linha da estrada sobre as colinas de perto: a crista sem as moitas (o ponto mais baixo numa
## janela de +-ESTRADA_JANELA colunas) e depois suavizada (media de +-ESTRADA_SUAVE), para a
## estrada nao subir nos arbustos nem virar degraus soltos nas encostas.
const ESTRADA_JANELA := 16
const ESTRADA_SUAVE := 10
## Lago ao longe: a margem de cima fica AGUA_ACIMA px acima da base do cenario,
## cobrindo o pe das montanhas e o da torre media/perto.
const AGUA_ACIMA := 86.0
## Linhas (px abaixo da margem) dos reflexos que piscam no lago.
const AGUA_REFLEXOS: Array[float] = [5.0, 11.0, 18.0, 26.0, 35.0]
## Arvores secas: camada entre as colinas de longe e as de perto.
const ARVORE_PERIODO := 172.0
const ARVORE_ACIMA := 40.0
const ARVORE_DESLOCAMENTO: Array[float] = [12.0, 70.0, 131.0]
const ARVORE_AFUNDA: Array[float] = [0.0, 6.0, 2.0]
## Silhueta de arvore seca: retangulos [x, y, largura, altura] a partir do pe.
const ARVORES_SECAS := [
	[[-1, -34, 3, 34], [-6, -26, 5, 1], [-7, -30, 1, 4], [2, -20, 6, 1], [7, -25, 1, 5],
		[-3, -38, 1, 4], [1, -40, 1, 6]],
	[[-1, -26, 2, 26], [1, -18, 5, 1], [5, -23, 1, 5], [-5, -14, 4, 1], [-5, -19, 1, 5],
		[0, -30, 1, 4]],
]

## Trilho da estrada por arte (lido uma vez: a arte nao muda durante o jogo).
static var _trilhos: Dictionary = {}
static var _colinas_com_estrada: Texture2D = null


## A tira das colinas de perto com a estrada pintada (a arte nao muda: feita uma vez).
static func colinas_com_estrada() -> Texture2D:
	if _colinas_com_estrada == null:
		_colinas_com_estrada = _pintar_estrada(CamadasMorro.COLINAS_PERTO[0])
	return _colinas_com_estrada


static func _pintar_estrada(arte: String) -> Texture2D:
	var imagem := Sprites.art(arte).get_image()
	var trilho := _trilho_estrada(arte)
	var largura := imagem.get_width()
	for x in largura:
		if trilho[x] >= imagem.get_height() - 4:
			continue
		var y := trilho[x] + int(ESTRADA_FUNDO)
		# degrau de mais de 1 px para a coluna anterior: emenda com terra para nao abrir buraco
		var antes := trilho[posmod(x - 1, largura)] + int(ESTRADA_FUNDO)
		if absi(antes - y) > 1:
			_coluna_de_terra(imagem, x, mini(antes, y), maxi(antes, y))
		imagem.set_pixel(x, y, Vista.cor_hex(COR_TERRA_LUZ))
		imagem.set_pixel(x, y + 1, Vista.cor_hex(COR_TERRA))
		imagem.set_pixel(x, y + 2, Vista.cor_hex(COR_TERRA_SOMBRA))
	return ImageTexture.create_from_image(imagem)


static func _coluna_de_terra(imagem: Image, x: int, de: int, ate: int) -> void:
	for y in range(de, ate + 1):
		imagem.set_pixel(x, y, Vista.cor_hex(COR_TERRA))


static func _trilho_estrada(arte: String) -> PackedInt32Array:
	if _trilhos.has(arte):
		return _trilhos[arte]
	var sem_moitas := _maximo_em_janela(ArteFundo.cristas(arte), ESTRADA_JANELA)
	var trilho := _media_em_janela(sem_moitas, ESTRADA_SUAVE)
	_trilhos[arte] = trilho
	return trilho


## Maior valor em +-raio colunas (a tira emenda dos lados, entao a janela da a volta).
static func _maximo_em_janela(valores: PackedInt32Array, raio: int) -> PackedInt32Array:
	var n := valores.size()
	var saida := PackedInt32Array()
	saida.resize(n)
	for x in n:
		var maior := 0
		for d in range(-raio, raio + 1):
			maior = maxi(maior, valores[posmod(x + d, n)])
		saida[x] = maior
	return saida


## Media arredondada em +-raio colunas (dando a volta, como acima).
static func _media_em_janela(valores: PackedInt32Array, raio: int) -> PackedInt32Array:
	var n := valores.size()
	var saida := PackedInt32Array()
	saida.resize(n)
	for x in n:
		var soma := 0
		for d in range(-raio, raio + 1):
			soma += valores[posmod(x + d, n)]
		saida[x] = roundi(float(soma) / float(raio * 2 + 1))
	return saida


static func desenhar_agua_longe(v: Vista, cor: Color) -> void:
	var topo := Vista.grade(v.base_da_camada(AGUA_ACIMA))
	var fundo := v.y + v.altura - topo
	if fundo <= 0.0:
		return
	v.canvas.draw_rect(Rect2(v.x, topo, v.largura, fundo + 1.0), Vista.cor_hex(0x0099db) * cor)
	v.canvas.draw_rect(Rect2(v.x, topo, v.largura, 1.0), Vista.cor_hex(0xc0cbdc) * cor)  # brilho da margem de la
	v.canvas.draw_rect(Rect2(v.x, topo + 1.0, v.largura, 1.0), Vista.cor_hex(0x2ce8f5) * cor)
	var passo := 0
	for linha: float in AGUA_REFLEXOS:
		passo += 1
		_desenhar_reflexos(v, topo + linha, passo, cor)


## Reflexos: tracinhos que piscam trocando de cor (sem alfa), andando devagar.
static func _desenhar_reflexos(v: Vista, y: float, passo: int, cor: Color) -> void:
	var x := v.inicio_da_tira(48.0, v.tempo_ms * 0.004 * passo)
	var n := 0
	while x < v.x + v.largura:
		var aceso := posmod(int(v.tempo_ms / 500.0) + n + passo, 3) != 0
		var c := Vista.cor_hex(0xffffff) if aceso else Vista.cor_hex(0x2ce8f5)
		v.canvas.draw_rect(Rect2(Vista.grade(x + (n * 17) % 23), y, 4.0 + float(n % 3), 1.0), c * cor)
		x += 48.0
		n += 1


static func desenhar_arvores_mortas(v: Vista, cor: Color) -> void:
	var pe := Vista.grade(v.base_da_camada(ARVORE_ACIMA))
	var c := Vista.cor_hex(0x3e2731) * cor
	var x := v.inicio_da_tira(ARVORE_PERIODO) - ARVORE_PERIODO
	while x < v.x + v.largura + ARVORE_PERIODO:
		for k in 3:
			var forma: Array = ARVORES_SECAS[k % 2]
			_desenhar_arvore(v, forma, Vista.grade(x + ARVORE_DESLOCAMENTO[k]), pe + ARVORE_AFUNDA[k], c)
		x += ARVORE_PERIODO


static func _desenhar_arvore(v: Vista, forma: Array, bx: float, by: float, cor: Color) -> void:
	for r: Array in forma:
		v.canvas.draw_rect(Rect2(bx + r[0], by + r[1], r[2], r[3]), cor)
