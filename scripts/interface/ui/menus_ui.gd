class_name MenusUi
extends RefCounted
## Telas de menu na grade de 320x180 (quem chama ja centrou a grade na tela): escolhe a tela do
## game_state e desenha, depois dela, os botoes comuns do layout (Game.layout_menus.atual()).
## Cada tela com conteudo proprio fica no seu modulo (TelaFasesUi, TelaControlesUi...). Fora da
## fase, as telas do menu ficam sobre o MAPA DA AVENTURA (MapaAventuraUi, pedido 2026-12-13).

const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const CENTRO_X := 160.0
## Logo no alto do menu principal, centrado em cima dos botoes.
const LOGO_CENTRO := Vector2(160, 40)
## Painel atras dos botoes do menu principal (LayoutMenus._principal).
const PAINEL_PRINCIPAL := Rect2(84, 70, 152, 86)
## Telas do menu (fora da fase) desenhadas sobre o mapa.
## (so a do JOGAR e o album que abre dela: o menu principal e as outras ficam sobre a fazenda da cena do menu)
const TELAS_NO_MAPA: Array[String] = ["levels", "album"]

var botao: BotaoUi
var moldura: MolduraMenuUi
var logo: LogoUi
var fases: TelaFasesUi
var controles: TelaControlesUi
var opcoes: TelaOpcoesUi
var resultado: TelaResultadoUi
var fim_de_jogo: TelaFimDeJogoUi
var creditos: TelaCreditosUi
var mapa: MapaAventuraUi
var pausa: TelaPausaUi
var album: TelaAlbumUi
var icones: IconesUi

var _pincel: PincelUi
var _estado: EstadoJogo
var _layout_menus: LayoutMenus


## Pecas comuns a todas as telas; as telas em si vem em ligar_telas().
func _init(ci: CanvasItem, pincel: PincelUi, estado: EstadoJogo, layout_menus: LayoutMenus) -> void:
	_pincel = pincel
	_estado = estado
	_layout_menus = layout_menus
	botao = BotaoUi.new(ci, pincel)
	moldura = MolduraMenuUi.new(pincel)
	logo = LogoUi.new(ci, pincel)
	icones = IconesUi.new(ci)


## Liga as telas que leem outros modulos do Game (cada uma recebe so o que usa).
func ligar_telas(ci: CanvasItem, partida: Partida, progresso: ProgressoSalvo, lista_fases: ListaFases,
		config: Configuracoes, espera_tecla: EsperaTecla, mapa_teclas: MapaTeclas,
		toque_em_uso: Callable) -> void:
	mapa = MapaAventuraUi.new(ci, progresso, lista_fases)
	fases = TelaFasesUi.new(ci, _pincel, icones, progresso, lista_fases, mapa)
	var abas := AbasUi.new(_pincel, botao)
	controles = TelaControlesUi.new(_pincel, botao, moldura, abas, espera_tecla, mapa_teclas,
		toque_em_uso)
	opcoes = TelaOpcoesUi.new(_pincel, botao, moldura, abas, config, _estado, toque_em_uso)
	resultado = TelaResultadoUi.new(ci, _pincel, moldura, icones, partida)
	pausa = TelaPausaUi.new(_pincel, moldura, icones)
	pausa.ligar(_estado, partida, lista_fases)
	album = TelaAlbumUi.new(ci, _pincel, moldura, botao, icones)
	album.ligar(progresso, lista_fases)
	fim_de_jogo = TelaFimDeJogoUi.new(ci, _pincel, moldura, partida)
	creditos = TelaCreditosUi.new(_pincel, moldura, logo, _estado)


## 'inicio_estado_ms' = quando o game_state atual comecou (estrelas do resultado).
func desenha(state: String, now: int, inicio_estado_ms: int) -> void:
	var layout: Array = _layout_menus.atual()
	var sel: int = _estado.ui_selection
	if not _estado.in_level and state in TELAS_NO_MAPA:
		mapa.desenha_fundo()
	var generic_from := _desenha_tela(state, layout, sel, now, inicio_estado_ms)
	for i in range(generic_from, layout.size()):
		botao.desenha_com_texto(layout[i], sel == i, now)


## Conteudo proprio da tela; devolve a partir de qual botao o laco generico desenha.
func _desenha_tela(state: String, layout: Array, sel: int, now: int, inicio_estado_ms: int) -> int:
	match state:
		"main":
			# logo e botoes num painel (o cenario da fazenda fica atras: menu.gd); o mapa com os
			# marcos e a tela do JOGAR (TelaFasesUi)
			logo.desenha(LOGO_CENTRO.x, LOGO_CENTRO.y, now)
			moldura.painel(PAINEL_PRINCIPAL.position.x, PAINEL_PRINCIPAL.position.y,
				PAINEL_PRINCIPAL.end.x, PAINEL_PRINCIPAL.end.y)
		"levels":
			return fases.desenha(layout, sel, now)
		"confirmar_novo":
			moldura.painel(60, 48, 260, 156)
			moldura.titulo(52, "APAGAR PROGRESSO")
			_pincel.texto(CENTRO_X, 84, "COMEÇAR DO ZERO?", Color.WHITE, PixelFont.CENTER)
			_pincel.texto(CENTRO_X, 98, "O PROGRESSO SERÁ APAGADO", CoresUi.COL_YELLOW, PixelFont.CENTER)
		"credits":
			creditos.desenha(now)
		"controls":
			return controles.desenha(layout, sel, now)
		"settings":
			return opcoes.desenha(layout, sel, now)
		"pause":
			pausa.desenha()
		"album":
			return album.desenha(layout, sel, now)
		"complete":
			resultado.desenha(layout, now, inicio_estado_ms)
		"gameover":
			fim_de_jogo.desenha(now)
	return 0
