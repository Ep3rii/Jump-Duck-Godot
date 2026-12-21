@tool
class_name BrejoDecoracao
extends RefCounted
## Decoracao do brejo (tools/arte/revisao_22_brejo_mangue.py e revisao_23_brejo_decoracao.py):
## - Arvore morta: origem no pe (meio da base); barba-de-velho balancando (16 quadros).
## - Mangue: enfeite (nao colide) com as raizes na agua; origem no meio da base na LINHA D'AGUA
##   (ou no chao), tiles_h = blocos de tronco acima das raizes, com a copa por cima. Para o
##   obstaculo solido de nadar por baixo use scripts/objetos/raizes_mangue.gd.
## - Taboa: moita de taboa (16 quadros de vento); origem no pe (meio).
## - Cogumelos: grupinho no chao (3 desenhos, escolhido pela posicao); origem no pe (meio).
## - Toco: toco cortado com musgo (2 desenhos, pela posicao); origem no pe (meio).
## - Vitoria-regia: folha boiando com flor; origem no meio da folha NA SUPERFICIE da agua.
## - Nevoa: faixa de nevoa em quadriculado (fundo/nevoa.png, sem alfa) com tiles_w blocos de
##   largura, rolando devagar; origem no canto esquerdo do MEIO da faixa (16 px de altura).
## - Casa de palafita: 2 desenhos (0 inteira, 1 so as paredes, para o telhado que e uma Passarela);
##   origem no pe (meio). Lampiao: poste no chao. Vaga-lumes: nuvem parada no ar, origem no meio de
##   baixo; no canal escuro ela marca onde da para respirar. Os dois acendem (TochaDecoracao).
## - Ossos (3 desenhos) e tronco mordido (2, com a marca dos dentes): no chao; origem no pe (meio).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const QUADROS := PecaDecoracao.QUADROS

const FPS_VENTO := 8.0
const FPS_TABOA := 8.0
const FPS_MANGUE := 8.0
const ARTE_ARVORE_MORTA := "cenario/arvore_morta"
const ARTE_TABOA := "cenario/taboa"
const ARTE_COGUMELOS := "cenario/cogumelos"
const DESENHOS_COGUMELOS := 3
const ARTE_TOCO := "cenario/toco"
const DESENHOS_TOCO := 2
const ARTE_VITORIA := "cenario/vitoria_regia"
const VITORIA_AGUA := 5.0  # linha do quadro que fica na superficie
const ARTE_NEVOA := "fundo/nevoa"
const NEVOA_VENTO := 4.0  # px por segundo
const ARTE_CASA := "cenario/casa_palafita"
const DESENHOS_CASA := 2
const ARTE_LAMPIAO := "cenario/lampiao"
const FPS_LAMPIAO := 10.0
const ARTE_VAGALUMES := "cenario/vagalumes"
const FPS_VAGALUMES := 6.0
const ARTE_OSSOS := "cenario/ossos"
const DESENHOS_OSSOS := 3
const ARTE_TRONCO_MORDIDO := "cenario/tronco_mordido"
const DESENHOS_TRONCO_MORDIDO := 2
const ARTE_MANGUE_TRONCO := "cenario/mangue_tronco"
const ARTE_MANGUE_BASE := "cenario/mangue_base"
## Copa no alto do tronco (tools/arte/revisao_31_mangue_copa.py, 16 quadros de 80x44): o meio
## da peca (x 40) no meio do tronco e a linha 36 no topo do tronco (as de baixo cobrem o corte).
const ARTE_MANGUE_COPA := "cenario/mangue_copa"
const MANGUE_COPA_MEIO := 40.0
const MANGUE_COPA_TOPO := 36.0
const MANGUE_AGUA := 16.0  # linha d'agua na mangue_base


func desenhadores() -> Dictionary:
	return {
		TipoDecoracao.ARVORE_MORTA: arvore_morta,
		TipoDecoracao.MANGUE: mangue,
		TipoDecoracao.TABOA: taboa,
		TipoDecoracao.COGUMELOS: cogumelos,
		TipoDecoracao.TOCO: toco,
		TipoDecoracao.VITORIA_REGIA: vitoria_regia,
		TipoDecoracao.NEVOA: nevoa,
		TipoDecoracao.CASA_PALAFITA: casa_palafita,
		TipoDecoracao.LAMPIAO: lampiao,
		TipoDecoracao.VAGALUMES: vagalumes,
		TipoDecoracao.OSSOS: ossos,
		TipoDecoracao.TRONCO_MORDIDO: tronco_mordido,
	}


