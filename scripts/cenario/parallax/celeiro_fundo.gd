extends RefCounted
## Celeiro ao fundo (ceu aberto): uma peca so por fase, na camada mais perto da tela, que passa
## uma vez enquanto o pato anda (nao se repete como as tiras de morro). O lugar e escolhido uma
## vez, quando o terreno da fase ja existe: chao firme embaixo, longe da arena do chefe, sem
## itens nem placas na frente.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")
const TerrenoFixo := preload("res://scripts/cenario/parallax/terreno_fixo.gd")

## Arte do celeiro de fundo (tools/arte/cenario.py: menor e um tom mais apagado que o do jogo,
## para ler como "perto, mas atras"). Enquanto ela nao foi gravada, usa o celeiro do jogo.
const CELEIRO_ARTE := "cenario/celeiro_fundo"
const CELEIRO_ARTE_RESERVA := "cenario/celeiro"
## Velocidade da camada do celeiro: entre as colinas de perto (0.45) e o mundo (1.0).
const CELEIRO_FATOR := 1.0  # sem parallax (2026-12-13): preso ao mundo como uma peca do cenario
## Px do pe do celeiro escondidos atras do chao, no ponto mais baixo do chao embaixo dele.
const CELEIRO_AFUNDA := 4.0
## Fracao minima da altura do celeiro que precisa aparecer acima do chao.
const CELEIRO_VISIVEL := 0.55
## Passo da busca do lugar (px de camera) e da leitura do chao (px do mundo).
const CELEIRO_PASSO := 8.0
## As fases da fazenda comecam na beira esquerda; a conta nao usa o pato (ao voltar de um
## checkpoint ele nasce mais adiante, e o celeiro tem de ficar no mesmo lugar).
const CAMERA_INICIAL := 0.0
## Itens, placas de dica, saida e checkpoints pesam muito (se misturam com ele); o moinho e as
## arvores do plano do jogo (tipos da decoracao.gd) pesam menos (escondem o celeiro). Arbusto,
## cerca e junco na frente dele sao naturais.
const GRUPOS_NA_FRENTE: Array[String] = ["item", "dica", "exit", "checkpoint", "chave"]
const PESO_NA_FRENTE := 100.0
const TIPOS_DECORACAO_ALTA := [TipoDecoracao.MOINHO, TipoDecoracao.ARVORE, TipoDecoracao.ARVORE_JOVEM]
const PESO_DECORACAO_ALTA := 30.0
## Tipo "Celeiro" da decoracao.gd: fase com celeiro no plano do jogo nao ganha outro ao fundo.
const TIPO_DECORACAO_CELEIRO := TipoDecoracao.CELEIRO

## () -> SceneTree: a arvore da cena, ou null enquanto o parallax esta fora dela.
var _arvore_da_cena: Callable
var _terreno: TerrenoFixo
## [x da camera com o celeiro no meio da tela, y do pe no mundo]; [] = sem celeiro nesta fase;
## null = ainda nao escolhido (espera o terreno da fase existir).
var _lugar: Variant = null
# Medidas da busca em andamento (valem so dentro de escolher()).
var _tela_largura := 0.0
var _sala_altura := 0.0
var _camera_max := 0.0
var _alcance := 0.0
var _tam := Vector2.ZERO
var _na_frente: Array = []


func _init(arvore_da_cena: Callable, terreno: TerrenoFixo) -> void:
	_arvore_da_cena = arvore_da_cena
	_terreno = terreno


static func arte() -> String:
	return CELEIRO_ARTE if Sprites.has_art(CELEIRO_ARTE) else CELEIRO_ARTE_RESERVA


## X na tela do canto esquerdo do celeiro (inteiro: 1 px do jogo) com a camera em vx.
static func x_na_tela(cam_meio: float, vx: float, vw: float, w: float) -> float:
	return floorf(vw * 0.5 - w * 0.5 + (cam_meio - vx) * CELEIRO_FATOR)


## Camera em que o celeiro aparece (de -> ate): fora dessa faixa ele esta fora da tela.
static func alcance_na_tela(vw: float, w: float) -> float:
	return (vw + w) * 0.5 / CELEIRO_FATOR


## O celeiro centrado na camera 'c' aparece (c - alcance .. c + alcance) com a camera em alguma
## das faixas proibidas? Uma margem de 8 px evita que a borda dele encoste na tela da arena.
static func na_arena(c: float, alcance: float, faixas: Array) -> bool:
	for f: Array in faixas:
		if c - alcance < f[1] + 8.0 and c + alcance > f[0] - 8.0:
			return true
	return false


