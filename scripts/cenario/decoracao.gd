@tool
extends Node2D
## Decoracao de cenario. Moinho, celeiro, cerca, arvores e arbusto usam a arte de
## assets/sprites/arte/cenario/ (tools/arte/cenario.py; copa, arbusto, pas, moinho, celeiro,
## plantacoes, espantalho e trono revistos em tools/arte/revisao_04_decoracao.py), na ESCALA DO
## PATO: o pato e pequeno e o cenario e grande. Placa de saida, junco e pilar usam objetos.py e
## o tileset de pedra. Tudo que mexe troca de QUADRO PINTADO (16 desenhos), nunca desloca nem
## escala por codigo: a copa da arvore grande e o arbusto tem 16 quadros de vento (se o PNG for
## o antigo, de 1 quadro, ele aparece parado).
## Nao colide com nada. Origem = base, no chao (centro para moinho/celeiro/arvore/arbusto,
## canto esquerdo para a cerca). Nao use 'scale': a arte so fica nitida no tamanho dela.
## Tocha (tools/arte/revisao_15_tochas.py): presa na parede da torre; a origem e o ponto de
## fixacao (o meio da placa de ferro), a chama fica 9 px acima. Acende o escuro da torre (grupo
## "luz", luzes() lida por luz.gd), como as tochas antigas do parallax.
## BREJO (tools/arte/revisao_22_brejo_mangue.py e revisao_23_brejo_decoracao.py), tipos 17..23:
## - Arvore morta: origem no pe (meio da base); barba-de-velho balancando (16 quadros).
## - Mangue: enfeite (nao colide) com as raizes na agua; origem no meio da base na LINHA D'AGUA
##   (ou no chao), tiles_h = blocos de tronco acima das raizes, com a copa por cima. Para o
##   obstaculo solido de nadar por baixo use scripts/objetos/raizes_mangue.gd (cena raizes_mangue.tscn).
## - Taboa: moita de taboa (16 quadros de vento); origem no pe (meio).
## - Cogumelos: grupinho no chao (3 desenhos, escolhido pela posicao); origem no pe (meio).
## - Toco: toco cortado com musgo (2 desenhos, pela posicao); origem no pe (meio).
## - Vitoria-regia: folha boiando com flor; origem no meio da folha NA SUPERFICIE da agua
##   (o y da superficie = y do no Agua - 16 * tiles_h).
## - Nevoa: faixa de nevoa em quadriculado (fundo/nevoa.png, sem alfa) com tiles_w blocos de
##   largura, rolando devagar; origem no canto esquerdo do MEIO da faixa (16 px de altura). Fica
##   na frente do cenario (z_index 0 da decoracao): ponha atras do pato com z_index no no.
## TORRE (tools/arte/revisao_34_torre_decor.py), tipos 24..36, para encher as paredes da torre.
## CHAO = origem no meio da base; PAREDE/TETO = origem no meio da borda de cima (onde a peca fica
## presa); 'variacao' escolhe o desenho das pecas com mais de um (-1 = pela posicao):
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

@export_enum("Moinho", "Celeiro", "Cerca", "Árvore", "Arbusto", "Placa de saída", "Junco", "Pilar de pedra", "Árvore jovem", "Milho", "Repolho", "Cenoura", "Espantalho", "Trono", "Estandarte", "Tapete", "Tocha", "Árvore morta", "Mangue", "Taboa", "Cogumelos", "Toco", "Vitória-régia", "Névoa", "Estante", "Barril", "Pilha de barris", "Armadura", "Correntes", "Tapeçaria", "Caixotes", "Retrato do Rei", "Janela com grade", "Teia", "Velas", "Candelabro", "Escudo") var tipo := 0:
	set(v):
		tipo = v
		queue_redraw()
## Largura da cerca / do pilar / do tapete em tiles de 16 px.
@export var tiles_w := 3:
	set(v):
		tiles_w = v
		queue_redraw()
## Altura do pilar de pedra em tiles (o pilar cobre por cima um paredao de terra do mapa).
@export var tiles_h := 4:
	set(v):
		tiles_h = v
		queue_redraw()

