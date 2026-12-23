@tool
class_name TorreDecoracao
extends RefCounted
## Decoracao da torre (tools/arte/revisao_34_torre_decor.py, tipos 24..36, e o estandarte do rei),
## para encher as paredes da torre. CHAO = origem no meio da base; PAREDE/TETO = origem no meio
## da borda de cima (onde a peca fica presa); 'variacao' escolhe o desenho das pecas com mais de
## um (-1 = pela posicao):
## - Estante (32x48, 2 desenhos), Barril (16x18, 2), Pilha de barris (40x32), Caixotes (32x32,
##   2; de fundo, escuros, nao sao a caixa de pegar): CHAO, parados.
## - Armadura (30x46): CHAO, a origem e o meio do pedestal; pluma e flamula balancam.
## - Correntes: TETO (origem no ponto de cima); tiles_h = comprimento em blocos (minimo 3): os
##   3 de baixo balancam (gancho e argola), os de cima sao trecho reto (corrente_elo).
## - Tapecaria (24x56): PAREDE, origem no meio da vara; ondula devagar.
## - Retrato do Rei (24x30): PAREDE, origem no prego. Escudo (28x28, 3 brasoes): PAREDE.
## - Janela com grade (24x32): PAREDE; ceu da noite com estrelas e nuvem; luz fria fraca.
## - Teia (32x32): no canto do teto com a parede; origem no canto de cima a esquerda, ou a
##   direita com 'espelhado' (a peca fica a esquerda da origem). Aranha desce e sobe.
## - Velas (16x16) e Candelabro (18x40): CHAO; chamas tremendo; acendem o escuro como a tocha.
## - Estandarte do rei: pende da parede; a origem e o ponto de cima (onde ele fica preso).
## - Quadros (24x24, 3 pinturas) e Janela quebrada (24x32, cortina ao vento): PAREDE. Vaso
##   (16x20, 2) e Mesa com mapa (40x24): CHAO. Gaiola (20x32): TETO, balanca. (revisao_44)
## - Ameia (16x24, 2 desenhos; revisao_62_leitura.py): CHAO, parada; o parapeito do terraco. Mais escura que a de
##   ameia_abrigo.gd: essa e de enfeite, o pato passa na frente dela.
## - Cadeira (16x32, 2 desenhos: virada para cada lado) e Fonte (48x48, o jato animado): CHAO, sala
##   do trono (revisao_50_trono.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const QUADROS := PecaDecoracao.QUADROS

## Pecas de chao: arte e quantos quadros a tira tem (animada = 16; parada = os desenhos).
const TORRE_CHAO := {
	TipoDecoracao.ESTANTE: ["cenario/estante", 2],
	TipoDecoracao.BARRIL: ["cenario/barril", 2],
	TipoDecoracao.PILHA_BARRIS: ["cenario/barris_pilha", 1],
	TipoDecoracao.CAIXOTES: ["cenario/caixotes", 2],
	TipoDecoracao.VELAS: ["cenario/velas", 16],
	TipoDecoracao.CANDELABRO: ["cenario/candelabro", 16],
	TipoDecoracao.AMEIA: ["cenario/ameia_fundo", 2],
	TipoDecoracao.VASO: ["cenario/vaso", 2],
	TipoDecoracao.MESA_MAPA: ["cenario/mesa_mapa", 1],
	TipoDecoracao.CADEIRA: ["cenario/cadeira", 2],
	TipoDecoracao.FONTE: ["cenario/fonte", 16],
}
## Pecas de parede (origem no meio da borda de cima): arte, quadros e fps (0 = parada).
const TORRE_PAREDE := {
	TipoDecoracao.TAPECARIA: ["cenario/tapecaria", 16, 6.0],
	TipoDecoracao.RETRATO: ["cenario/retrato_rei", 1, 0.0],
	TipoDecoracao.JANELA_GRADE: ["cenario/janela_grade", 16, 4.0],
	TipoDecoracao.ESCUDO: ["cenario/escudo", 3, 0.0],
	TipoDecoracao.QUADROS: ["cenario/quadros", 3, 0.0],
	TipoDecoracao.JANELA_QUEBRADA: ["cenario/janela_quebrada", 16, 8.0],
	TipoDecoracao.GAIOLA: ["cenario/gaiola", 16, 6.0],
}
const ARTE_ARMADURA := "cenario/armadura"
const ARMADURA_MEIO := 12.0  # x do meio do pedestal no quadro de 30 px
const ARTE_CORRENTES := "cenario/correntes"
const ARTE_CORRENTE_ELO := "cenario/corrente_elo"
const CORRENTE_BALANCA := 3  # blocos de baixo que balancam
const ARTE_TEIA := "cenario/teia"
const ARTE_ESTANDARTE := "cenario/estandarte"
const FPS_TORRE_VENTO := 6.0  # pluma, flamula, tapecaria, correntes e teia: vento calmo
const FPS_VELA := 12.0
const FPS_ESTANDARTE := 8.0
## Caixa ocupada (x0, y0, x1, y1) de cada peca da torre em volta da origem (a mesma de
## tools/fases/gerar_partes/decor_torre.py). As correntes e a teia ficam de fora (finas, no teto).
const CAIXA_TORRE := {
	TipoDecoracao.ESTANTE: Rect2(-16, -48, 32, 48),
	TipoDecoracao.BARRIL: Rect2(-8, -18, 16, 18),
	TipoDecoracao.PILHA_BARRIS: Rect2(-20, -32, 40, 32),
	TipoDecoracao.ARMADURA: Rect2(-12, -46, 30, 46),
	TipoDecoracao.CAIXOTES: Rect2(-16, -32, 32, 32),
	TipoDecoracao.VELAS: Rect2(-8, -16, 16, 16),
	TipoDecoracao.CANDELABRO: Rect2(-9, -40, 18, 40),
	TipoDecoracao.AMEIA: Rect2(-8, -24, 16, 24),
	TipoDecoracao.TAPECARIA: Rect2(-12, 0, 24, 56),
	TipoDecoracao.RETRATO: Rect2(-12, 0, 24, 30),
	TipoDecoracao.JANELA_GRADE: Rect2(-12, 0, 24, 32),
	TipoDecoracao.ESCUDO: Rect2(-14, 0, 28, 28),
	TipoDecoracao.QUADROS: Rect2(-12, 0, 24, 24),
	TipoDecoracao.JANELA_QUEBRADA: Rect2(-12, 0, 24, 32),
	TipoDecoracao.VASO: Rect2(-8, -20, 16, 20),
	TipoDecoracao.MESA_MAPA: Rect2(-20, -24, 40, 24),
	TipoDecoracao.GAIOLA: Rect2(-10, 0, 20, 32),
	TipoDecoracao.CADEIRA: Rect2(-8, -32, 16, 32),
	TipoDecoracao.FONTE: Rect2(-24, -48, 48, 48),
	TipoDecoracao.TRONO: Rect2(-24, -48, 48, 48),
}
const CAIXA_TOCHA := Rect2(-6, -16, 12, 20)
const CAIXA_ESTANDARTE := Rect2(-8, 0, 16, 48)


