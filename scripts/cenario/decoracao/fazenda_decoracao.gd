@tool
class_name FazendaDecoracao
extends RefCounted
## Decoracao da fazenda e dos lagos (tools/arte/cenario.py, revisao_04_decoracao.py,
## fazenda.py), na ESCALA DO PATO: moinho, celeiro, cerca, arvores, arbusto, plantacoes e
## espantalho (e o trono e o tapete da torre do rei, que sao tiras de vento iguais as plantacoes,
## tools/arte/torre_rei.py), placa de saida, junco e pilar de pedra. Origem = base, no chao
## (centro; canto esquerdo para a cerca e o pilar).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const QUADROS := PecaDecoracao.QUADROS
const BASE := PecaDecoracao.BASE

## Ritmo (quadros por segundo) dos loops: ambientes entre 8 e 16 fps.
const FPS_VENTO := 8.0     # plantacoes, espantalho, copa, arbusto, trono, tapete
const FPS_JUNCO := 8.0
const FPS_PAS := 12.0      # pas do moinho (16 quadros = um quarto de volta)
const FPS_PLACA := 8.0
const MOINHO_CUBO_Y := 26.0  # centro das pas, a partir do topo do corpo (px do jogo)
## Largura de 1 quadro do arbusto (a tira nova tem 16 quadros lado a lado).
const ARBUSTO_W := 48.0
## Plantacoes: 16 quadros de vento, centradas na origem, com o pe na borda do chao.
const PLANTACOES := {
	TipoDecoracao.MILHO: "cenario/plantacao_milho",
	TipoDecoracao.REPOLHO: "cenario/plantacao_repolho",
	TipoDecoracao.CENOURA: "cenario/plantacao_cenoura",
	TipoDecoracao.ESPANTALHO: "cenario/espantalho",
	TipoDecoracao.TRONO: "cenario/trono",
	TipoDecoracao.TAPETE: "cenario/tapete",
}
## Plantacoes que repetem na largura (tiles_w pecas lado a lado).
const PLANTACOES_LARGAS: Array[int] = [TipoDecoracao.MILHO, TipoDecoracao.REPOLHO,
	TipoDecoracao.CENOURA, TipoDecoracao.TAPETE]
## Defasagem do vento entre as pecas de uma plantacao larga (o tapete ondula inteiro junto).
const VENTO_ENTRE_PECAS := 5
## Blocos do tileset de pedra do pilar (linha*4 + coluna).
const PILAR_FINO_TOPO := 25
const PILAR_FINO_MEIO := 26
const PILAR_TOPO := 4
const PILAR_MEIO := 12


func desenhadores() -> Dictionary:
	var tabela := {
		TipoDecoracao.MOINHO: moinho,
		TipoDecoracao.CELEIRO: celeiro,
		TipoDecoracao.CERCA: cerca,
		TipoDecoracao.ARVORE: arvore,
		TipoDecoracao.ARVORE_JOVEM: arvore_jovem,
		TipoDecoracao.ARBUSTO: arbusto,
		TipoDecoracao.PLACA_SAIDA: placa_saida,
		TipoDecoracao.JUNCO: junco,
		TipoDecoracao.PILAR: pilar,
	}
	for tipo: int in PLANTACOES:
		tabela[tipo] = plantacao
	return tabela