## Desenho das pecas com mais de um (estante, barril, caixotes, escudo, cogumelos, toco):
## -1 = escolhido pela posicao; 0.. = aquele desenho.
@export var variacao := -1:
	set(v):
		variacao = v
		queue_redraw()
## Teia: true = canto de cima a DIREITA (a teia fica a esquerda da origem).
@export var espelhado := false:
	set(v):
		espelhado = v
		queue_redraw()

const Sprites := preload("res://scripts/nucleo/sprites.gd")

## A ultima linha da arte (contorno de baixo) fica inteira em cima da borda do chao, como o pe
## do pato (arte 1:1: 1 pixel do arquivo = 1 pixel do jogo, sem meio pixel).
const BASE := 0.0
const MOINHO_CUBO_Y := 26.0  # centro das pas, a partir do topo do corpo (px do jogo)
## Comprimento da sombra deitada no chao de cada tipo (0 = sem sombra), em px.
const SOMBRA := {0: 70.0, 1: 120.0, 3: 64.0, 4: 34.0, 8: 40.0, 17: 40.0, 21: 22.0,
	24: 36.0, 25: 16.0, 26: 40.0, 27: 24.0, 30: 34.0, 35: 12.0}

## Ritmo (quadros por segundo) dos loops de cenario: ambientes entre 8 e 16 fps.
const FPS_VENTO := 8.0     # plantacoes, espantalho, copa, arbusto, estandarte, trono, tapete
const FPS_JUNCO := 8.0
const FPS_PAS := 12.0      # pas do moinho (16 quadros = um quarto de volta)
const FPS_TOCHA := 12.0    # chama da tocha (o mesmo ritmo da tocha antiga do parallax)
## Quadros das tiras animadas de cenario.
const QUADROS := 16
## Defasagem do vento por x (cada peca balanca num tempo proprio).
const FASE_X := 0.13
## Largura de 1 quadro do arbusto (a tira nova tem 16 quadros lado a lado).
const ARBUSTO_W := 48.0

var _time := 0.0


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	if tipo in [3, 8]:
		add_to_group("decoracao_arvore")  # ambiente.gd solta folhas delas
	if SOMBRA.has(tipo):
		add_to_group("sombra_cenario")
	if tipo == TOCHA or LUZ_TORRE.has(tipo):
		add_to_group("luz")  # luz.gd abre uma clareira em volta da chama (ou da janela)
	if CAIXA_TORRE.has(tipo) or tipo == TOCHA:
		add_to_group("enfeite_torre")  # parallax.gd tira janela e estandarte do fundo de cima dele


func _process(delta: float) -> void:
	if tipo in [0, 3, 4, 6, 9, 10, 11, 12, 13, 14, 15, TOCHA] or tipo in BREJO_ANIMADOS or tipo in TORRE_ANIMADOS:  # moinho gira; copa, arbusto, junco, plantacoes, enfeites do rei, chama e brejo mexem
		_time += delta
		queue_redraw()


## Quadro (0..15) de um loop de vento a 'fps', com fase diferente para cada objeto.
func _quadro(fps: float) -> int:
	return int(fposmod(_time * fps + position.x * FASE_X, float(QUADROS)))


func _draw() -> void:
	match tipo:
		0:
			_draw_moinho()
		1:
			_draw_celeiro()
		2:
			_draw_cerca()
		3:
			_draw_arvore("cenario/arvore")
		8:
			_draw_arvore("cenario/arvore_jovem")
		4:
			_draw_arbusto()
		5:
			_draw_placa_saida()
		6:
			_draw_junco()
		7:
			_draw_pilar()
		9, 10, 11, 12, 13, 15:
			_draw_plantacao()
		14:
			_draw_estandarte()
		TOCHA:
			_draw_tocha()
		ARVORE_MORTA:
			_draw_pe_no_chao(ARTE_ARVORE_MORTA, QUADROS, _quadro(FPS_VENTO))
		MANGUE:
			_draw_mangue()
		TABOA:
			_draw_pe_no_chao(ARTE_TABOA, QUADROS, _quadro(FPS_JUNCO))
		COGUMELOS:
			_draw_pe_no_chao(ARTE_COGUMELOS, 3, _variacao(3))
		TOCO:
			_draw_pe_no_chao(ARTE_TOCO, 2, _variacao(2))
		VITORIA_REGIA:
			_draw_vitoria_regia()
		NEVOA:
			_draw_nevoa()
		ESTANTE, BARRIL, PILHA_BARRIS, CAIXOTES, VELAS, CANDELABRO:
			_draw_torre_chao()
		ARMADURA:
			_draw_armadura()
		CORRENTES:
			_draw_correntes()
		TAPECARIA, RETRATO, JANELA_GRADE, ESCUDO:
			_draw_torre_parede()
		TEIA:
			_draw_teia()


