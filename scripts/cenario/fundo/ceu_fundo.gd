class_name CeuFundo
extends RefCounted
## Ceu e nuvens em tiles, parados no nivel. O ceu muda com a FASE (a hora do tema) e as nuvens com o
## CLIMA dela (ListaFases.clima_da_fase): "" tempo aberto, "folhas" vento com muitas nuvens e "chuva"
## um teto carregado, sem sol.

## Altura (linhas acima da base) da passagem entre uma faixa do ceu e a de cima dela.
const PASSAGENS: Array[int] = [13, 9, 7, 4]
const COLUNA_PASSAGEM := 5
const COLUNA_ESTRELAS := 9
const LINHA_DA_NOITE := 4
## Pedacos do atlas das nuvens: grande, media e pequena.
const NUVENS: Array[Rect2i] = [Rect2i(0, 0, 6, 2), Rect2i(6, 0, 4, 2), Rect2i(10, 1, 3, 1)]
const TETO := Rect2i(0, 2, 12, 4)
const TETO_LISO := Rect2i(0, 2, 1, 1)  # tile de uma cor so: fecha tudo acima do teto
const TETO_ALTURA := 12  # linha de baixo do teto de chuva
const NUVEM_DESDE := 8  # mais baixo que isto ela ficaria atras dos montes
## Uma nuvem no maximo por espaco deste tamanho (colunas, linhas).
const ESPACO := Vector2i(9, 3)
const CHUVOSOS: Array[String] = ["chuva", "temporal"]
const CHANCE_POR_CLIMA := {"": 45, "folhas": 80}  # de cada 100 espacos
const ASTRO_LUGAR := Vector2i(5, 11)  # coluna, linhas acima da base
const ASTRO_A_CADA := 120  # colunas: nunca dois na mesma tela


## faixa = colunas [de, ate); alto = linhas acima da base ate o teto da sala. Devolve as camadas, do
## fundo para a frente.
static func montar(tema: Dictionary, clima: String, faixa: Vector2i, alto: int) -> Array[CamadaFundo]:
	var camadas: Array[CamadaFundo] = [_ceu(tema["ceu"], faixa, alto)]
	if not String(tema["astro"]).is_empty() and not CHUVOSOS.has(clima):
		camadas.append(_astro(tema["astro"], tema.get("astro_lugar", ASTRO_LUGAR), faixa))
	var nuvens := CamadaFundo.new("Nuvens", "nuvens", tema["nuvem"])
	if CHUVOSOS.has(clima):
		_teto_de_chuva(nuvens, faixa, alto)
	else:
		_nuvens_soltas(nuvens, CHANCE_POR_CLIMA.get(clima, CHANCE_POR_CLIMA[""]), faixa, alto)
	camadas.append(nuvens)
	return camadas


static func _ceu(linha_do_atlas: int, faixa: Vector2i, alto: int) -> CamadaFundo:
	var camada := CamadaFundo.new("Ceu", "ceu")
	for altura in range(1, alto + 1):
		var coluna_do_atlas := _tile_da_altura(altura)
		for x in range(faixa.x, faixa.y):
			var tile := coluna_do_atlas
			if tile == 0 and linha_do_atlas == LINHA_DA_NOITE and _sorteio(x, altura, 3) < 18:
				tile = COLUNA_ESTRELAS + _sorteio(x, altura, 4) % 3
			camada.set_cell(Vector2i(x, -altura), CamadaFundo.FONTE, Vector2i(tile, linha_do_atlas))
	return camada


## Coluna do atlas: 0..4 faixas lisas (0 = a de cima), 5..8 passagens.
static func _tile_da_altura(altura: int) -> int:
	for i in PASSAGENS.size():
		if altura > PASSAGENS[i]:
			return i
		if altura == PASSAGENS[i]:
			return COLUNA_PASSAGEM + i
	return PASSAGENS.size()


static func _astro(nome: String, lugar: Vector2i, faixa: Vector2i) -> CamadaFundo:
	var camada := CamadaFundo.new("Astro", nome)
	for coluna in range(lugar.x, faixa.y, ASTRO_A_CADA):
		if coluna >= faixa.x:
			camada.set_cell(Vector2i(coluna, -lugar.y), CamadaFundo.FONTE, Vector2i.ZERO)
	return camada


static func _nuvens_soltas(camada: CamadaFundo, chance: int, faixa: Vector2i, alto: int) -> void:
	for altura in range(NUVEM_DESDE, alto, ESPACO.y):
		for coluna in range(faixa.x, faixa.y, ESPACO.x):
			if _sorteio(coluna, altura, 0) >= chance:
				continue
			var nuvem: Rect2i = NUVENS[_sorteio(coluna, altura, 1) % NUVENS.size()]
			var folga := ESPACO.x - nuvem.size.x
			var canto := Vector2i(coluna + _sorteio(coluna, altura, 2) % (folga + 1), -altura - nuvem.size.y + 1)
			camada.carimbar(canto, nuvem, faixa)


## Nuvens carregadas lado a lado e, acima delas, tudo fechado.
static func _teto_de_chuva(camada: CamadaFundo, faixa: Vector2i, alto: int) -> void:
	for coluna in range(faixa.x, faixa.y, TETO.size.x):
		camada.carimbar(Vector2i(coluna, -TETO_ALTURA - TETO.size.y + 1), TETO, faixa)
	for coluna in range(faixa.x, faixa.y):
		for altura in range(TETO_ALTURA + TETO.size.y, alto + 1):
			camada.carimbar(Vector2i(coluna, -altura), TETO_LISO, faixa)


## 0..99, sempre igual para a mesma celula (o ceu de cada fase nao muda de uma vez para a outra).
static func _sorteio(x: int, y: int, sal: int) -> int:
	return absi(hash(Vector3i(x, y, sal))) % 100