func moinho(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	var tam := Sprites.art_size("cenario/moinho_corpo")
	var topo := -tam.y + BASE
	Sprites.draw_art(canvas, "cenario/moinho_corpo", -floorf(tam.x * 0.5), topo)
	# pas: 16 quadros desenhados para um quarto de volta (as 4 pas sao iguais), sem girar pixel
	var quadro := int(fposmod(peca.tempo * FPS_PAS, float(QUADROS)))
	var pas := Sprites.art_size("cenario/moinho_pas", QUADROS)
	Sprites.draw_art(canvas, "cenario/moinho_pas", -floorf(pas.x * 0.5),
		topo + MOINHO_CUBO_Y - floorf(pas.y * 0.5), quadro, QUADROS)


func celeiro(canvas: CanvasItem, _peca: PecaDecoracao) -> void:
	var tam := Sprites.art_size("cenario/celeiro")
	Sprites.draw_art(canvas, "cenario/celeiro", -floorf(tam.x * 0.5), -tam.y + BASE)


## Um mourao por bloco; as pontas fecham as tabuas.
func cerca(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	for i in peca.tiles_w:
		var quadro := 1
		if peca.tiles_w > 1 and i == 0:
			quadro = 0
		elif peca.tiles_w > 1 and i == peca.tiles_w - 1:
			quadro = 2
		Sprites.draw_art(canvas, "cenario/cerca", i * 16.0, -24.0 + BASE, quadro, 3)


func arvore(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	_arvore(canvas, peca, "cenario/arvore")


func arvore_jovem(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	_arvore(canvas, peca, "cenario/arvore_jovem")


## Tronco parado e copa com 16 quadros de vento pintados (tronco e quadro da copa tem o mesmo
## tamanho e o mesmo canto). A copa antiga, de 1 quadro (a arvore jovem), fica parada.
func _arvore(canvas: CanvasItem, peca: PecaDecoracao, nome: String) -> void:
	var tronco := Sprites.art_size(nome + "_tronco")
	var n := QUADROS if Sprites.art_size(nome + "_copa").x >= tronco.x * QUADROS else 1
	var x := -floorf(tronco.x * 0.5)
	var y := -tronco.y + BASE
	Sprites.draw_art(canvas, nome + "_tronco", x, y)
	Sprites.draw_art(canvas, nome + "_copa", x, y, peca.quadro(FPS_VENTO) if n > 1 else 0, n)


## Arbusto: 16 quadros de vento com a base presa (o PNG antigo, de 1 quadro, fica parado).
func arbusto(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	var n := QUADROS if Sprites.art_size("cenario/arbusto").x >= ARBUSTO_W * QUADROS else 1
	var tam := Sprites.art_size("cenario/arbusto", n)
	Sprites.draw_art(canvas, "cenario/arbusto", -floorf(tam.x * 0.5), -tam.y + BASE,
		peca.quadro(FPS_VENTO) if n > 1 else 0, n)


## seta.png e a tira de 16 quadros de 20x24 da placa de saida (saida.gd), balancando.
func placa_saida(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	Sprites.draw_art(canvas, "seta", -10.0, -24.0 + BASE, peca.quadro(FPS_PLACA), QUADROS)


## Moita de juncos com taboas, balancando com o vento (junco.png, 16 quadros).
func junco(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	Sprites.draw_art(canvas, "junco", -8.0, -28.0 + BASE, peca.quadro(FPS_JUNCO), QUADROS)


## Cada peca da plantacao balanca num tempo proprio.
func plantacao(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	var arte: String = PLANTACOES[peca.tipo]
	if not Sprites.has_art(arte):
		return
	var tam := Sprites.art_size(arte, QUADROS)
	var q := peca.quadro(FPS_VENTO)
	var pecas := maxi(1, peca.tiles_w if peca.tipo in PLANTACOES_LARGAS else 1)
	var defasagem := 0 if peca.tipo == TipoDecoracao.TAPETE else VENTO_ENTRE_PECAS
	for i in pecas:
		var x := -floorf(tam.x * 0.5) + i * tam.x
		Sprites.draw_art(canvas, arte, x, -tam.y + BASE, (q + i * defasagem) % QUADROS, QUADROS)


## Pilar de pedra com musgo (cobre os paredoes no meio dos lagos, que no tileset de grama
## pareciam uma coluna de terra), com os blocos do tileset de pedra: topo com laje, miolo em
## alvenaria. Origem no canto inferior esquerdo.
func pilar(canvas: CanvasItem, peca: PecaDecoracao) -> void:
	var tiles := Sprites.art("tileset_pedra")
	var h := 16.0 * peca.tiles_h
	for j in peca.tiles_h:
		for i in peca.tiles_w:
			var idx := _bloco_do_pilar(i, j, peca.tiles_w)
			var origem := Rect2((idx % 4) * 16.0, (idx / 4) * 16.0, 16, 16)
			canvas.draw_texture_rect_region(tiles, Rect2(i * 16.0, -h + j * 16.0, 16, 16), origem)


static func _bloco_do_pilar(i: int, j: int, largura: int) -> int:
	if largura == 1:
		return PILAR_FINO_TOPO if j == 0 else PILAR_FINO_MEIO
	var lado := 0 if i == 0 else (2 if i == largura - 1 else 1)
	return (PILAR_TOPO if j == 0 else PILAR_MEIO) + lado