# ------------------------------------------------------------------------- brejo
const ARVORE_MORTA := 17
const MANGUE := 18
const TABOA := 19
const COGUMELOS := 20
const TOCO := 21
const VITORIA_REGIA := 22
const NEVOA := 23
const BREJO_ANIMADOS := [ARVORE_MORTA, MANGUE, TABOA, VITORIA_REGIA, NEVOA]
const ARTE_ARVORE_MORTA := "cenario/arvore_morta"
const ARTE_TABOA := "cenario/taboa"
const ARTE_COGUMELOS := "cenario/cogumelos"
const ARTE_TOCO := "cenario/toco"
const ARTE_VITORIA := "cenario/vitoria_regia"
const VITORIA_AGUA := 5.0  # linha do quadro que fica na superficie
const ARTE_NEVOA := "fundo/nevoa"
const NEVOA_VENTO := 4.0  # px por segundo
const ARTE_MANGUE_TRONCO := "cenario/mangue_tronco"
const ARTE_MANGUE_BASE := "cenario/mangue_base"
## Copa no alto do tronco (tools/arte/revisao_31_mangue_copa.py, 16 quadros de 80x44): o meio
## da peca (x 40) no meio do tronco e a linha 36 no topo do tronco (as de baixo cobrem o corte).
const ARTE_MANGUE_COPA := "cenario/mangue_copa"
const MANGUE_COPA_MEIO := 40.0
const MANGUE_COPA_TOPO := 36.0
const MANGUE_AGUA := 16.0  # linha d'agua na mangue_base
const FPS_MANGUE := 8.0


## Variacao fixa pela posicao (cogumelos, toco e as pecas da torre), ou a de 'variacao'.
func _variacao(n: int) -> int:
	if variacao >= 0:
		return mini(variacao, n - 1)
	return posmod(int(position.x / 16.0) * 7 + int(position.y / 16.0) * 3, n)


## Peca com o pe no meio da base (origem no chao).
func _draw_pe_no_chao(arte: String, n: int, q: int) -> void:
	if not Sprites.has_art(arte):
		return
	var tam := Sprites.art_size(arte, n)
	Sprites.draw_art(self, arte, -floorf(tam.x * 0.5), -tam.y + BASE, q, n)


func _draw_vitoria_regia() -> void:
	if not Sprites.has_art(ARTE_VITORIA):
		return
	var tam := Sprites.art_size(ARTE_VITORIA, QUADROS)
	Sprites.draw_art(self, ARTE_VITORIA, -floorf(tam.x * 0.5), -VITORIA_AGUA,
		_quadro(FPS_VENTO), QUADROS)


## Mangue de enfeite: base com as raizes (linha d'agua na origem), tiles_h blocos de tronco e a
## copa fechando o alto do tronco.
func _draw_mangue() -> void:
	if not Sprites.has_art(ARTE_MANGUE_BASE) or not Sprites.has_art(ARTE_MANGUE_TRONCO):
		return
	var w := Sprites.art_size(ARTE_MANGUE_TRONCO, 2).x
	var x := -floorf(w * 0.5)
	var topo_base := -MANGUE_AGUA
	for j in tiles_h:
		Sprites.draw_art(self, ARTE_MANGUE_TRONCO, x, topo_base - 16.0 * (j + 1), j % 2, 2)
	Sprites.draw_art(self, ARTE_MANGUE_BASE, x, topo_base, _quadro(FPS_MANGUE), QUADROS)
	if Sprites.has_art(ARTE_MANGUE_COPA):
		Sprites.draw_art(self, ARTE_MANGUE_COPA, -MANGUE_COPA_MEIO,
			topo_base - 16.0 * tiles_h - MANGUE_COPA_TOPO, _quadro(FPS_MANGUE), QUADROS)


