@tool
class_name Passarela
extends Node2D
## Passarela das palafitas do brejo (fase 3): solida e parada, sobre estacas que descem ate o fundo da
## agua. As estacas sao so desenho: o pato nada entre elas. Estilo "telhado" = palha, o alto de uma
## casa (CasaPalafita sem telhado, em decoracao.gd) em que se pisa. Estilo "aqueduto" (fase 4) = pedra,
## com arcos entre os pilares; use larguras de 4k + 1 blocos para o ultimo arco fechar. Estilo "mesa"
## (fase 6) = a mesa do banquete: tampo com toalha, a toalha pendendo e as pernas.
## Arte: assets/sprites/arte/passarela.png e aqueduto.png (tools/arte/revisao_47_palafitas.py e
## revisao_48_territorio.py), blocos de 16x16 no mesmo arranjo.
## Origem no canto INFERIOR esquerdo do bloco (como plataforma.gd): o topo fica 16 px acima.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const ARTE_DO_ESTILO := {"tabuas": "passarela", "telhado": "passarela", "aqueduto": "aqueduto",
	"mesa": "mesa_banquete"}
const BLOCO := 16.0
const COLUNA_ESQUERDA := 0
const COLUNA_DIREITA := 3
const LINHA_ARCO := 1
const LINHA_ESTACA := 2
const ESTACA_A_CADA := 4  # blocos
## Altura solida: a das tabuas, sem as travessas de baixo (quem nada ou pula por baixo passa rente).
const ESPESSURA := {"tabuas": 8.0, "telhado": 13.0, "aqueduto": 16.0, "mesa": 6.0}
## Onde a estaca fica dentro do bloco: (x, largura).
const ESTACA_NO_BLOCO := {"tabuas": Vector2(5.0, 6.0), "telhado": Vector2(5.0, 6.0), "aqueduto": Vector2(0.0, 16.0),
	"mesa": Vector2(5.0, 6.0)}

@export_range(1, 24) var tiles_w := 4:
	set(v):
		tiles_w = v
		queue_redraw()
## Blocos de estaca abaixo da passarela (0 = sem estaca).
@export_range(0, 24) var estaca_tiles := 4:
	set(v):
		estaca_tiles = v
		queue_redraw()
@export_enum("tabuas", "telhado", "aqueduto", "mesa") var estilo := "tabuas":
	set(v):
		estilo = v
		queue_redraw()


func _ready() -> void:
	if not Engine.is_editor_hint():
		add_to_group("solid")
		add_to_group("estacas")


func get_rect() -> Rect2:
	return Rect2(global_position.x, global_position.y - BLOCO, BLOCO * tiles_w, ESPESSURA[estilo])


## Retangulo de cada estaca no mundo: a agua abre lugar para elas na espuma (AguaFase).
func estacas() -> Array[Rect2]:
	var no_bloco: Vector2 = ESTACA_NO_BLOCO[estilo]
	var retangulos: Array[Rect2] = []
	for coluna in range(tiles_w) if estaca_tiles > 0 else []:
		if _tem_estaca(coluna):
			retangulos.append(Rect2(global_position + Vector2(coluna * BLOCO + no_bloco.x, 0.0),
				Vector2(no_bloco.y, estaca_tiles * BLOCO)))
	return retangulos


## Som do passo do pato em cima (contrato de PassosPato).
func som_do_chao() -> String:
	return "pedra" if estilo == "aqueduto" else "madeira"


func _draw() -> void:
	var folha := Sprites.art(ARTE_DO_ESTILO[estilo])
	for coluna in tiles_w:
		if _tem_estaca(coluna):
			_desenhar_estaca(folha, coluna)
		elif estilo in ["aqueduto", "mesa"]:
			_desenhar_bloco(folha, Vector2i(coluna % ESTACA_A_CADA - 1, LINHA_ARCO), Vector2(coluna, 0))
	var linha := 1 if estilo == "telhado" else 0
	for coluna in tiles_w:
		_desenhar_bloco(folha, Vector2i(_coluna_da_arte(coluna), linha), Vector2(coluna, -1))


func _tem_estaca(coluna: int) -> bool:
	return coluna % ESTACA_A_CADA == 0 or coluna == tiles_w - 1


func _coluna_da_arte(coluna: int) -> int:
	if coluna == 0:
		return COLUNA_ESQUERDA
	if coluna == tiles_w - 1:
		return COLUNA_DIREITA
	return 2 if coluna % 5 == 3 else 1


func _desenhar_estaca(folha: Texture2D, coluna: int) -> void:
	for altura in range(-1, estaca_tiles):
		_desenhar_bloco(folha, Vector2i(1 if (coluna + altura) % 3 == 1 else 0, LINHA_ESTACA), Vector2(coluna, altura))


func _desenhar_bloco(folha: Texture2D, celula: Vector2i, onde: Vector2) -> void:
	draw_texture_rect_region(folha, Rect2(onde * BLOCO, Vector2(BLOCO, BLOCO)),
		Rect2(Vector2(celula) * BLOCO, Vector2(BLOCO, BLOCO)))
