class_name DetalhesChaoAmbiente
extends RefCounted
## Detalhes do chao e do teto do Ambiente, escolhidos pela posicao (sempre iguais): tufos de
## grama, florzinhas e pedrinhas (ao ar livre); musgo, entulho, teias de canto e musgo pendurado
## (dentro da torre); no brejo capim ralo, broto de junco, cogumelo, pocinha, raiz e pedra
## molhada, nada de flor de fazenda; na grama umida (transicao) metade fazenda, metade brejo, e
## flor rara.

## Faixas do hash (0..999) de cada detalhe, em ordem: o primeiro limite acima do hash escolhe; acima
## do ultimo, o ponto fica vazio.
const LIMITES_BREJO: Array = [[300, "capim"], [400, "broto"], [450, "cogumelo"], [490, "poca"],
	[520, "raiz"], [545, "pedra_molhada"]]
const LIMITES_TORRE: Array = [[220, "musgo"], [330, "entulho"]]
const LIMITES_FAZENDA: Array = [[380, "tufo"], [500, "flor"], [560, "pedrinha"]]
## Faixa de hash das flores (grama umida: so 1 em 3 fica).
const FLOR_DE := 380
const FLOR_ATE := 500
## Teto da torre: teia num canto de verdade (hash < TEIA_ATE), senao musgo pendurado (< MUSGO_ATE).
const TEIA_ATE := 700
const MUSGO_PENDURADO_ATE := 100

## [posicao, tipo do detalhe (String), semente (int)]; na teia a semente e 1 = canto direito.
var lista: Array[Array] = []


## Alguns detalhes no topo do bloco 'cell' (canto de cima em p), em pontos diferentes do topo.
func adicionar_topo(cell: Vector2i, p: Vector2, chao: TipoAmbiente.Chao, torre: bool) -> void:
	for slot in 2:
		var h := TipoAmbiente.hash_celula(cell, slot)
		var kind := _detalhe_do_topo(h, chao, torre)
		if not kind.is_empty():
			lista.append([Vector2(p.x + 2.0 + slot * 8.0 + (h % 5), p.y), kind, h])


func _detalhe_do_topo(h: int, chao: TipoAmbiente.Chao, torre: bool) -> String:
	if torre:
		return _por_limite(h, LIMITES_TORRE)
	var brejo := chao == TipoAmbiente.Chao.BREJO or (chao == TipoAmbiente.Chao.UMIDA and (h / 7) % 2 == 0)
	if brejo:
		return _por_limite(h, LIMITES_BREJO)
	if chao == TipoAmbiente.Chao.UMIDA and h >= FLOR_DE and h < FLOR_ATE and h % 3 != 0:
		return ""  # grama umida: flor rara
	return _por_limite(h, LIMITES_FAZENDA)


static func _por_limite(h: int, limites: Array) -> String:
	for faixa: Array in limites:
		if h < int(faixa[0]):
			return faixa[1]
	return ""


## Teto da torre: teia so num canto de verdade (parede encostada no bloco de ar embaixo do teto);
## no meio do teto, so musgo pendurado. Roda depois de ler todos os solidos (paredes de outra
## camada). Cada teto e [canto de cima do bloco de ar embaixo do teto, hash].
func adicionar_tetos(tetos: Array, mapa: MapaSolidoAmbiente) -> void:
	for t: Array in tetos:
		var p: Vector2 = t[0]
		var h: int = t[1]
		var meio := p + Vector2(8, 8)
		var esq := mapa.solido(meio + Vector2(-16, 0)) and not mapa.solido(meio)
		var dire := mapa.solido(meio + Vector2(16, 0)) and not mapa.solido(meio)
		if (esq or dire) and h < TEIA_ATE:
			# h par = canto esquerdo, impar = direito (quando so ha um, fica nele)
			var direita := dire and (not esq or h % 2 == 1)
			lista.append([p, "teia", 1 if direita else 0])
		elif h < MUSGO_PENDURADO_ATE:
			lista.append([p, "musgo_pendurado", h])


## Tira os detalhes dos tipos 'kinds' que ficam no topo dos blocos marcados em 'blocos'
## (celula de 16 px -> true).
func remover_nos_blocos(kinds: Array[String], blocos: Dictionary) -> void:
	var fica: Array[Array] = []
	for d in lista:
		var p: Vector2 = d[0]
		# o detalhe fica no topo do bloco (p.y = beira de cima): o bloco e o de baixo
		var bloco := TipoAmbiente.celula_do_ponto(p + Vector2(0.0, 8.0))
		if str(d[1]) in kinds and blocos.has(bloco):
			continue
		fica.append(d)
	lista = fica
