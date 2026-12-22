@tool
class_name ArvoreOca
extends Node2D
## Tronco oco por onde se sai da toca das raposas (O Caminho, fase 2): o oco atras do pato e a casca por
## cima das paredes de terra. So desenho; quem segura o pato sao o terreno e as prateleiras (Passarela).
## A casca da esquerda comeca acima dos corredores da toca e a da direita acaba na saida, no alto.
## Origem no canto inferior esquerdo do oco. Arte: arvore_oca.png (revisao_56_caminho.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const BLOCO := 16.0
const PECAS := 5
enum Peca { OCO, OCO_COM_NO, ESQUERDA, DIREITA, BORDA }
const NO_A_CADA := 7  # celulas entre um no da madeira e outro
const Z_DO_OCO := -970  # atras da decoracao (-900) e na frente do fundo da toca (-985)
const Z_DA_CASCA := -795  # na frente do terreno (-800)

@export_range(1, 30) var tiles_w := 8
@export_range(1, 40) var tiles_h := 16
## Blocos, a partir da base, em que a casca da esquerda comeca.
@export_range(0, 40) var casca_esquerda_desde := 9
## Blocos, a partir da base, em que fica a saida da direita (2 de altura, sem casca).
@export_range(0, 40) var saida_em := 11


func _ready() -> void:
	add_to_group("comodo_fechado")
	z_as_relative = false
	z_index = Z_DO_OCO
	var casca := Node2D.new()
	casca.name = "Casca"
	casca.z_as_relative = false
	casca.z_index = Z_DA_CASCA
	casca.draw.connect(_desenhar_casca.bind(casca))
	add_child(casca)


## O oco no mundo: os bichinhos do ar livre nao entram (LeituraChaoAmbiente).
func caixa_do_comodo() -> Rect2:
	var tamanho := Vector2(tiles_w, tiles_h) * BLOCO
	return Rect2(global_position - Vector2(0.0, tamanho.y), tamanho)


func _draw() -> void:
	for linha in tiles_h:
		for coluna in tiles_w:
			var com_no := (coluna * 3 + linha * 5) % NO_A_CADA == 0
			_peca(self, coluna, linha, Peca.OCO_COM_NO if com_no else Peca.OCO)
	for coluna in tiles_w:
		_peca(self, coluna, tiles_h, Peca.BORDA)


func _desenhar_casca(casca: Node2D) -> void:
	for linha in range(casca_esquerda_desde, tiles_h):
		_peca(casca, -1, linha, Peca.ESQUERDA)
	for linha in tiles_h:
		if linha < saida_em or linha >= saida_em + 2:
			_peca(casca, tiles_w, linha, Peca.DIREITA)


func _peca(onde: Node2D, coluna: int, linha: int, peca: Peca) -> void:
	Sprites.draw_art(onde, "arvore_oca", coluna * BLOCO, -(linha + 1) * BLOCO, peca, PECAS)
