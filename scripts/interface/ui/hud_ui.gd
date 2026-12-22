class_name HudUi
extends RefCounted
## HUD limpo (pedido do dono): sem caixas nem tempo na tela; so os coracoes (vida) no canto
## esquerdo e as flores coletadas no direito (que somem sozinhas, HudFloresUi), com as chaves e o folego embaixo dos coracoes. O
## contorno escuro da arte e a sombra do texto bastam para ler contra o cenario. Sem barra de
## vida nem nome do chefe: o dano acumulado aparece so no proprio chefe.

const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const PRIMEIRA_LINHA_Y := 21.0  # proxima linha livre embaixo dos coracoes

var coracoes: HudCoracoesUi
var flores: HudFloresUi
var chaves: HudChavesUi
var folego: HudFolegoUi

var _ci: CanvasItem
var _pincel: PincelUi
var _partida: Partida
var _estado: EstadoJogo


## pato_parado e tremor_permitido: () -> bool.
func _init(ci: CanvasItem, pincel: PincelUi, partida: Partida, progresso: ProgressoSalvo,
		estado: EstadoJogo, pato_parado: Callable, tremor_permitido: Callable) -> void:
	_ci = ci
	_pincel = pincel
	_partida = partida
	_estado = estado
	coracoes = HudCoracoesUi.new(ci, partida, tremor_permitido)
	flores = HudFloresUi.new(ci, pincel, partida, pato_parado)
	chaves = HudChavesUi.new(ci, partida, progresso, estado)
	folego = HudFolegoUi.new(ci, pincel, partida)


## HUD nos cantos da tela inteira (w x h).
func desenha(w: int, h: int, now: int) -> void:
	if _partida.debug_invincible:
		_pincel.texto_fonte_normal(4, h - 8, "TESTE: INVENCÍVEL", CoresUi.COL_YELLOW, PixelFont.LEFT)
	coracoes.desenha(now)
	flores.atualiza(now, _estado.game_state != "playing")
	flores.desenha(w)
	var row_y := chaves.desenha(PRIMEIRA_LINHA_Y)
	if _partida.show_air:
		folego.desenha(row_y, now)
	else:
		folego.reinicia()

