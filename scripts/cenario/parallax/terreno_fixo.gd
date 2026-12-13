extends RefCounted
## O que fica parado no plano do jogo, visto pelo fundo: solidos fixos (tiles, blocos, portas),
## placas de pressao, enfeites da torre e a superficie dos lagos. O celeiro de fundo e os enfeites
## da parede da torre escolhem o lugar deles por aqui (nada atras de plataforma, nada boiando).

const Solids := preload("res://scripts/nucleo/solids.gd")

## () -> SceneTree: a arvore da cena, ou null enquanto o parallax esta fora dela (o terreno so
## existe depois que a fase carrega).
var _arvore_da_cena: Callable
## [solidos parados, tiles, placas de pressao, enfeites da torre] ([] = ainda nao lido).
var _solidos: Array = []
## Coluna x do mundo -> topo do chao firme (INF = buraco).
var _chao_cache: Dictionary = {}
## O bate() roda centenas de vezes por quadro ao espalhar enfeites: os solidos ainda vivos sao
## filtrados uma vez por quadro (ou quando a lista de origem muda) e reaproveitados.
var _validos: Array = []
var _validos_quadro := -1
var _validos_de: Array = []


func _init(arvore_da_cena: Callable) -> void:
	_arvore_da_cena = arvore_da_cena


## Solidos parados da fase (tiles, blocos, portas), as placas de pressao e os enfeites da torre
## (grupo enfeite_torre, decoracao.gd). Caixas e plataformas moveis ficam de fora: mudam de lugar.
func solidos_fixos() -> Array:
	if not _solidos.is_empty() and not _solidos[1].is_empty():
		return _solidos
	var arvore: SceneTree = _arvore_da_cena.call()
	if arvore != null:
		_solidos = _ler_solidos(arvore)
	return _solidos


## true quando os tiles da fase ja existem (antes disso nada do que se mede aqui vale).
func tem_tiles() -> bool:
	return not solidos_fixos().is_empty() and not _solidos[1].is_empty()


static func _ler_solidos(arvore: SceneTree) -> Array:
	var parados := []
	for n in arvore.get_nodes_in_group("solid"):
		var movel: bool = (n.is_in_group("caixa") or n.is_in_group("plataforma")
			or n.is_in_group("plataforma_cai"))
		if not movel:
			parados.append(n)
	return [parados, arvore.get_nodes_in_group("solid_tiles"),
		arvore.get_nodes_in_group("placa"), arvore.get_nodes_in_group("enfeite_torre")]


func _solidos_validos(origem: Array) -> Array:
	var quadro := Engine.get_process_frames()
	if quadro != _validos_quadro or not is_same(origem, _validos_de):
		_validos = origem.filter(func(n): return is_instance_valid(n) and not n.is_queued_for_deletion())
		_validos_quadro = quadro
		_validos_de = origem
	return _validos


## O retangulo (no mundo) bate em algo parado da fase?
func bate(ret: Rect2) -> bool:
	var snap := solidos_fixos()
	if snap.is_empty():
		return false
	var nos := _solidos_validos(snap[0])
	if Solids.hits([nos, snap[1]], ret):
		return true
	for placa in snap[2]:
		if _bate_na_placa(placa, ret):
			return true
	# enfeites da torre e tochas (decoracao.gd caixa_enfeite): janela e estandarte do fundo nao
	# ficam atras de tapecaria, armadura, estante... (nada sobreposto na parede)
	for enfeite in snap[3]:
		if is_instance_valid(enfeite) and ret.intersects((enfeite as Node2D).call("caixa_enfeite").grow(2.0)):
			return true
	return false


static func _bate_na_placa(placa: Variant, ret: Rect2) -> bool:
	if not is_instance_valid(placa):
		return false
	var tw: int = placa.get("tiles_w") if placa.get("tiles_w") != null else 1
	var topo := Rect2(placa.global_position.x, placa.global_position.y - 16.0, 16.0 * tw, 16.0)
	return ret.intersects(topo)


## Topo do chao firme na coluna x do mundo: o solido que vem de baixo da sala sem buraco (as
## plataformas soltas no ar nao contam); um lago conta pela superficie (o fundo dele e opaco,
## na frente do parallax). INF = buraco (o pe do celeiro apareceria).
func chao_em(x: float, altura_sala: float) -> float:
	var chave := int(x)
	if _chao_cache.has(chave):
		return _chao_cache[chave]
	var topo := INF
	var y := altura_sala - 8.0
	while y > 0.0 and bate(Rect2(x, y, 1.0, 1.0)):
		topo = floorf(y / 16.0) * 16.0
		y -= 16.0
	var arvore: SceneTree = _arvore_da_cena.call()
	if arvore != null:
		for agua in arvore.get_nodes_in_group("agua"):
			topo = minf(topo, _superficie_da_agua(agua, x))
	_chao_cache[chave] = topo
	return topo


## Superficie do lago na coluna x (INF fora dele ou se o no nao for um lago de tiles).
static func _superficie_da_agua(agua: Node, x: float) -> float:
	if not (agua is Node2D and agua.get("tiles_w") != null):
		return INF
	var p: Vector2 = (agua as Node2D).global_position
	if x < p.x or x >= p.x + 16.0 * float(agua.tiles_w):
		return INF
	return p.y - 16.0 * float(agua.tiles_h) + 4.0