## Nevoa em quadriculado rolando com o vento (a faixa de 128 px emenda dos lados), recortada
## na largura tiles_w * 16.
func _draw_nevoa() -> void:
	if not Sprites.has_art(ARTE_NEVOA):
		return
	var tex := Sprites.art(ARTE_NEVOA)
	var tw := float(tex.get_width())
	var th := float(tex.get_height())
	var largura := 16.0 * maxi(1, tiles_w)
	var desl := floorf(fposmod(_time * NEVOA_VENTO + position.x * FASE_X, tw))
	var x := 0.0
	while x < largura:
		var sx := fposmod(desl + x, tw)
		var w := minf(tw - sx, largura - x)
		draw_texture_rect_region(tex, Rect2(x, -floorf(th * 0.5), w, th), Rect2(sx, 0.0, w, th))
		x += w


## Plantacoes e espantalho da fazenda (tools/arte/fazenda.py): 16 quadros de vento, centradas
## na origem, com o pe na borda do chao. Cada peca balanca num tempo proprio.
const PLANTACOES := {9: "cenario/plantacao_milho", 10: "cenario/plantacao_repolho",
	11: "cenario/plantacao_cenoura", 12: "cenario/espantalho",
	13: "cenario/trono", 15: "cenario/tapete"}  # torre do rei (tools/arte/torre_rei.py)


func _draw_plantacao() -> void:
	var arte: String = PLANTACOES[tipo]
	if not Sprites.has_art(arte):
		return
	var tam := Sprites.art_size(arte, QUADROS)
	var q := _quadro(FPS_VENTO)
	for i in maxi(1, tiles_w if tipo in [9, 10, 11, 15] else 1):
		var x := -floorf(tam.x * 0.5) + i * tam.x
		Sprites.draw_art(self, arte, x, -tam.y + BASE, (q + (0 if tipo == 15 else i * 5)) % QUADROS, QUADROS)


## Estandarte do rei: pende da parede; a origem e o ponto de cima (onde ele fica preso).
func _draw_estandarte() -> void:
	if not Sprites.has_art("cenario/estandarte"):
		return
	Sprites.draw_art(self, "cenario/estandarte", -8.0, 0.0, _quadro(FPS_VENTO), QUADROS)


## Tocha de parede (cenario/tocha_parede.png: 16 quadros de 8x16). A origem e o ponto de
## fixacao na parede, o pixel (4, 13) do quadro; ferro e cabo ficam parados, so a chama muda.
const TOCHA := 16
const TOCHA_ARTE := "cenario/tocha_parede"
const TOCHA_FIXACAO := Vector2(4.0, 13.0)
## Chama em relacao a origem (onde a luz nasce) e a luz dela, iguais as da tocha antiga.
const TOCHA_CHAMA := Vector2(0.0, -9.0)
const TOCHA_RAIO := 60.0
const TOCHA_PISCA := 3.0      # px a mais no raio quando a chama sobe
const TOCHA_PISCA_S := 0.17   # cada passo do piscar (s)
const LUZ_TOCHA := Color(1.0, 0.86, 0.6)


func _draw_tocha() -> void:
	if not Sprites.has_art(TOCHA_ARTE):
		return
	var q := int(fposmod(_time * FPS_TOCHA + position.x * 0.37, float(QUADROS)))
	Sprites.draw_art(self, TOCHA_ARTE, -TOCHA_FIXACAO.x, -TOCHA_FIXACAO.y, q, QUADROS)


