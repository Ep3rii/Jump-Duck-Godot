class_name HudUi
extends RefCounted
## HUD limpo (pedido do dono): sem caixas nem tempo na tela; so os coracoes (vida) no canto
## esquerdo e as flores coletadas no direito, com as chaves e o folego embaixo dos coracoes. O
## contorno escuro da arte e a sombra do texto bastam para ler contra o cenario. Sem barra de
## vida nem nome do chefe: o dano acumulado aparece so no proprio chefe.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")
const Chave := preload("res://scripts/objetos/chave.gd")

const PRIMEIRA_LINHA_Y := 21.0  # proxima linha livre embaixo dos coracoes
const CHAVES_VISIVEIS := 4

var coracoes: HudCoracoesUi
var folego: HudFolegoUi

var _ci: CanvasItem
var _pincel: PincelUi
var _partida: Partida
var _progresso: ProgressoSalvo
var _estado: EstadoJogo


func _init(ci: CanvasItem, pincel: PincelUi, partida: Partida, progresso: ProgressoSalvo,
		estado: EstadoJogo) -> void:
	_ci = ci
	_pincel = pincel
	_partida = partida
	_progresso = progresso
	_estado = estado
	coracoes = HudCoracoesUi.new(ci, partida)
	folego = HudFolegoUi.new(ci, pincel, partida)


## HUD nos cantos da tela inteira (w x h).
func desenha(w: int, h: int, now: int) -> void:
	if _partida.debug_invincible:
		_pincel.texto_fonte_normal(4, h - 8, "TESTE: INVENCÍVEL", CoresUi.COL_YELLOW, PixelFont.LEFT)
	coracoes.desenha(now)
	_desenha_flores(w)
	var row_y := _desenha_chave_do_rei(PRIMEIRA_LINHA_Y, now)
	row_y = _desenha_chaves(row_y)
	if _partida.show_air:
		folego.desenha(row_y, now)
	else:
		folego.reinicia()


## Flores: a flor do jogo (parada no 1o quadro) e "coletadas/total" no canto direito.
func _desenha_flores(w: int) -> void:
	var txt := "%d/%d" % [_partida.current_collectibles, _partida.total_collectibles]
	var tw := PixelFont.width(txt)
	var tx := float(w) - 5.0 - tw
	Sprites.draw_frame(_ci, "flor", Rect2(floorf(tx - 17.0), 3, 16, 16), 0)
	var todas := _partida.current_collectibles >= _partida.total_collectibles
	_pincel.texto_fonte_normal(tx, 11, txt, CoresUi.COL_YELLOW if todas else Color.WHITE, PixelFont.LEFT)


## A chave dourada do Rei, guardada desde a Sala do Trono, aparece so na fase em que e usada
## (a da porta grande).
func mostra_chave_do_rei() -> bool:
	return _progresso.chave_rei and _estado.current_level_name == ListaFases.FASE_DA_PORTA_GRANDE


## Devolve a proxima linha livre.
func _desenha_chave_do_rei(row_y: float, now: int) -> float:
	if not mostra_chave_do_rei() or not Sprites.has_art("chave_dourada"):
		return row_y
	Sprites.draw_frame(_ci, "chave_dourada", Rect2(4, row_y - 1.0, 16, 16), (now / 60) % 16)
	return row_y + 15.0


## Chaves no bolso: uma chave desenhada por unidade (cabem 4). Devolve a proxima linha livre.
func _desenha_chaves(row_y: float) -> float:
	if _partida.keys <= 0:
		return row_y
	for i in mini(_partida.keys, CHAVES_VISIVEIS):
		Chave.draw_key(_ci, Vector2(10 + i * 13, row_y + 5.5))
	return row_y + 13.0