## A peca ocupa um pedaco da parede da torre (peca da torre, estandarte ou tocha)?
static func ocupa_parede(tipo: int) -> bool:
	return caixa_na_parede(tipo).has_area()


## Caixa em volta da origem que a peca ocupa na parede; vazia nas outras.
static func caixa_na_parede(tipo: int) -> Rect2:
	if tipo == TipoDecoracao.TOCHA:
		return CAIXA_TOCHA
	if tipo == TipoDecoracao.ESTANDARTE:
		return CAIXA_ESTANDARTE
	return CAIXA_TORRE.get(tipo, Rect2())


func desenhadores() -> Dictionary:
	var tabela := {
		TipoDecoracao.ARMADURA: armadura,
		TipoDecoracao.CORRENTES: correntes,
		TipoDecoracao.TEIA: teia,
		TipoDecoracao.ESTANDARTE: estandarte,
	}
	for tipo: int in TORRE_CHAO:
		tabela[tipo] = peca_de_chao
	for tipo: int in TORRE_PAREDE:
		tabela[tipo] = peca_de_parede
	return tabela


## Velas e candelabro tremem no ritmo da tocha; as paradas usam o desenho da posicao.
func peca_de_chao(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	var d: Array = TORRE_CHAO[peca.tipo]
	var n: int = d[1]
	var q := peca.variacao_de(n)
	if n == QUADROS:
		q = peca.quadro_chama(FPS_VELA)
	PecaDecoracao.desenhar_pe_no_chao(canvas, d[0], n, q)


func peca_de_parede(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	var d: Array = TORRE_PAREDE[peca.tipo]
	var arte: String = d[0]
	if not Sprites.has_art(arte):
		return
	var n: int = d[1]
	var q := peca.variacao_de(n)
	if n == QUADROS:
		q = peca.quadro(float(d[2]))
	Sprites.draw_art(canvas, arte, -floorf(Sprites.art_size(arte, n).x * 0.5), 0.0, q, n)


## Armadura: a origem e o meio do pedestal (que nao fica no meio do quadro, por causa da
## alabarda a direita).
func armadura(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	if not Sprites.has_art(ARTE_ARMADURA):
		return
	var tam := Sprites.art_size(ARTE_ARMADURA, QUADROS)
	Sprites.draw_art(canvas, ARTE_ARMADURA, -ARMADURA_MEIO, -tam.y + PecaDecoracao.BASE,
		peca.quadro(FPS_TORRE_VENTO), QUADROS)


## Correntes do teto: (tiles_h - 3) trechos retos e, embaixo, os 3 blocos que balancam.
func correntes(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	if not Sprites.has_art(ARTE_CORRENTES):
		return
	var w := Sprites.art_size(ARTE_CORRENTES, QUADROS).x
	var x := -floorf(w * 0.5)
	var retos := 0
	if Sprites.has_art(ARTE_CORRENTE_ELO):
		retos = maxi(0, peca.tiles_h - CORRENTE_BALANCA)
	for j in retos:
		Sprites.draw_art(canvas, ARTE_CORRENTE_ELO, x, 16.0 * j)
	Sprites.draw_art(canvas, ARTE_CORRENTES, x, 16.0 * retos, peca.quadro(FPS_TORRE_VENTO), QUADROS)


## Teia no canto: linha 0 da tira = canto esquerdo, linha 1 = canto direito (espelhada).
func teia(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	if not Sprites.has_art(ARTE_TEIA):
		return
	var tex := Sprites.art(ARTE_TEIA)
	var fw := tex.get_width() / float(QUADROS)
	var fh := tex.get_height() / 2.0
	var linha := 1 if peca.espelhado else 0
	canvas.draw_texture_rect_region(tex, Rect2(-fw if peca.espelhado else 0.0, 0.0, fw, fh),
		Rect2(peca.quadro(FPS_TORRE_VENTO) * fw, linha * fh, fw, fh))


func estandarte(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	if not Sprites.has_art(ARTE_ESTANDARTE):
		return
	Sprites.draw_art(canvas, ARTE_ESTANDARTE, -8.0, 0.0, peca.quadro(FPS_ESTANDARTE), QUADROS)
