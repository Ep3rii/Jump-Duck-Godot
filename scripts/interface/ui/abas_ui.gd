class_name AbasUi
extends RefCounted
## Fileira de abas de OPCOES (LayoutOpcoes): a aberta tem o nome amarelo e um traco embaixo; com
## a selecao nela, fica inteira amarela como os outros botoes.

const PixelFont := preload("res://scripts/interface/pixel_font.gd")

var _pincel: PincelUi
var _botao: BotaoUi


func _init(pincel: PincelUi, botao: BotaoUi) -> void:
	_pincel = pincel
	_botao = botao


## Desenha as abas (os primeiros botoes do layout) e devolve quantas sao.
func desenha(layout: Array, sel: int, ativa: int, now: int) -> int:
	var n := 0
	while n < layout.size() and layout[n].has("aba"):
		_desenha_aba(layout[n], n == ativa, n == sel, now)
		n += 1
	return n


func _desenha_aba(r: Dictionary, aberta: bool, selecionada: bool, now: int) -> void:
	_botao.desenha_com_texto(r, selecionada, now)
	if selecionada or not aberta:
		return
	var cx: float = (r["x1"] + r["x2"] + 1.0) / 2.0
	_pincel.texto(cx, _botao.altura_texto(r), r["label"], CoresUi.COL_YELLOW, PixelFont.CENTER)
	_pincel.retangulo(r["x1"] + 4, r["y2"] - 1, r["x2"] - 4, r["y2"] - 1, CoresUi.COL_YELLOW)
