class_name FaixaPenaUi
extends RefCounted
## Faixa da pena dourada (pedido 2026-12-21): desce do alto por alguns segundos, sem parar o
## jogo, com uma pena pequena por fase: as encontradas em dourado e as que faltam apagadas. A que
## acabou de ser pega acende com um pulinho quando a faixa chega.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")

## O numero e o total da aventura (uma pena por fase), nao o desta partida.
const TITULO_NOVA := "PENA DOURADA: %d DE %d"
const TITULO_REPETIDA := "PENA JÁ ENCONTRADA"
const DURACAO_MS := 2500
const DESLIZA_MS := 250
const ACENDE_MS := 400  # a pena nova espera a faixa assentar
const MARGEM := 10.0
const ALTURA := 38.0
const TOPO_Y := 4.0
const PASSO_DAS_PENAS := 12.0
const PENA_GRANDE := "pena_dourada"  # 16 quadros girando
const PENA_GRANDE_FPS := 12.0
## Quadro mais longo que isto (janela arrastada, carregamento) nao faz a faixa pular.
const QUADRO_MAXIMO_MS := 50

var _ci: CanvasItem
var _pincel: PincelUi
var _icones: IconesUi
var _progresso: ProgressoSalvo
var _fases: ListaFases
var _fase_da_pena := ""  # "" = repetida: nenhuma acende
var _ms := DURACAO_MS  # tempo da faixa: so anda jogando (a pausa segura)
var _agora := 0


func _init(ci: CanvasItem, pincel: PincelUi, progresso: ProgressoSalvo, fases: ListaFases) -> void:
	_ci = ci
	_pincel = pincel
	_icones = IconesUi.new(ci)
	_progresso = progresso
	_fases = fases


## Ouve Partida.pena_encontrada (a pena ja esta gravada no progresso). nova: so a que ainda nao tinha
## sido pega acende na faixa; pega de novo, as penas aparecem como estao.
func mostrar(fase_da_pena: String, nova: bool) -> void:
	_fase_da_pena = fase_da_pena if nova else ""
	_ms = 0


## Fase nova ou recomecada: a faixa da anterior nao continua nela.
func cancelar() -> void:
	_ms = DURACAO_MS


func na_tela() -> bool:
	return _ms < DURACAO_MS


func titulo() -> String:
	if _fase_da_pena.is_empty():
		return TITULO_REPETIDA
	return TITULO_NOVA % [penas_acesas().count(true), _fases.lista.size()]


## A pena de cada fase, na ordem do mapa: acesa ou ainda apagada.
func penas_acesas() -> Array[bool]:
	var acesas: Array[bool] = []
	for fase: Dictionary in _fases.lista:
		var id: String = fase["id"]
		acesas.append(_progresso.tem_pena(id) and (id != _fase_da_pena or _ms >= ACENDE_MS))
	return acesas


func atualiza(now: int, jogando: bool) -> void:
	var passou := clampi(now - _agora, 0, QUADRO_MAXIMO_MS)
	_agora = now
	if jogando and na_tela():
		_ms = mini(_ms + passou, DURACAO_MS)


## Distancia (px) do lugar final: negativa enquanto entra ou sai por cima.
func deslocamento() -> float:
	var falta := maxi(DESLIZA_MS - _ms, _ms - (DURACAO_MS - DESLIZA_MS))
	return -roundf(maxi(0, falta) / float(DESLIZA_MS) * (ALTURA + TOPO_Y))


func desenha(w: int) -> void:
	if not na_tela():
		return
	var acesas := penas_acesas()
	var largura_das_penas := acesas.size() * PASSO_DAS_PENAS - (PASSO_DAS_PENAS - IconesUi.LADO)
	var largura := maxf(largura_das_penas, PixelFont.width(titulo()) + 20.0) + MARGEM * 2.0
	var x := floorf((w - largura) * 0.5)
	var y := TOPO_Y + deslocamento()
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
	if _fases.lista[i]["id"] == _fase_da_pena:
		pulo = PuloUi.altura(_ms - ACENDE_MS)
	_icones.desenha(IconesUi.PENA if acesa else IconesUi.PENA_FALTA, x, y + pulo)
