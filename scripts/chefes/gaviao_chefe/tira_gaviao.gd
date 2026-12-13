class_name TiraGaviao
extends RefCounted
## chefe_gaviao.png (tools/arte/revisao_05_chefes.py): quadros de 48x48, 16 por bloco, 5 linhas
## de dano. Contorno externo 3e2731 (o das aves menores). Tambem e a tira do Rei de passagem
## (rei_passagem.gd) e da cutscene inicial. As medidas que dependem da arte (fundo de cada
## quadro, ponta do bico) sao lidas uma vez do proprio PNG: valem mesmo se ele for refeito.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const ARTE := "chefe_gaviao"
## Blocos (primeiro quadro):
const B_VOO := 0
const B_GRITO := 16
const B_MERGULHO := 32  # 32..39 entrada (tocada 1 vez) e 40..47 laco
const B_INVESTIDA := 48
const B_ATORDOADO := 64
const B_RASPAR := 80  # raspar garras (carga_aviso)
const B_FURIA := 96  # transicao para a etapa 2: penas erissadas, paleta vermelha pulsando
const B_FUGA := 112  # fuga do duelo segurando a chave dourada
const B_FALA := 128  # falas: bico mexendo
const B_DERROTA := 144  # rodopio com penas (rodopio_derrota_gaviao.gd, depois que o chefe some)
const B_GRITO_CLARAO := 160  # o grito com a paleta trocada (ffffff/fee761): pisca do aviso
const B_VOO_FURIA := 176  # o voo com a paleta vermelha: pulsos da etapa 2
## Quadros da arte nova; a contagem real sai da largura da tira (n_quadros): com uma tira mais
## curta (arte antiga de 80 quadros) os blocos que faltam caem no bloco antigo equivalente.
const QUADROS := 192
const QUADRO := 48  # lado do quadro em px do jogo (G_LADO em chefes.py)
const LINHAS_DANO := 5  # linhas da tira: 0 = inteiro ... 4 = muito machucado (G_NIVEIS)
const PIVO := Vector2(24, 29)  # centro do corpo no quadro de 48 (G_PIVO em chefes.py)
const PIVO_32 := Vector2(16, 15)  # reserva: arte antiga de 32x32 (1 linha), se for a gravada

## Linha opaca mais baixa de cada quadro da 1a linha (-1 = quadro vazio).
static var _fundos := PackedInt32Array()
## Ponta do bico abaixo da caixa do mergulho, por quadro (ponta_quadro).
static var _pontas: Dictionary[int, Rect2] = {}
## Deslocamento do desenho atordoado (ajuste_atordoado); INF = ainda nao lido.
static var _ajuste_chao := INF


## Tamanho do quadro (quadrado) e numero de linhas da tira gravada: 5 linhas de 48 na arte
## nova; a reserva de 32x32 tinha 1 linha so.
static func quadro_arte() -> Vector3:
	var t := Sprites.art(ARTE)
	if t == null:
		return Vector3(QUADRO, QUADRO, 1)
	var h := t.get_height()
	var linhas := LINHAS_DANO if h % LINHAS_DANO == 0 and h / LINHAS_DANO >= QUADRO else 1
	var lado := h / float(linhas)
	return Vector3(lado, lado, linhas)


## Quadros por linha da tira gravada.
static func n_quadros() -> int:
	return TiraChefe.quadros_na_tira(Sprites.art(ARTE), quadro_arte().x, QUADROS)


## O bloco de 16 quadros que comeca em 'b' existe na tira gravada.
static func tem_bloco(b: int) -> bool:
	return b + 16 <= n_quadros()


static func pivo() -> Vector2:
	return PIVO if quadro_arte().x >= QUADRO else PIVO_32


static func fundo_quadro(q: int) -> int:
	if _fundos.is_empty():
		_fundos = _ler_fundos()
	return _fundos[posmod(q, _fundos.size())]


## O maior fundo (linha opaca mais baixa) dos 16 quadros do bloco 'b'; -1 = bloco vazio.
static func fundo_do_bloco(b: int) -> int:
	var fundo := -1
	for q in range(b, b + 16):
		fundo = maxi(fundo, fundo_quadro(q))
	return fundo


## Retangulo (relativo ao centro, sem espelhar) da parte opaca de cada quadro da 1a linha que
## fica abaixo da caixa de colisao do mergulho (centro + 8): o bico da pose em diagonal.
## Rect2() = nada passa da caixa.
static func ponta_quadro(q: int) -> Rect2:
	q = posmod(q, n_quadros())
	if _pontas.has(q):
		return _pontas[q]
	var img := _imagem_da_arte()
	var r := Rect2() if img == null else _ponta_na_imagem(img, q)
	_pontas[q] = r
	return r


## Atordoado o corpo fica em chao - 8 (a colisao nao muda). Desloca so o desenho para que a
## linha opaca mais baixa dos quadros de atordoado (64..79) termine exatamente no chao, em vez
## de entrar no piso.
static func ajuste_atordoado() -> float:
	if _ajuste_chao != INF:
		return _ajuste_chao
	_ajuste_chao = 0.0
	var fundo := fundo_do_bloco(B_ATORDOADO)
	if fundo >= 0:
		# linha y do quadro ocupa [chao - 8 - pivo.y + y, +1): termina no chao com y = pivo.y + 7
		_ajuste_chao = pivo().y + 7.0 - fundo
	return _ajuste_chao


static func _imagem_da_arte() -> Image:
	var t := Sprites.art(ARTE)
	if t == null:
		return null
	var img := t.get_image()
	if img != null and img.is_compressed():
		img.decompress()
	return img


static func _ler_fundos() -> PackedInt32Array:
	var fundos := PackedInt32Array()
	fundos.resize(n_quadros())
	fundos.fill(-1)
	var img := _imagem_da_arte()
	if img == null:
		return fundos
	var qa := quadro_arte()
	var fw := int(qa.x)
	for k in n_quadros():
		fundos[k] = _linha_opaca_mais_baixa(img, k * fw, fw, int(qa.y))
	return fundos


static func _linha_opaca_mais_baixa(img: Image, x0: int, largura: int, altura: int) -> int:
	for y in range(altura - 1, -1, -1):
		if _faixa_opaca(img, x0, y, largura).y >= 0:
			return y
	return -1


## Primeira e ultima coluna opaca da linha y (relativas a x0); Vector2i(-1, -1) = linha vazia.
static func _faixa_opaca(img: Image, x0: int, y: int, largura: int) -> Vector2i:
	var faixa := Vector2i(-1, -1)
	for x in largura:
		if img.get_pixel(x0 + x, y).a <= 0.5:
			continue
		if faixa.x < 0:
			faixa.x = x
		faixa.y = x
	return faixa


static func _ponta_na_imagem(img: Image, q: int) -> Rect2:
	var qa := quadro_arte()
	var pv := pivo()
	var fw := int(qa.x)
	var y0 := int(pv.y) + 8
	var x_min := fw
	var x_max := -1
	var y_max := -1
	for y in range(maxi(y0, 0), int(qa.y)):
		var faixa := _faixa_opaca(img, q * fw, y, fw)
		if faixa.y < 0:
			continue
		x_min = mini(x_min, faixa.x)
		x_max = maxi(x_max, faixa.y)
		y_max = y
	if y_max < 0:
		return Rect2()
	return Rect2(x_min - pv.x, y0 - pv.y, x_max + 1 - x_min, y_max + 1 - y0)