## Luz da tocha (e das velas, do candelabro e da janela da torre, LUZ_TORRE) para luz.gd:
## [posicao (mundo), raio, cor, forca, true]. O ultimo campo marca
## luz da parede (como as tochas e janelas do parallax): as pedras que caem nao se deixam
## clarear por ela (plataforma_cai.gd). Outros tipos nao entram no grupo "luz".
func luzes() -> Array:
	if not is_visible_in_tree():
		return []
	if LUZ_TORRE.has(tipo):
		var l: Array = LUZ_TORRE[tipo]
		var lp: Vector2 = global_position + (l[0] as Vector2)
		var tremor := 0.0
		if tipo != JANELA_GRADE and int(_time / TOCHA_PISCA_S + lp.x) % 3 == 0:
			tremor = 2.0
		return [[lp, float(l[1]) + tremor, l[2], float(l[3]), true]]
	if tipo != TOCHA:
		return []
	var p := global_position + TOCHA_CHAMA
	var pisca := TOCHA_PISCA if int(_time / TOCHA_PISCA_S + p.x) % 3 == 0 else 0.0
	return [[p, TOCHA_RAIO + pisca, LUZ_TOCHA, 1.0, true]]


# ------------------------------------------------------------------------- torre
const ESTANTE := 24
const BARRIL := 25
const PILHA_BARRIS := 26
const ARMADURA := 27
const CORRENTES := 28
const TAPECARIA := 29
const CAIXOTES := 30
const RETRATO := 31
const JANELA_GRADE := 32
const TEIA := 33
const VELAS := 34
const CANDELABRO := 35
const ESCUDO := 36
const TORRE_ANIMADOS := [ARMADURA, CORRENTES, TAPECARIA, JANELA_GRADE, TEIA, VELAS, CANDELABRO]
## Pecas de chao: arte e quantos quadros a tira tem (animada = 16; parada = os desenhos).
const TORRE_CHAO := {ESTANTE: ["cenario/estante", 2], BARRIL: ["cenario/barril", 2],
	PILHA_BARRIS: ["cenario/barris_pilha", 1], CAIXOTES: ["cenario/caixotes", 2],
	VELAS: ["cenario/velas", 16], CANDELABRO: ["cenario/candelabro", 16]}
## Pecas de parede (origem no meio da borda de cima): arte, quadros e fps (0 = parada).
const TORRE_PAREDE := {TAPECARIA: ["cenario/tapecaria", 16, 6.0],
	RETRATO: ["cenario/retrato_rei", 1, 0.0], JANELA_GRADE: ["cenario/janela_grade", 16, 4.0],
	ESCUDO: ["cenario/escudo", 3, 0.0]}
const ARTE_ARMADURA := "cenario/armadura"
const ARMADURA_MEIO := 12.0  # x do meio do pedestal no quadro de 30 px
const ARTE_CORRENTES := "cenario/correntes"
const ARTE_CORRENTE_ELO := "cenario/corrente_elo"
const ARTE_TEIA := "cenario/teia"
const FPS_TORRE_VENTO := 6.0  # pluma, flamula, tapecaria, correntes e teia: vento calmo
const FPS_VELA := 12.0
## Luz das velas, do candelabro e da janela: [desvio da origem, raio, cor, forca].
const LUZ_TORRE := {
	VELAS: [Vector2(-1.0, -12.0), 34.0, Color(1.0, 0.86, 0.6), 0.85],
	CANDELABRO: [Vector2(0.0, -37.0), 48.0, Color(1.0, 0.86, 0.6), 0.9],
	JANELA_GRADE: [Vector2(0.0, 16.0), 40.0, Color(0.7, 0.8, 1.0), 0.6],
}


## Caixa ocupada (x0, y0, x1, y1) de cada peca da torre em volta da origem (a mesma de
## DECOR_TORRE em tools/fases/gerar.py). As correntes e a teia ficam de fora (finas, no teto).
const CAIXA_TORRE := {ESTANTE: Rect2(-16, -48, 32, 48), BARRIL: Rect2(-8, -18, 16, 18),
	PILHA_BARRIS: Rect2(-20, -32, 40, 32), ARMADURA: Rect2(-12, -46, 30, 46),
	CAIXOTES: Rect2(-16, -32, 32, 32), VELAS: Rect2(-8, -16, 16, 16),
	CANDELABRO: Rect2(-9, -40, 18, 40), TAPECARIA: Rect2(-12, 0, 24, 56),
	RETRATO: Rect2(-12, 0, 24, 30), JANELA_GRADE: Rect2(-12, 0, 24, 32),
	ESCUDO: Rect2(-14, 0, 28, 28)}
