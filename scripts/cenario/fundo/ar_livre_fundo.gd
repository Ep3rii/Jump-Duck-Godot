class_name ArLivreFundo
extends RefCounted
## Montes, marco da fase, torre do Rei ao longe, nevoa e colinas de perto, em tiles parados no nivel.

## Tudo que se repete parte da primeira tela, que tem 30 colunas como a pintura do horizonte.
const COMECO_DO_HORIZONTE := 0
const COLUNA_DA_TORRE := 24
const MARCO_A_CADA := 120  # colunas (4 telas): o moinho nao aparece em toda tela
const PERTO_EMBAIXO := -2
const NEVOA_LONGE := -6
const NEVOA_PERTO := -1


## faixa = colunas [de, ate); fundo = linhas abaixo da base ate o fim da sala.
static func montar(tema: Dictionary, faixa: Vector2i, fundo: int) -> Array[CamadaFundo]:
	var tinta: Color = tema["tinta"]
	var camadas: Array[CamadaFundo] = []
	if String(tema["horizonte"]).is_empty():
		camadas.append(_tira("Montanhas", "montanhas", tinta, 0, -4, fundo, faixa))
		camadas.append(_torres(tema, tinta, faixa))
		camadas.append(_tira("ColinasLonge", "colinas_longe", tinta, 0, -4, fundo, faixa))
	else:
		camadas.append(_tira("Horizonte", tema["horizonte"], tinta, COMECO_DO_HORIZONTE, -1, fundo, faixa))
		if not String(tema["marco"]).is_empty():
			camadas.append(_de_vez_em_quando("Marco", tema["marco"], tinta, COMECO_DO_HORIZONTE, -1, faixa))
		if not String(tema["torre"]).is_empty():
			camadas.append(_torres(tema, tinta, faixa))
	var brejo: bool = tema.get("brejo", false)
	if brejo:
		camadas.append(_nevoa("NevoaLonge", tinta, NEVOA_LONGE, faixa))
	if not String(tema["perto"]).is_empty():
		camadas.append(_tira("Perto", tema["perto"], tinta, 0, PERTO_EMBAIXO, fundo, faixa))
	if brejo:
		camadas.append(_nevoa("NevoaPerto", tinta, NEVOA_PERTO, faixa))
	return camadas


static func _tira(nome: String, tiles: String, tinta: Color, comeco: int, embaixo: int, fundo: int,
		faixa: Vector2i) -> CamadaFundo:
	var camada := CamadaFundo.new(nome, tiles, tinta)
	camada.repetir(comeco, embaixo, faixa)
	camada.encher(embaixo + 1, fundo, faixa)
	return camada


static func _nevoa(nome: String, tinta: Color, linha: int, faixa: Vector2i) -> CamadaFundo:
	var camada := CamadaFundo.new(nome, "nevoa", tinta)
	camada.repetir(0, linha, faixa)
	return camada


static func _torres(tema: Dictionary, tinta: Color, faixa: Vector2i) -> CamadaFundo:
	return _de_vez_em_quando("Torre", tema["torre"], tinta, COLUNA_DA_TORRE, -1 - int(tema["torre_sobe"]), faixa)


## A peca inteira na coluna 'primeira' e a cada MARCO_A_CADA colunas, com o pe na linha 'embaixo'.
static func _de_vez_em_quando(nome: String, tiles: String, tinta: Color, primeira: int, embaixo: int,
		faixa: Vector2i) -> CamadaFundo:
	var camada := CamadaFundo.new(nome, tiles, tinta)
	var atlas := camada.tamanho()
	for coluna in range(primeira, faixa.y, MARCO_A_CADA):
		camada.carimbar(Vector2i(coluna, embaixo - atlas.y + 1), Rect2i(Vector2i.ZERO, atlas), faixa)
	return camada
