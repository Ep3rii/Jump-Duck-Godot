class_name LegendaUi
extends RefCounted
## Legenda/fala da vez (Game.legendas.legendar) numa caixa de texto no alto da tela: moldura de
## madeira ou de pedra conforme a fase, aba com o nome de quem fala, texto letra a letra e,
## quando a fala inteira ja apareceu e espera o jogador, a setinha para baixo piscando.

const PixelFont := preload("res://scripts/interface/pixel_font.gd")

## Canto de cima da caixa das legendas (abaixo do HUD; a aba do nome sobe 10 px) e largura minima
## da caixa das falas de personagem (as falas curtas nao ficam numa caixinha apertada).
const LEGENDA_Y := 28.0
const VAO_DA_FAIXA := 12.0  # a aba do nome (10 px) e uma folga
const LEGENDA_LARG_MIN := 160.0
## px a mais embaixo da caixa da fala que espera a tecla (lugar da setinha de avancar).
const SETA_FAIXA := 4.0

var _ci: CanvasItem
var _legendas: FilaLegendas
var _tema_atual: Callable  # () -> int (MolduraCaixa.MADEIRA ou PEDRA)


func _init(ci: CanvasItem, legendas: FilaLegendas, tema_atual: Callable) -> void:
	_ci = ci
	_legendas = legendas
	_tema_atual = tema_atual


## Onde a caixa comeca: no lugar dela, ou logo abaixo do que ocupa o alto da tela ate 'ocupado_ate'.
static func topo_da_caixa(ocupado_ate: float) -> float:
	return maxf(LEGENDA_Y, ocupado_ate + VAO_DA_FAIXA)


## Caixa centrada na largura da tela 'tela', abaixo de 'ocupado_ate' (a faixa da pena).
func desenha(tela: Vector2, now: int, ocupado_ate := 0.0) -> void:
	var l: Dictionary = _legendas.atual()
	if l.is_empty():
		return
	var tema: int = _tema_atual.call()
	var linhas := TextoCaixa.quebra(String(l.get("corpo", l["texto"])), FilaLegendas.LEGENDA_LARGURA)
	var fala: bool = l["fala"]
	var nome: String = l.get("nome", "")
	# fala que espera a tecla: uma faixa a mais embaixo para a setinha caber dentro da moldura
	var espera: bool = l.get("espera", false)
	var tam := _tamanho(linhas, fala, nome, espera)
	var x0 := floorf(tela.x * 0.5 - tam.x * 0.5)
	var y0 := topo_da_caixa(ocupado_ate)
	MolduraCaixa.desenha_caixa(_ci, Rect2(x0, y0, tam.x, tam.y), tema)
	if not nome.is_empty():
		MolduraCaixa.desenha_aba(_ci, x0 + 6.0, y0 - 10.0, nome, tema)
	var letras := int(l.get("letras", -1.0))
	_desenha_texto(linhas, letras, fala, x0, y0, tam)
	if espera and letras >= MaquinaEscrever.total_letras(linhas):
		# canto de baixo/direita do miolo (a margem de baixo da moldura e de 7 px com a sombra)
		IconesCaixa.desenha(_ci, IconesCaixa.SETA_AVANCAR, x0 + tam.x - 16.0,
			y0 + tam.y - 7.0 - IconesCaixa.SETA_AVANCAR_TAM.y, now / 1000.0)


func _tamanho(linhas: PackedStringArray, fala: bool, nome: String, espera: bool) -> Vector2:
	var tam := TextoCaixa.tamanho_caixa(linhas, LEGENDA_LARG_MIN if fala else 0.0)
	if not nome.is_empty():
		tam.x = maxf(tam.x, TextoCaixa.largura(nome) + 9.0 + 16.0)
	if espera:
		tam.y += SETA_FAIXA
	return tam


## Falas comecam na esquerda (como um dialogo); avisos curtos ficam centrados.
func _desenha_texto(linhas: PackedStringArray, letras: int, fala: bool, x0: float, y0: float,
		tam: Vector2) -> void:
	if fala:
		TextoCaixa.desenha_linhas(_ci, x0 + TextoCaixa.PAD_X, y0 + TextoCaixa.PAD_Y, linhas, letras,
			TextoCaixa.COR_TEXTO)
		return
	TextoCaixa.desenha_linhas(_ci, x0 + floorf(tam.x * 0.5), y0 + TextoCaixa.PAD_Y, linhas,
		letras, TextoCaixa.COR_TEXTO, PixelFont.CENTER)