const CAIXA_TOCHA := Rect2(-6, -16, 12, 20)


## Retangulo no mundo que a peca da torre (ou a tocha) ocupa na parede; vazio nas outras.
## parallax.gd nao poe janela nem estandarte do fundo atras dele (nada sobreposto).
func caixa_enfeite() -> Rect2:
	var r: Rect2 = CAIXA_TOCHA if tipo == TOCHA else CAIXA_TORRE.get(tipo, Rect2())
	if r.size == Vector2.ZERO:
		return r
	return Rect2(global_position + r.position, r.size)


## Velas e candelabro tremem no ritmo da tocha; as paradas usam o desenho da posicao.
func _draw_torre_chao() -> void:
	var d: Array = TORRE_CHAO[tipo]
	var n: int = d[1]
	var q := _variacao(n)
	if n == QUADROS:
		q = int(fposmod(_time * FPS_VELA + position.x * 0.37, float(QUADROS)))
	_draw_pe_no_chao(d[0], n, q)


## Armadura: a origem e o meio do pedestal (que nao fica no meio do quadro, por causa da
## alabarda a direita).
func _draw_armadura() -> void:
	if not Sprites.has_art(ARTE_ARMADURA):
		return
	var tam := Sprites.art_size(ARTE_ARMADURA, QUADROS)
	Sprites.draw_art(self, ARTE_ARMADURA, -ARMADURA_MEIO, -tam.y + BASE,
		_quadro(FPS_TORRE_VENTO), QUADROS)


func _draw_torre_parede() -> void:
	var d: Array = TORRE_PAREDE[tipo]
	var arte: String = d[0]
	if not Sprites.has_art(arte):
		return
	var n: int = d[1]
	var q := _variacao(n)
	if n == QUADROS:
		q = _quadro(float(d[2]))
	Sprites.draw_art(self, arte, -floorf(Sprites.art_size(arte, n).x * 0.5), 0.0, q, n)


## Correntes do teto: (tiles_h - 3) trechos retos e, embaixo, os 3 blocos que balancam.
func _draw_correntes() -> void:
	if not Sprites.has_art(ARTE_CORRENTES):
		return
	var w := Sprites.art_size(ARTE_CORRENTES, QUADROS).x
	var x := -floorf(w * 0.5)
	var retos := maxi(0, tiles_h - 3) if Sprites.has_art(ARTE_CORRENTE_ELO) else 0
	for j in retos:
		Sprites.draw_art(self, ARTE_CORRENTE_ELO, x, 16.0 * j)
	Sprites.draw_art(self, ARTE_CORRENTES, x, 16.0 * retos, _quadro(FPS_TORRE_VENTO), QUADROS)


## Teia no canto: linha 0 da tira = canto esquerdo, linha 1 = canto direito (espelhada).
func _draw_teia() -> void:
	if not Sprites.has_art(ARTE_TEIA):
		return
	var tex := Sprites.art(ARTE_TEIA)
	var fw := tex.get_width() / float(QUADROS)
	var fh := tex.get_height() / 2.0
	var linha := 1 if espelhado else 0
	draw_texture_rect_region(tex, Rect2(-fw if espelhado else 0.0, 0.0, fw, fh),
		Rect2(_quadro(FPS_TORRE_VENTO) * fw, linha * fh, fw, fh))


## Faixa de sombra no chao (sombras.gd): comeca embaixo da peca e se estende para a direita,
## porque a luz vem de cima e da esquerda. Rect2(x inicial, y do chao, comprimento, 0).
func sombra_chao() -> Rect2:
	var comp: float = SOMBRA.get(tipo, 0.0)
	return Rect2(global_position.x - comp * 0.3, global_position.y, comp, 0.0)


## Altura da copa (px acima da base): ambiente.gd solta as folhas dali.
func altura_copa() -> float:
	return 78.0 if tipo == 3 else 46.0


