@tool
class_name Decoracao
extends Node2D
## Decoracao de cenario: uma peca por no, escolhida por 'tipo' (numeros em TipoDecoracao). Cada
## familia desenha as suas, com a arte de assets/sprites/arte/ na ESCALA DO PATO (o pato e
## pequeno e o cenario e grande):
## - FazendaDecoracao: moinho, celeiro, cerca, arvores, arbusto, plantacoes, espantalho, trono,
##   tapete, placa de saida, junco e pilar de pedra;
## - BrejoDecoracao: arvore morta, mangue, taboa, cogumelos, toco, vitoria-regia, nevoa,
##   casa de palafita, lampiao, vaga-lumes, ossos e tronco mordido;
## - TorreDecoracao: estante, barris, caixotes, armadura, correntes, tapecaria, retrato, janela,
##   teia, velas, candelabro, escudo e estandarte;
## - TochaDecoracao: tocha de parede e as luzes (grupo "luz", luzes() lida por luz.gd).
## Tudo que mexe troca de QUADRO PINTADO (16 desenhos), nunca desloca nem escala por codigo.
## Nao colide com nada. Origem = base, no chao (centro para moinho/celeiro/arvore/arbusto,
## canto esquerdo para a cerca). Nao use 'scale': a arte so fica nitida no tamanho dela.

@export_enum("Moinho", "Celeiro", "Cerca", "Árvore", "Arbusto", "Placa de saída", "Junco", "Pilar de pedra", "Árvore jovem", "Milho", "Repolho", "Cenoura", "Espantalho", "Trono", "Estandarte", "Tapete", "Tocha", "Árvore morta", "Mangue", "Taboa", "Cogumelos", "Toco", "Vitória-régia", "Névoa", "Estante", "Barril", "Pilha de barris", "Armadura", "Correntes", "Tapeçaria", "Caixotes", "Retrato do Rei", "Janela com grade", "Teia", "Velas", "Candelabro", "Escudo", "Ameia", "Quadros", "Janela quebrada", "Vaso", "Mesa com mapa", "Gaiola", "Casa de palafita", "Lampião", "Vaga-lumes", "Ossos", "Tronco mordido", "Cadeira", "Fonte") var tipo := 0:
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

## Altura da copa (px acima da base) de onde o Ambiente solta as folhas.
const COPA_ARVORE := 78.0
const COPA_ARVORE_JOVEM := 46.0
## A sombra comeca um pouco antes da peca (fracao do comprimento).
const SOMBRA_ANTES := 0.3

## Tipo -> desenhador (canvas, peca), juntado das familias; as familias ficam guardadas aqui
## porque o Callable de um metodo nao segura o objeto vivo.
static var _desenhadores: Dictionary = {}
static var _familias: Array[RefCounted] = []

var _time := 0.0
var _apagada := false
var _peca := PecaDecoracao.new()


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	if tipo in TipoDecoracao.ARVORES:
		add_to_group("decoracao_arvore")  # ambiente.gd solta folhas delas
	if TipoDecoracao.SOMBRA.has(tipo):
		add_to_group("sombra_cenario")
	if TochaDecoracao.ilumina(tipo):
		add_to_group("luz")  # luz.gd abre uma clareira em volta da chama (ou da janela)
	if TorreDecoracao.ocupa_parede(tipo):
		add_to_group("enfeite_torre")  # o fundo nao poe janela nem estandarte atras dele


func _process(delta: float) -> void:
	if tipo in TipoDecoracao.ANIMADOS:
		_time += delta
		queue_redraw()


func _draw() -> void:
	var desenhador: Callable = _tabela_de_desenhos().get(tipo, Callable())
	if desenhador.is_valid():
		desenhador.call(self, _peca_atual())


## Luzes da peca para luz.gd (TochaDecoracao.luzes); escondida, nenhuma.
func luzes() -> Array:
	if not is_visible_in_tree():
		return []
	return TochaDecoracao.luzes(tipo, global_position, _time)


## A agua cobriu a chama (agua_poco.gd): nao acende mais.
func apagar() -> void:
	_apagada = true
	remove_from_group("luz")
	queue_redraw()


## Retangulo no mundo que a peca da torre (ou a tocha) ocupa na parede; vazio nas outras.
## o fundo (LugaresTorre) nao poe janela nem estandarte do fundo atras dele (nada sobreposto).
func caixa_enfeite() -> Rect2:
	var r := TorreDecoracao.caixa_na_parede(tipo)
	if r.size == Vector2.ZERO:
		return r
	return Rect2(global_position + r.position, r.size)


## Faixa de sombra no chao (sombras.gd): comeca embaixo da peca e se estende para a direita,
## porque a luz vem de cima e da esquerda. Rect2(x inicial, y do chao, comprimento, 0).
func sombra_chao() -> Rect2:
	var comp: float = TipoDecoracao.SOMBRA.get(tipo, 0.0)
	return Rect2(global_position.x - comp * SOMBRA_ANTES, global_position.y, comp, 0.0)


func altura_copa() -> float:
	return COPA_ARVORE if tipo == TipoDecoracao.ARVORE else COPA_ARVORE_JOVEM


func _peca_atual() -> PecaDecoracao:
	_peca.tipo = tipo
	_peca.tiles_w = tiles_w
	_peca.tiles_h = tiles_h
	_peca.variacao = variacao
	_peca.espelhado = espelhado
	_peca.posicao = position
	_peca.tempo = _time
	_peca.apagada = _apagada
	return _peca


static func _tabela_de_desenhos() -> Dictionary:
	if not _desenhadores.is_empty():
		return _desenhadores
	var fazenda := FazendaDecoracao.new()
	var brejo := BrejoDecoracao.new()
	var torre := TorreDecoracao.new()
	var tocha := TochaDecoracao.new()
	_familias = [fazenda, brejo, torre, tocha]
	for tabela: Dictionary in [fazenda.desenhadores(), brejo.desenhadores(), torre.desenhadores(),
			tocha.desenhadores()]:
		_desenhadores.merge(tabela)
	return _desenhadores