static func desenhar(v: Vista, lugar: Array, cor: Color) -> void:
	if lugar.is_empty():
		return
	var arte_celeiro := arte()
	var tam := Sprites.art_size(arte_celeiro)
	var x := x_na_tela(lugar[0], v.x, v.largura, tam.x)
	var y: float = lugar[1] - tam.y
	if x >= v.largura or x + tam.x <= 0.0 or y >= v.y + v.altura or lugar[1] <= v.y:
		return
	Sprites.draw_art(v.canvas, arte_celeiro, v.x + x, y, 0, 1, cor)


func escolhido() -> bool:
	return _lugar != null


## Lugar escolhido ([] = nenhum ou ainda nao escolhido).
func lugar() -> Array:
	return _lugar if _lugar != null else []


## Escolhe o lugar. permitido = false (torre por dentro, menu, fora da arvore) fixa "sem celeiro";
## camera_fixa >= 0 usa essa camera em vez de procurar.
func escolher(permitido: bool, tela_largura: float, sala: Vector2, camera_fixa: float) -> void:
	_lugar = _procurar(tela_largura, sala, camera_fixa) if permitido else []


## Faixas [de, ate] do X da camera em que ela esta dentro de uma arena de chefe da fase (grupo
## "arena_chefe", retangulo no mundo): com a arena fechada a camera fica presa ali.
func faixas_proibidas(tela_largura: float) -> Array:
	var faixas := []
	var arvore: SceneTree = _arvore_da_cena.call()
	if arvore == null:
		return faixas
	for arena: ArenaChefe in arvore.get_nodes_in_group("arena_chefe"):
		var ret := arena.retangulo
		faixas.append([ret.position.x, maxf(ret.position.x, ret.end.x - tela_largura)])
	return faixas


## A camera em que o celeiro fica no meio da tela: o trecho em que ele aparece inteiro sobre
## chao firme e, de preferencia, fora da tela no comeco (ele "passa" uma vez). null = o terreno
## ainda nao existe; [] = nao ha celeiro nesta fase.
func _procurar(tela_largura: float, sala: Vector2, camera_fixa: float) -> Variant:
	var snap := _terreno.solidos_fixos()
	if snap.is_empty() or ((snap[0] as Array).is_empty() and (snap[1] as Array).is_empty()):
		return null
	var arvore: SceneTree = _arvore_da_cena.call()
	if arvore == null or _ha_celeiro_no_plano(arvore):
		return []
	_tam = Sprites.art_size(arte())
	_tela_largura = tela_largura
	_sala_altura = sala.y
	_camera_max = maxf(0.0, sala.x - tela_largura)
	_alcance = alcance_na_tela(tela_largura, _tam.x)
	var arenas := faixas_proibidas(tela_largura)
	var limite := _limite_da_busca(arvore, arenas, _camera_max + _alcance * 0.5)
	_na_frente = _obstaculos(arvore)
	var melhor: Array = []
	var melhor_nota := INF
	for c in _candidatos(camera_fixa, limite):
		if na_arena(c, _alcance, arenas):
			continue
		var r := _avaliar(c)
		if not r.is_empty() and (r[2] < melhor_nota or camera_fixa >= 0.0):
			melhor_nota = r[2]
			melhor = [r[0], r[1]]
	return melhor


static func _ha_celeiro_no_plano(arvore: SceneTree) -> bool:
	for n: Decoracao in arvore.get_nodes_in_group("sombra_cenario"):
		if n.tipo == TIPO_DECORACAO_CELEIRO:
			return true
	return false


## Sem arena de chefe na fase, vale o no do chefe: nada de celeiro dali em diante.
func _limite_da_busca(arvore: SceneTree, arenas: Array, limite: float) -> float:
	if not arenas.is_empty():
		return limite
	for chefe in arvore.get_nodes_in_group("chefe"):
		if chefe is Node2D:
			limite = minf(limite, (chefe as Node2D).global_position.x - _tela_largura - _alcance)
	return limite


static func _candidatos(camera_fixa: float, limite: float) -> Array[float]:
	var candidatos: Array[float] = []
	if camera_fixa >= 0.0:
		candidatos.append(camera_fixa)
		return candidatos
	var c := CAMERA_INICIAL + 64.0
	while c <= limite:
		candidatos.append(c)
		c += CELEIRO_PASSO
	return candidatos