func _draw_moinho() -> void:
	var tam := Sprites.art_size("cenario/moinho_corpo")
	var topo := -tam.y + BASE
	Sprites.draw_art(self, "cenario/moinho_corpo", -floorf(tam.x * 0.5), topo)
	# pas: 16 quadros desenhados para um quarto de volta (as 4 pas sao iguais), sem girar pixel
	var quadro := int(fposmod(_time * FPS_PAS, float(QUADROS)))
	var pas := Sprites.art_size("cenario/moinho_pas", QUADROS)
	Sprites.draw_art(self, "cenario/moinho_pas", -floorf(pas.x * 0.5), topo + MOINHO_CUBO_Y - floorf(pas.y * 0.5), quadro, QUADROS)


func _draw_celeiro() -> void:
	var tam := Sprites.art_size("cenario/celeiro")
	Sprites.draw_art(self, "cenario/celeiro", -floorf(tam.x * 0.5), -tam.y + BASE)


## Um mourao por bloco; as pontas fecham as tabuas.
func _draw_cerca() -> void:
	for i in tiles_w:
		var quadro := 1
		if tiles_w > 1 and i == 0:
			quadro = 0
		elif tiles_w > 1 and i == tiles_w - 1:
			quadro = 2
		Sprites.draw_art(self, "cenario/cerca", i * 16.0, -24.0 + BASE, quadro, 3)


## Tronco parado e copa com 16 quadros de vento pintados (tronco e quadro da copa tem o mesmo
## tamanho e o mesmo canto). A copa antiga, de 1 quadro (a arvore jovem), fica parada.
func _draw_arvore(nome: String) -> void:
	var tronco := Sprites.art_size(nome + "_tronco")
	var n := QUADROS if Sprites.art_size(nome + "_copa").x >= tronco.x * QUADROS else 1
	var x := -floorf(tronco.x * 0.5)
	var y := -tronco.y + BASE
	Sprites.draw_art(self, nome + "_tronco", x, y)
	Sprites.draw_art(self, nome + "_copa", x, y, _quadro(FPS_VENTO) if n > 1 else 0, n)


## Arbusto: 16 quadros de vento com a base presa (o PNG antigo, de 1 quadro, fica parado).
func _draw_arbusto() -> void:
	var n := QUADROS if Sprites.art_size("cenario/arbusto").x >= ARBUSTO_W * QUADROS else 1
	var tam := Sprites.art_size("cenario/arbusto", n)
	Sprites.draw_art(self, "cenario/arbusto", -floorf(tam.x * 0.5), -tam.y + BASE,
		_quadro(FPS_VENTO) if n > 1 else 0, n)


func _draw_placa_saida() -> void:
	# seta.png e a tira de 16 quadros de 20x24 da placa de saida (saida.gd), balancando a 8 fps
	Sprites.draw_art(self, "seta", -10.0, -24.0 + BASE, _quadro(8.0), QUADROS)


func _draw_junco() -> void:
	# moita de juncos com taboas, balancando com o vento (junco.png, 16 quadros)
	Sprites.draw_art(self, "junco", -8.0, -28.0 + BASE, _quadro(FPS_JUNCO), QUADROS)


## Pilar de pedra com musgo (cobre os paredoes no meio dos lagos, que no tileset de grama
## pareciam uma coluna de terra). Origem no canto inferior esquerdo.
func _draw_pilar() -> void:
	# pilar de pedra com os blocos do tileset de pedra (topo com laje, miolo em alvenaria)
	var tiles := Sprites.art("tileset_pedra")
	var h := 16.0 * tiles_h
	for j in tiles_h:
		for i in tiles_w:
			var idx := 13
			if tiles_w == 1:
				idx = 25 if j == 0 else 26
			else:
				var lado := 0 if i == 0 else (2 if i == tiles_w - 1 else 1)
				idx = (4 if j == 0 else 12) + lado
			draw_texture_rect_region(tiles, Rect2(i * 16.0, -h + j * 16.0, 16, 16),
				Rect2((idx % 4) * 16.0, (idx / 4) * 16.0, 16, 16))
