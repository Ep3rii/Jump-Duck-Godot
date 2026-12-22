class_name TorreFundo
extends RefCounted
## A torre por dentro em tiles: parede do andar, friso dourado (trono), janelas, estandartes e colunas.
## As linhas contam do topo da sala (a camada fica em y 0).

const PAREDE := 4  # tiles do bloco que emenda nos quatro lados
const COLUNA := Vector2i(2, 4)
const COLUNA_A_CADA := 14
const COLUNA_PRIMEIRA := 6
const JANELA := Vector2i(3, 4)
const ESTANDARTE := Vector2i(2, 3)
## Do ponto do LugaresTorre ate o canto da peca: a janela mede pelo centro do vidro e o estandarte pelo
## meio de cima.
const CENTRO_DA_JANELA := Vector2(24, 32)
const MEIO_DO_ESTANDARTE := Vector2(16, 0)


## faixa = colunas [de, ate); linhas = altura da sala em tiles.
static func parede(tema: Dictionary, faixa: Vector2i, linhas: int) -> Array[CamadaFundo]:
	var camadas: Array[CamadaFundo] = [CamadaFundo.new("Parede", tema["parede"])]
	for x in range(faixa.x, faixa.y):
		for y in range(-PAREDE, linhas + PAREDE):
			camadas[0].set_cell(Vector2i(x, y), CamadaFundo.FONTE, Vector2i(posmod(x, PAREDE), posmod(y, PAREDE)))
	if tema.get("dourado", false):
		var friso := CamadaFundo.new("Friso", "friso")
		for y in range(0, linhas, int(LugaresTorre.CELULA.y / 16.0)):
			for x in range(faixa.x, faixa.y):
				friso.set_cell(Vector2i(x, y), CamadaFundo.FONTE, Vector2i.ZERO)
		camadas.append(friso)
	return camadas


## Janelas e estandartes nos lugares livres, e as colunas na frente deles.
static func enfeites(tema: Dictionary, janelas: Array[Vector2], estandartes: Array[Vector2], faixa: Vector2i,
		linhas: int) -> Array[CamadaFundo]:
	var vidros := CamadaFundo.new("Janelas", "janelas")
	for centro in janelas:
		vidros.carimbar(_celula(centro - CENTRO_DA_JANELA), Rect2i(Vector2i(int(tema["janela"]) * JANELA.x, 0), JANELA), faixa)
	var panos := CamadaFundo.new("Estandartes", "bandeira")
	for topo in estandartes:
		panos.set_cell(_celula(topo - MEIO_DO_ESTANDARTE), CamadaFundo.FONTE, Vector2i.ZERO)
	var colunas := CamadaFundo.new("Colunas", "coluna")
	for x in range(COLUNA_PRIMEIRA, faixa.y, COLUNA_A_CADA):
		for y in range(-COLUNA.y, linhas + COLUNA.y, COLUNA.y):
			colunas.carimbar(Vector2i(x, y), Rect2i(Vector2i.ZERO, COLUNA), faixa)
	return [vidros, panos, colunas]


## O retangulo (px do mundo) passa por alguma coluna? O que estivesse ali ficaria cortado por ela.
static func bate_em_coluna(ret: Rect2) -> bool:
	var passo := COLUNA_A_CADA * 16.0
	var inicio := COLUNA_PRIMEIRA * 16.0
	var proxima := inicio + maxf(0.0, floorf((ret.end.x - 1.0 - inicio) / passo)) * passo
	return ret.end.x > inicio and ret.position.x < proxima + COLUNA.x * 16.0


static func _celula(canto: Vector2) -> Vector2i:
	return Vector2i((canto / 16.0).floor())
