class_name InterfaceJogo
extends Control
## Menus e HUD, desenhados em codigo (equivale ao Draw_64 do obj_game_manager). A tela tem
## 384x216 pixels do jogo (TelaJanela.TELA): o HUD usa os cantos dela e os menus continuam numa grade
## de 320x180, centrada (TelaJanela.UI_OFS), sempre em pixels inteiros. A fonte e a de pixel_font.gd (assets/sprites/arte/fonte.png).
## O layout dos botoes vem de Game.layout_menus.atual(); aqui so se desenha.
##
## Este no e a borda com o autoload Game: monta os modulos de scripts/interface/ui/ com os
## modulos do Game que cada um le e decide, por quadro, o que aparece (HUD, legenda, menus e o
## escurecimento atras deles).

const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")

## Escurecimento atras dos menus: quadriculado (dither ordenado, PixelFx.material_dither) no tom
## mais escuro da paleta, em degraus: 1/2 dos pixels na pausa, 1/4 nos menus fora da fase.
const ESCURO_PAUSA := 0.5
const ESCURO_LEVE := 0.25

## Relogio das animacoes da UI em ms (flor-cursor, logo, coracoes, bolhas, estrelas, setinha).
## E o relogio real; as capturas trocam por um relogio de quadros para sairem sempre iguais.
var relogio_ms: Callable = Callable(Time, "get_ticks_msec")
var pincel: PincelUi
var hud: HudUi
var faixa_pena: FaixaPenaUi
var legenda: LegendaUi
var menus: MenusUi

var _escuro := 0.0
var _escurecer: Control
var _estado_antes := ""
var _estado_ms := 0  # quando o game_state atual comecou (estrelas do resultado)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_criar_escurecer()
	pincel = PincelUi.new(self)
	hud = HudUi.new(self, pincel, Game.partida, Game.estado, _pato_parado,
		func() -> bool: return Game.config.tremor_camera)
	faixa_pena = FaixaPenaUi.new(self, pincel)
	Game.partida.pena_encontrada.connect(faixa_pena.mostrar)
	legenda = LegendaUi.new(self, Game.legendas, _tema_da_caixa)
	menus = MenusUi.new(self, pincel, Game.estado, Game.layout_menus)
	menus.ligar_telas(self, Game.partida, Game.progresso, Game.fases, Game.config,
		Game.espera_tecla, Game.mapa_teclas, func() -> bool: return Game.toque.usando_toque)


func _process(_delta: float) -> void:
	queue_redraw()


## Atras do desenho da UI (show_behind_parent): escurece o jogo, nao os menus.
func _criar_escurecer() -> void:
	_escurecer = Control.new()
	_escurecer.name = "Escurecer"
	_escurecer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_escurecer.show_behind_parent = true
	_escurecer.material = PixelFx.material_dither()
	_escurecer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_escurecer.draw.connect(_desenhar_escurecer)
	add_child(_escurecer)


func _desenhar_escurecer() -> void:
	if _escuro > 0.0:
		_escurecer.draw_rect(Rect2(Vector2.ZERO, Vector2(TelaJanela.TELA)), Color(CoresUi.COL_ESCURO, _escuro))


## O contador de flores volta quando o pato para (HudFloresUi).
func _pato_parado() -> bool:
	var pato := get_tree().get_first_node_in_group("player") as Player
	return pato != null and pato.corpo.move == 0 and pato.corpo.spdv == 0.0


func _tema_da_caixa() -> int:
	return MolduraCaixa.tema_da_cena(get_tree())


func _draw() -> void:
	var tela := Vector2(TelaJanela.TELA)
	var state: String = Game.estado.game_state
	var now: int = relogio_ms.call()
	if state != _estado_antes:
		_estado_antes = state
		_estado_ms = now
	faixa_pena.atualiza(now, state == "playing")
	if _mostra_hud(state):
		hud.desenha(int(tela.x), int(tela.y), now)
	if Game.estado.in_level and state == "playing":
		faixa_pena.topo = FaixaPenaUi.TOPO_Y_COM_TOQUE if Game.toque.ativo() else FaixaPenaUi.TOPO_Y
		legenda.desenha(tela, now, faixa_pena.base())
		faixa_pena.desenha(int(tela.x))
	_ajusta_escuro(state)
	if state == "playing" or state == "cutscene":
		return
	# os menus usam a grade de 320x180, centrada na tela
	draw_set_transform(TelaJanela.UI_OFS)
	menus.desenha(state, now, _estado_ms)
	draw_set_transform(Vector2.ZERO)


## HUD nos cantos da tela inteira: jogando, na pausa e nas telas abertas a partir da pausa.
func _mostra_hud(state: String) -> bool:
	if not Game.estado.in_level:
		return false
	return state == "playing" or state == "pause" \
		or (state in ["settings", "controls", "credits"] and Game.estado.pause_origin == "pause")


func _ajusta_escuro(state: String) -> void:
	var dim := ESCURO_PAUSA
	if state == "playing" or state == "cutscene" or state == "main":
		dim = 0.0
	elif state in ["settings", "controls", "levels", "album", "credits"] and not Game.estado.in_level:
		dim = ESCURO_LEVE
	if dim != _escuro:
		_escuro = dim
		_escurecer.queue_redraw()
