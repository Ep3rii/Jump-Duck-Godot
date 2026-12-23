class_name TelaControlesUi
extends RefCounted
## Aba CONTROLES de OPCOES: uma linha por acao com as 2 teclas dela (MapaTeclas.teclas); a coluna escolhida
## fica destacada e, esperando a tecla nova, pisca "...". Os botoes depois das acoes (VOLTAR...)
## sao desenhados pelo MenusUi.

const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const CENTRO_X := 160.0
const COLUNA_X := 149.0  # canto esquerdo da 1a coluna de teclas
const COLUNA_PASSO := 65.0
const COLUNA_LARG := 61.0

var _pincel: PincelUi
var _botao: BotaoUi
var _moldura: MolduraMenuUi
var _abas: AbasUi
var _espera_tecla: EsperaTecla
var _mapa_teclas: MapaTeclas
var _toque_em_uso: Callable  # () -> bool


func _init(pincel: PincelUi, botao: BotaoUi, moldura: MolduraMenuUi, abas: AbasUi,
		espera_tecla: EsperaTecla, mapa_teclas: MapaTeclas, toque_em_uso: Callable) -> void:
	_pincel = pincel
	_botao = botao
	_moldura = moldura
	_abas = abas
	_espera_tecla = espera_tecla
	_mapa_teclas = mapa_teclas
	_toque_em_uso = toque_em_uso


## Desenha a tela; devolve a partir de qual botao o laco generico segue.
func desenha(layout: Array, sel: int, now: int) -> int:
	_moldura.painel(26, 4, 294, 179)
	var i := _abas.desenha(layout, sel, LayoutOpcoes.ABA_CONTROLES, now)
	while layout[i].has("tecla"):
		_desenha_linha(layout[i], sel == i, now)
		i += 1
	_pincel.texto_liso(CENTRO_X, 170, dica(), CoresUi.COL_HINT, PixelFont.CENTER)
	return i


## Com o dedo na tela nao ha tecla para sugerir, so a que o botao tocado espera.
func dica() -> String:
	if not _espera_tecla.tecla_esperando.is_empty():
		return "APERTE A NOVA TECLA" if _toque_em_uso.call() else "APERTE A NOVA TECLA   ESC CANCELA"
	return "" if _toque_em_uso.call() else "ENTER TROCA   < > COLUNA   ESC VOLTA"


func _desenha_linha(r: Dictionary, on: bool, now: int) -> void:
	var ty: float = (r["y1"] + r["y2"]) / 2.0
	_botao.desenha(r, on, now)
	_pincel.texto_liso(r["x1"] + 7, ty + 1, r["label"],
		CoresUi.COL_YELLOW_DARK if on else Color.WHITE, PixelFont.LEFT)
	var acao: String = r["tecla"]
	for c in 2:
		_desenha_campo(r, ty, acao, c, on and _espera_tecla.tecla_coluna == c, now)


## Campo da tecla 'c' (0 ou 1) da acao, com o nome da tecla (ou "..." piscando esperando a nova).
func _desenha_campo(r: Dictionary, ty: float, acao: String, c: int, escolhida: bool,
		now: int) -> void:
	var bx1 := COLUNA_X + c * COLUNA_PASSO
	var bx2 := bx1 + COLUNA_LARG
	var esperando := escolhida and _espera_tecla.tecla_esperando == acao
	if _pincel.tem_kit():
		_pincel.nove_fatias("campo_sel" if escolhida else "campo", bx1, r["y1"] + 2,
			bx2 - bx1 + 1.0, r["y2"] - r["y1"] - 3.0)
	else:
		_pincel.retangulo(bx1, r["y1"] + 2, bx2, r["y2"] - 2, CoresUi.COL_DARK)
		if escolhida:
			_pincel.contorno(bx1, r["y1"] + 2, bx2, r["y2"] - 2, Color.WHITE)
	var nome: String = MapaTeclas.nome_tecla(_mapa_teclas.teclas[acao][c])
	if esperando:
		nome = "..." if (now / 250) % 2 == 0 else ""
	var cor := CoresUi.COL_YELLOW if escolhida else CoresUi.COL_HINT
	_pincel.texto_liso((bx1 + bx2) / 2.0, ty + 1, nome, cor, PixelFont.CENTER)