func arvore_morta(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	PecaDecoracao.desenhar_pe_no_chao(canvas, ARTE_ARVORE_MORTA, QUADROS, peca.quadro(FPS_VENTO))


func taboa(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	PecaDecoracao.desenhar_pe_no_chao(canvas, ARTE_TABOA, QUADROS, peca.quadro(FPS_TABOA))


func cogumelos(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	PecaDecoracao.desenhar_pe_no_chao(canvas, ARTE_COGUMELOS, DESENHOS_COGUMELOS,
		peca.variacao_de(DESENHOS_COGUMELOS))


func toco(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	PecaDecoracao.desenhar_pe_no_chao(canvas, ARTE_TOCO, DESENHOS_TOCO,
		peca.variacao_de(DESENHOS_TOCO))


func casa_palafita(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	PecaDecoracao.desenhar_pe_no_chao(canvas, ARTE_CASA, DESENHOS_CASA, peca.variacao_de(DESENHOS_CASA))


func lampiao(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	PecaDecoracao.desenhar_pe_no_chao(canvas, ARTE_LAMPIAO, QUADROS, peca.quadro_chama(FPS_LAMPIAO))


func vagalumes(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	PecaDecoracao.desenhar_pe_no_chao(canvas, ARTE_VAGALUMES, QUADROS, peca.quadro(FPS_VAGALUMES))


func ossos(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	PecaDecoracao.desenhar_pe_no_chao(canvas, ARTE_OSSOS, DESENHOS_OSSOS, peca.variacao_de(DESENHOS_OSSOS))


func tronco_mordido(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	PecaDecoracao.desenhar_pe_no_chao(canvas, ARTE_TRONCO_MORDIDO, DESENHOS_TRONCO_MORDIDO,
		peca.variacao_de(DESENHOS_TRONCO_MORDIDO))


func vitoria_regia(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	if not Sprites.has_art(ARTE_VITORIA):
		return
	var tam := Sprites.art_size(ARTE_VITORIA, QUADROS)
	Sprites.draw_art(canvas, ARTE_VITORIA, -floorf(tam.x * 0.5), -VITORIA_AGUA,
		peca.quadro(FPS_VENTO), QUADROS)


## Mangue de enfeite: base com as raizes (linha d'agua na origem), tiles_h blocos de tronco e a
## copa fechando o alto do tronco.
func mangue(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	if not Sprites.has_art(ARTE_MANGUE_BASE) or not Sprites.has_art(ARTE_MANGUE_TRONCO):
		return
	var w := Sprites.art_size(ARTE_MANGUE_TRONCO, 2).x
	var x := -floorf(w * 0.5)
	var topo_base := -MANGUE_AGUA
	for j in peca.tiles_h:
		Sprites.draw_art(canvas, ARTE_MANGUE_TRONCO, x, topo_base - 16.0 * (j + 1), j % 2, 2)
	Sprites.draw_art(canvas, ARTE_MANGUE_BASE, x, topo_base, peca.quadro(FPS_MANGUE), QUADROS)
	if Sprites.has_art(ARTE_MANGUE_COPA):
		Sprites.draw_art(canvas, ARTE_MANGUE_COPA, -MANGUE_COPA_MEIO,
			topo_base - 16.0 * peca.tiles_h - MANGUE_COPA_TOPO, peca.quadro(FPS_MANGUE), QUADROS)


## Nevoa em quadriculado rolando com o vento (a faixa de 128 px emenda dos lados), recortada
## na largura tiles_w * 16.
func nevoa(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	if not Sprites.has_art(ARTE_NEVOA):
		return
	var tex := Sprites.art(ARTE_NEVOA)
	var tw := float(tex.get_width())
	var th := float(tex.get_height())
	var largura := 16.0 * maxi(1, peca.tiles_w)
	var desl := floorf(fposmod(peca.tempo * NEVOA_VENTO + peca.posicao.x * PecaDecoracao.FASE_X, tw))
	var x := 0.0
	while x < largura:
		var sx := fposmod(desl + x, tw)
		var w := minf(tw - sx, largura - x)
		canvas.draw_texture_rect_region(tex, Rect2(x, -floorf(th * 0.5), w, th), Rect2(sx, 0.0, w, th))
		x += w