## Retangulos (no mundo) do que o celeiro nao deve ficar atras: [Rect2, peso].
static func _obstaculos(arvore: SceneTree) -> Array:
	var obstaculos := []
	for grupo in GRUPOS_NA_FRENTE:
		obstaculos.append_array(_caixas_dos_nos(arvore.get_nodes_in_group(grupo),
			Rect2(-12.0, -28.0, 24.0, 30.0), PESO_NA_FRENTE, []))
	obstaculos.append_array(_caixas_dos_nos(arvore.get_nodes_in_group("sombra_cenario"),
		Rect2(-32.0, -96.0, 64.0, 96.0), PESO_DECORACAO_ALTA, TIPOS_DECORACAO_ALTA))
	return obstaculos


## [caixa em volta de cada no 2D, peso]; com 'tipos', so os nos desses tipos (decoracao.gd).
static func _caixas_dos_nos(nos: Array, caixa: Rect2, peso: float, tipos: Array) -> Array:
	var caixas := []
	for n in nos:
		if not (n is Node2D) or (not tipos.is_empty() and not (n is Decoracao and (n as Decoracao).tipo in tipos)):
			continue
		var p: Vector2 = (n as Node2D).global_position
		caixas.append([Rect2(p + caixa.position, caixa.size), peso])
	return caixas


## [camera, y do pe, nota] do celeiro centrado na camera 'c' (nota menor = melhor), ou [].
func _avaliar(c: float) -> Array:
	var a := maxf(0.0, c - _alcance)
	var b := minf(_camera_max, c + _alcance)
	var pe := _pe_do_celeiro(c, a, b)
	if pe == INF:
		return []
	var topo := pe - _tam.y
	var visivel := _fracao_visivel(c, topo)
	if visivel < CELEIRO_VISIVEL:
		return []
	var nota := _nota_na_frente(c, a, b, topo)
	if c - _alcance < CAMERA_INICIAL:
		nota += 50.0 + (CAMERA_INICIAL - (c - _alcance)) * 0.2  # ja aparece no comeco da fase
	nota += (1.0 - visivel) * 40.0
	nota += absf(c - (CAMERA_INICIAL + _alcance + 96.0)) * 0.01  # cedo na fase, depois de sair da tela
	return [c, pe, nota]


## Y do pe: o chao mais baixo embaixo de tudo o que o celeiro cobre enquanto aparece na tela
## (camera de a ate b), afundado CELEIRO_AFUNDA. INF = ha buraco embaixo dele.
func _pe_do_celeiro(c: float, a: float, b: float) -> float:
	var x_ini := a + x_na_tela(c, a, _tela_largura, _tam.x) + 2.0
	var x_fim := b + x_na_tela(c, b, _tela_largura, _tam.x) + _tam.x - 2.0
	var pe := -INF
	var x := x_ini
	while x <= x_fim:
		var chao := _terreno.chao_em(x, _sala_altura)
		if chao == INF:
			return INF
		pe = maxf(pe, chao)
		x += CELEIRO_PASSO
	if pe == -INF:
		return INF
	return pe + CELEIRO_AFUNDA


## Quanto dele aparece acima do chao com ele no meio da tela (0..1).
func _fracao_visivel(c: float, topo: float) -> float:
	var soma := 0.0
	var n := 0
	var x_meio := c + x_na_tela(c, c, _tela_largura, _tam.x)
	var x := x_meio + 2.0
	while x <= x_meio + _tam.x - 2.0:
		soma += clampf((_terreno.chao_em(x, _sala_altura) - topo) / _tam.y, 0.0, 1.0)
		n += 1
		x += CELEIRO_PASSO
	return soma / maxf(1.0, n)


## Peso do que fica na frente dele, em cinco pontos da passagem (camera de a ate b).
func _nota_na_frente(c: float, a: float, b: float, topo: float) -> float:
	var nota := 0.0
	for i in 5:
		var camera := lerpf(a, b, i / 4.0)
		var ret := Rect2(camera + x_na_tela(c, camera, _tela_largura, _tam.x), topo, _tam.x, _tam.y)
		nota += _peso_na_frente(ret)
	return nota


func _peso_na_frente(ret: Rect2) -> float:
	var peso := 0.0
	for obstaculo: Array in _na_frente:
		if ret.intersects(obstaculo[0]):
			peso += obstaculo[1]
	return peso
