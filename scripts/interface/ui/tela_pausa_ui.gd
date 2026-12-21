class_name TelaPausaUi
extends RefCounted
## PAUSA (pedido 2026-12-21: diz onde o pato esta): o numero e o nome da fase, as flores desta
## tentativa e se a pena dourada dela ja foi pega. Os botoes sao desenhados pelo MenusUi.

const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const CENTRO_X := 160.0
const NOME_Y := 42.0
const INFO_Y := 55.0

var _pincel: PincelUi
var _moldura: MolduraMenuUi
var _icones: IconesUi
var _estado: EstadoJogo
var _partida: Partida
var _progresso: ProgressoSalvo
var _fases: ListaFases


func _init(pincel: PincelUi, moldura: MolduraMenuUi, icones: IconesUi) -> void:
	_pincel = pincel
	_moldura = moldura
	_icones = icones


func ligar(estado: EstadoJogo, partida: Partida, progresso: ProgressoSalvo, fases: ListaFases) -> void:
	_estado = estado
	_partida = partida
	_progresso = progresso
	_fases = fases


func desenha() -> void:
	_moldura.painel(60, 6, 260, 174)
	_moldura.titulo(8, "PAUSA")
	var indice := _fases.indice(_estado.current_level_name)
	if indice < 0:
		return  # laboratorio e fase de testes: nao tem numero, pena nem recorde
	_pincel.texto(CENTRO_X, NOME_Y, "FASE %d: %s" % [indice + 1, _fases.lista[indice]["name"]],
		Color.WHITE, PixelFont.CENTER)
	_icones.desenha(IconesUi.FLOR, CENTRO_X - 58.0, INFO_Y)
	_pincel.texto(CENTRO_X - 46.0, INFO_Y, "%d DE %d" % [_partida.current_collectibles,
		_partida.total_collectibles], CoresUi.COL_YELLOW, PixelFont.LEFT)
	var tem := _progresso.tem_pena(_estado.current_level_name)
	_icones.desenha(IconesUi.PENA if tem else IconesUi.PENA_FALTA, CENTRO_X + 2.0, INFO_Y)
	_pincel.texto(CENTRO_X + 14.0, INFO_Y, "ENCONTRADA" if tem else "FALTA ACHAR",
		CoresUi.COL_YELLOW if tem else CoresUi.COL_HINT, PixelFont.LEFT)
