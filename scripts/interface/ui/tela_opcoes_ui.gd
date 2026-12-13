class_name TelaOpcoesUi
extends RefCounted
## Menu OPCOES: as linhas ajustaveis TELA, JANELA (texto) e MUSICA, EFEITOS (barras de volume),
## com a dica embaixo. Os botoes depois delas (VOLTAR...) sao desenhados pelo MenusUi.

const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const CENTRO_X := 160.0
const SEGMENTOS_VOLUME := 10
const NOMES_MODO: Dictionary = {"fullscreen": "TELA CHEIA", "borderless": "SEM BORDAS"}
const NOMES_RESOLUCAO: Array[String] = ["1280X720", "1600X900"]

var _pincel: PincelUi
var _botao: BotaoUi
var _moldura: MolduraMenuUi
var _config: Configuracoes


func _init(pincel: PincelUi, botao: BotaoUi, moldura: MolduraMenuUi, config: Configuracoes) -> void:
	_pincel = pincel
	_botao = botao
	_moldura = moldura
	_config = config


## Desenha a tela; devolve a partir de qual botao o laco generico segue.
func desenha(layout: Array, sel: int, now: int) -> int:
	_moldura.painel(30, 4, 290, 179)
	_moldura.titulo(10, "OPÇÕES")
	var valores: Array[String] = [_nome_modo(), _nome_resolucao()]
	var volumes: Array[int] = [_config.music_volume, _config.sfx_volume]
	for i in Configuracoes.SETTINGS_ADJUST_ROWS:
		var r: Dictionary = layout[i]
		var on := sel == i
		var mid := _desenha_linha(r, on, _cor_da_linha(i, on), now)
		var ty := _botao.altura_texto(r)
		if i < 2:
			_pincel.texto_liso(mid, ty, valores[i], _cor_da_linha(i, on), PixelFont.CENTER)
		else:
			# a barra (8 linhas) fica no meio da area livre do botao, nao do texto
			_barra_volume(mid - 39.0, floorf((r["y1"] + r["y2"]) / 2.0) + 1.0, volumes[i - 2], on)
	if sel == 1 and _config.screen_mode == "fullscreen":
		_pincel.texto_liso(CENTRO_X, 172, "O TAMANHO SÓ MUDA NO MODO JANELA", Color.WHITE, PixelFont.CENTER)
	else:
		_pincel.texto_liso(CENTRO_X, 172, "ESQUERDA E DIREITA MUDAM   ESC VOLTA", CoresUi.COL_HINT,
			PixelFont.CENTER)
	return Configuracoes.SETTINGS_ADJUST_ROWS


func _nome_modo() -> String:
	return NOMES_MODO.get(_config.screen_mode, "JANELA")


func _nome_resolucao() -> String:
	var indice := _config.resolution_index
	if indice == 0 or indice == 1:
		return NOMES_RESOLUCAO[indice]
	return "1920X1080"


## Texto da linha: a JANELA fica apagada em tela cheia (o tamanho so muda no modo janela).
func _cor_da_linha(i: int, on: bool) -> Color:
	if i == 1 and _config.screen_mode == "fullscreen":
		return CoresUi.COL_YELLOW_DARK if on else CoresUi.COL_DIM
	return CoresUi.COL_YELLOW_DARK if on else Color.WHITE


## Botao com o nome e as setinhas < >; devolve o meio da area livre (onde vai o valor).
func _desenha_linha(r: Dictionary, on: bool, fg: Color, now: int) -> float:
	var ty := _botao.altura_texto(r)
	_botao.desenha(r, on, now)
	_pincel.texto_liso(r["x1"] + 10, ty, r["label"], fg, PixelFont.LEFT)
	_pincel.texto_liso(r["x1"] + 76, ty, "<", fg, PixelFont.LEFT)
	_pincel.texto_liso(r["x2"] - 18, ty, ">", fg, PixelFont.LEFT)
	return (r["x1"] + 84 + r["x2"] - 18) / 2.0


## Barra de volume: 10 segmentos, cheios amarelos e vazios escuros. Na linha selecionada
## (amarela) a barra ganha uma moldura marrom atras, para manter a mesma leitura das outras.
func _barra_volume(x: float, ty: float, level: int, on: bool) -> void:
	if _pincel.tem_kit():
		# trilho rebaixado atras (marrom na linha selecionada) e 10 segmentos 6x8 do kit
		_pincel.nove_fatias("trilho_sel" if on else "trilho", x - 1, ty - 5, 80.0, 10.0)
		for b in SEGMENTOS_VOLUME:
			_pincel.peca_kit("seg_cheio" if b < level else "seg_vazio", x + b * 8, ty - 4)
		return
	if on:
		_pincel.retangulo(x - 1, ty - 5, x + 78, ty + 4, CoresUi.COL_YELLOW_DARK)
	for b in SEGMENTOS_VOLUME:
		var bar_col := CoresUi.COL_YELLOW if b < level else CoresUi.COL_DARK
		_pincel.retangulo(x + b * 8, ty - 4, x + b * 8 + 5, ty + 3, bar_col)
