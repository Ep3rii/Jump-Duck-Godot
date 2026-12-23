class_name TelaCreditosUi
extends RefCounted
## Tela de CREDITOS (tambem a do fim do jogo, com o agradecimento). Os botoes sao desenhados
## pelo MenusUi.

const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const CENTRO_X := 160.0

var _pincel: PincelUi
var _moldura: MolduraMenuUi
var _logo: LogoUi
var _estado: EstadoJogo


func _init(pincel: PincelUi, moldura: MolduraMenuUi, logo: LogoUi, estado: EstadoJogo) -> void:
	_pincel = pincel
	_moldura = moldura
	_logo = logo
	_estado = estado


func desenha(now: int) -> void:
	var cx := CENTRO_X
	_moldura.painel(30, 6, 290, 176)
	_moldura.titulo(10, "CRÉDITOS")
	if LogoUi.existe():
		_logo.desenha(cx, 46, now)
	else:
		_pincel.texto(cx, 48, "JUMP DUCK", CoresUi.COL_YELLOW, PixelFont.CENTER, 2.0)
	_pincel.texto(cx, 66, "UM PATO EM BUSCA DO SEU AMOR", Color.WHITE, PixelFont.CENTER)
	_pincel.texto(cx, 86, "FEITO POR", CoresUi.COL_YELLOW, PixelFont.CENTER)
	_pincel.texto(cx, 98, "EUZÉBIO P. DA SILVA FILHO", Color.WHITE, PixelFont.CENTER)
	_pincel.texto(cx, 116, "MÚSICA: TRILHA ORIGINAL", Color.WHITE, PixelFont.CENTER)
	_pincel.texto(cx, 128, "MOTOR: GODOT", Color.WHITE, PixelFont.CENTER)
	if _estado.credits_after_ending:
		_pincel.texto(cx, 143, "FIM! OBRIGADO POR JOGAR!", CoresUi.COL_HI, PixelFont.CENTER)
