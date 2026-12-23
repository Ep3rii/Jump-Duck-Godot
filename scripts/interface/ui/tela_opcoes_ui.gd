class_name TelaOpcoesUi
extends RefCounted
## OPCOES em abas (LayoutOpcoes; a CONTROLES fica em TelaControlesUi): as linhas ajustaveis da aba
## aberta (texto ou barra de volume), com a dica embaixo. Os botoes depois delas (VOLTAR...) sao
## desenhados pelo MenusUi.

const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const CENTRO_X := 160.0
const SEGMENTOS_VOLUME := 10
const NOMES_MODO: Dictionary = {"fullscreen": "TELA CHEIA", "borderless": "SEM BORDAS"}
const NOMES_RESOLUCAO: Array[String] = ["1280X720", "1600X900"]

var _pincel: PincelUi
var _botao: BotaoUi
var _moldura: MolduraMenuUi
var _abas: AbasUi
var _config: Configuracoes
var _estado: EstadoJogo
var _toque_em_uso: Callable  # () -> bool


func _init(pincel: PincelUi, botao: BotaoUi, moldura: MolduraMenuUi, abas: AbasUi,
		config: Configuracoes, estado: EstadoJogo, toque_em_uso: Callable) -> void:
	_pincel = pincel
	_botao = botao
	_moldura = moldura
	_abas = abas
	_config = config
	_estado = estado
	_toque_em_uso = toque_em_uso


## Desenha a aba aberta; devolve a partir de qual botao o laco generico segue.
func desenha(layout: Array, sel: int, now: int) -> int:
	_moldura.painel(26, 4, 294, 179)
	var i := _abas.desenha(layout, sel, LayoutOpcoes.aba_ativa("settings", _estado.aba_opcoes), now)
	while layout[i].has("ajuste"):
		_desenha_ajuste(layout[i], sel == i, now)
		i += 1
	_pincel.texto_liso(CENTRO_X, 170, dica(layout[clampi(sel, 0, layout.size() - 1)]),
		CoresUi.COL_HINT, PixelFont.CENTER)
	return i


## Dica da base, conforme o que esta selecionado; as de teclas somem com o dedo na tela.
func dica(selecionado: Dictionary) -> String:
	if selecionado.get("ajuste", -1) == Configuracoes.LINHA_TREMOR:
		return "A CÂMERA TREME NAS PANCADAS DOS CHEFES"
	if selecionado.get("ajuste", -1) == Configuracoes.LINHA_TAMANHO and _config.screen_mode == "fullscreen":
		return "O TAMANHO SÓ MUDA NO MODO JANELA"
	if _toque_em_uso.call():
		return ""
	if selecionado.has("aba"):
		return "ESQUERDA E DIREITA MUDAM A ABA   ESC VOLTA"
	if selecionado.has("ajuste"):
		return "ESQUERDA E DIREITA MUDAM   ESC VOLTA"
	return "ENTER ESCOLHE   ESC VOLTA"


## Linha com o nome e, no meio das setinhas, o valor escrito ou a barra de volume.
func _desenha_ajuste(r: Dictionary, on: bool, now: int) -> void:
	var linha: int = r["ajuste"]
	var cor := _cor_da_linha(linha, on)
	var mid := _desenha_linha(r, on, cor, now)
	var meio_y := floorf((r["y1"] + r["y2"]) / 2.0) + 1.0
	match linha:
		Configuracoes.LINHA_MUSICA:
			_barra_volume(mid - 39.0, meio_y, _config.music_volume, on)
		Configuracoes.LINHA_SONS:
			_barra_volume(mid - 39.0, meio_y, _config.sfx_volume, on)
		_:
			_pincel.texto_liso(mid, _botao.altura_texto(r), _valor_escrito(linha), cor, PixelFont.CENTER)


func _valor_escrito(linha: int) -> String:
	if linha == Configuracoes.LINHA_TELA:
		return _nome_modo()
	if linha == Configuracoes.LINHA_TAMANHO:
		return _nome_resolucao()
	return "LIGADO" if _config.tremor_camera else "DESLIGADO"


func _nome_modo() -> String:
	return NOMES_MODO.get(_config.screen_mode, "JANELA")


func _nome_resolucao() -> String:
	var indice := _config.resolution_index
	if indice == 0 or indice == 1:
		return NOMES_RESOLUCAO[indice]
	return "1920X1080"


## Texto da linha: o TAMANHO fica apagado em tela cheia (o tamanho so muda no modo janela).
func _cor_da_linha(linha: int, on: bool) -> Color:
	if linha == Configuracoes.LINHA_TAMANHO and _config.screen_mode == "fullscreen":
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
