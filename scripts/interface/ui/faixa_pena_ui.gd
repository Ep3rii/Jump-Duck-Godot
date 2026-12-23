class_name FaixaPenaUi
extends RefCounted
## Faixa da pena dourada (pedidos 2026-12-21): desce do alto por alguns segundos, sem parar o jogo,
## com as penas DESTA fase: as pegas em dourado e as que faltam apagadas. A que acabou de ser pega
## acende com um pulinho quando a faixa chega. A conta da aventura inteira fica no mapa e no album.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const TITULO := "PENAS DA FASE: %d DE %d"
const DURACAO_MS := 2500
const DESLIZA_MS := 250
const ACENDE_MS := 400  # a pena nova espera a faixa assentar
const MARGEM := 10.0
const ALTURA := 38.0
const TOPO_Y := 4.0
const TOPO_Y_COM_TOQUE := 20.0  # embaixo do botao de pausa dos controles de toque
const PASSO_DAS_PENAS := 12.0
const PENA_GRANDE := "pena_dourada"  # 16 quadros girando
const PENA_GRANDE_FPS := 12.0
## Quadro mais longo que isto (janela arrastada, carregamento) nao faz a faixa pular.
const QUADRO_MAXIMO_MS := 50

var _ci: CanvasItem
var _pincel: PincelUi
var _icones: IconesUi
var _pegas := 0  # a ultima delas e a que acende
var _total := 0
## Lugar final dela (px do alto da tela).
var topo := TOPO_Y
var _ms := DURACAO_MS  # tempo da faixa: so anda jogando (a pausa segura)
var _agora := 0


func _init(ci: CanvasItem, pincel: PincelUi) -> void:
	_ci = ci
	_pincel = pincel
	_icones = IconesUi.new(ci)


## Ouve Partida.pena_encontrada: quantas penas desta fase ja foram pegas (com a de agora) e quantas ha.
func mostrar(pegas: int, total: int) -> void:
	_pegas = pegas
	_total = total
	_ms = 0


## Fase nova ou recomecada: a faixa da anterior nao continua nela.
func cancelar() -> void:
	_ms = DURACAO_MS


func na_tela() -> bool:
	return _ms < DURACAO_MS


func titulo() -> String:
	return TITULO % [penas_acesas().count(true), _total]


## As penas da fase, na ordem em que foram pegas: acesa ou ainda apagada.
func penas_acesas() -> Array[bool]:
	var acesas: Array[bool] = []
	for i in _total:
		acesas.append(i < _pegas - 1 or (i == _pegas - 1 and _ms >= ACENDE_MS))
	return acesas


func atualiza(now: int, jogando: bool) -> void:
	var passou := clampi(now - _agora, 0, QUADRO_MAXIMO_MS)
	_agora = now
	if jogando and na_tela():
		_ms = mini(_ms + passou, DURACAO_MS)


## Distancia (px) do lugar final: negativa enquanto entra ou sai por cima.
func deslocamento() -> float:
	var falta := maxi(DESLIZA_MS - _ms, _ms - (DURACAO_MS - DESLIZA_MS))
	return -roundf(maxi(0, falta) / float(DESLIZA_MS) * (ALTURA + topo))


## Ate onde (y) ela ocupa a tela agora; 0 = fora dela. A legenda se desenha abaixo disto.
func base() -> float:
	return maxf(0.0, topo + deslocamento() + ALTURA) if na_tela() else 0.0


func desenha(w: int) -> void:
	if not na_tela():
		return
	var acesas := penas_acesas()
	var largura_das_penas := acesas.size() * PASSO_DAS_PENAS - (PASSO_DAS_PENAS - IconesUi.LADO)
	var largura := maxf(largura_das_penas, PixelFont.width(titulo()) + 20.0) + MARGEM * 2.0
	var x := floorf((w - largura) * 0.5)
	var y := topo + deslocamento()
	_desenha_fundo(x, y, largura)
	_desenha_titulo(floorf(w * 0.5), y)
	var x_da_pena := floorf((w - largura_das_penas) * 0.5)
	for i in acesas.size():
		_desenha_pena(i, acesas[i], x_da_pena + i * PASSO_DAS_PENAS, y + 27.0)


func _desenha_fundo(x: float, y: float, largura: float) -> void:
	if _pincel.tem_kit():
		_pincel.nove_fatias("painel", x, y, largura, ALTURA)
		return
	_pincel.arredondado(x, y, x + largura - 1.0, y + ALTURA - 1.0, CoresUi.COL_DARK, 3)


func _desenha_titulo(centro_x: float, y: float) -> void:
	var texto := titulo()
	var largura := PixelFont.width(texto)
	var x := floorf(centro_x - (largura + 20.0) * 0.5)
	if Sprites.has_art(PENA_GRANDE):
		Sprites.draw_frame(_ci, PENA_GRANDE, Rect2(x, y + 5.0, 16, 16), int(_ms / 1000.0 * PENA_GRANDE_FPS) % 16)
	_pincel.texto_fonte_normal(x + 20.0, y + 13.0, texto, CoresUi.COL_YELLOW, PixelFont.LEFT)


func _desenha_pena(i: int, acesa: bool, x: float, y: float) -> void:
	var pulo := 0
	if i == _pegas - 1:
		pulo = PuloUi.altura(_ms - ACENDE_MS)
	_icones.desenha(IconesUi.PENA if acesa else IconesUi.PENA_FALTA, x, y + pulo)
