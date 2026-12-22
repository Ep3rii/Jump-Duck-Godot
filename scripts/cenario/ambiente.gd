class_name Ambiente
extends Node2D
## Vida no cenario, montada sozinha em cada fase (level.gd cria este no) e no menu:
## - detalhes no chao e no teto (DetalhesChaoAmbiente), escolhidos por posicao (sempre iguais);
## - bichinhos (BichosAmbiente): borboletas (fazenda), libelulas (lago), vaga-lumes (brejo) ou
##   poeira flutuando na luz (torre);
## - folhas caindo das arvores;
## - o clima da fase (ClimaAmbiente, ListaFases.CLIMAS): chuvinha no brejo, folhas ao vento no alto.
## Desenhado com a arte 1:1 de tools/arte/revisao_12_ambiente.py, so o que esta perto da camera
## (DesenhoDetalhesAmbiente, DesenhoBichosAmbiente). Se a arte faltar, cai no desenho em codigo de
## reserva.

const Particulas := preload("res://scripts/cenario/particulas.gd")

const Z_AMBIENTE := -790  # na frente do terreno, atras de itens e personagens
## Quantos bichinhos: a poeira da torre e muita, vaga-lumes um punhado, borboletas poucas.
const BICHOS_TORRE := 16
const BICHOS_BREJO := 9
const BICHOS_AO_AR_LIVRE := 5
## Folhas: a cada FOLHA_QUADROS quadros, metade das arvores perto da camera solta uma.
const FOLHA_QUADROS := 50
const FOLHA_MARGEM_VISTA := 40.0
const FOLHA_ESPALHA := 22.0
## Margem da vista em que os detalhes do chao ainda sao desenhados.
const DETALHE_MARGEM_VISTA := 16.0

var tipo: TipoAmbiente.Tipo = TipoAmbiente.Tipo.FAZENDA
var detalhes := DetalhesChaoAmbiente.new()
var bichos: BichosAmbiente
var clima: ClimaAmbiente
var _mapa := MapaSolidoAmbiente.new()
var _desenho_detalhes: DesenhoDetalhesAmbiente
var _desenho_bichos: DesenhoBichosAmbiente
var _time := 0.0
var _leaf_timer := 0
var _coberto := Vector2.ZERO  # faixa de x sem chuva (FundoFase.trecho_coberto)
var _aberto := Vector2.ZERO  # faixa de x a ceu aberto numa fase por dentro (FundoFase.trecho_aberto)


func _ready() -> void:
	z_index = Z_AMBIENTE
	_desenho_detalhes = DesenhoDetalhesAmbiente.new()
	_desenho_bichos = DesenhoBichosAmbiente.new()
	tipo = _tipo_da_fase()
	_ler_chao.call_deferred()
	bichos = BichosAmbiente.new(tipo, _quantos_bichos(), _mapa)
	# (o Ambiente nasce antes de Game.begin_level: a fase vem do proprio no Level, o pai)
	var fase := String(get_parent().get("level_id")) if get_parent() is Level else ""
	var fundo := get_parent().get_node_or_null("Fundo") as FundoFase
	_coberto = fundo.trecho_coberto() if fundo != null else Vector2.ZERO
	_aberto = fundo.trecho_aberto() if fundo != null else Vector2.ZERO
	clima = ClimaAmbiente.new(ListaFases.clima_da_fase(fase), Game.sala.view_size)


func _process(delta: float) -> void:
	_time += delta
	bichos.atualizar(_view())
	clima.atualizar(Game.sala.view_size)
	_leaf_timer -= 1
	if _leaf_timer <= 0 and tipo != TipoAmbiente.Tipo.TORRE and tipo != TipoAmbiente.Tipo.BREJO:
		_leaf_timer = FOLHA_QUADROS
		_drop_leaf()
	queue_redraw()


func _draw() -> void:
	var v := _view()
	_desenho_detalhes.desenhar(self, v.grow(DETALHE_MARGEM_VISTA), detalhes.lista, _time)
	_desenho_bichos.desenhar(self, bichos.lista, _time, _mapa)
	clima.desenhar(self, v, _coberto, _aberto)


func _tipo_da_fase() -> TipoAmbiente.Tipo:
	var fundo := get_parent().get_node_or_null("Fundo") as FundoFase
	if fundo != null and fundo.por_dentro():
		return TipoAmbiente.Tipo.TORRE
	if _fase_do_brejo(fundo):
		return TipoAmbiente.Tipo.BREJO
	if not get_tree().get_nodes_in_group("agua").is_empty():
		return TipoAmbiente.Tipo.LAGO
	return TipoAmbiente.Tipo.FAZENDA


func _quantos_bichos() -> int:
	if tipo == TipoAmbiente.Tipo.TORRE:
		return BICHOS_TORRE
	if tipo == TipoAmbiente.Tipo.BREJO or _tem_regiao_de_brejo():
		return BICHOS_BREJO
	return BICHOS_AO_AR_LIVRE


## Fase do brejo: o fundo e do brejo (o tema do fim da fase nao conta),
## todas as aguas sao do estilo "brejo" (a fase 2 so tem uma lagoa assim, no fim) ou o Terreno principal usa o tileset do brejo. As camadas extras
## (TerrenoSeguinte, ChaoSeguinte, mescla gradual da fase 2) nao mudam a fase inteira: so os bichos
## da regiao delas (BichosAmbiente.tipo_em).
func _fase_do_brejo(fundo: FundoFase) -> bool:
	if fundo != null and fundo.eh_brejo():
		return true
	var aguas := get_tree().get_nodes_in_group("agua")
	if not aguas.is_empty() and aguas.all(func(agua: AguaFase) -> bool: return agua.estilo == "brejo"):
		return true
	var terreno := get_parent().get_node_or_null("Terreno") as TileMapLayer
	return terreno != null and TipoAmbiente.chao_da_camada(terreno) == TipoAmbiente.Chao.BREJO


## Ha alguma camada solida com tileset do brejo ou da grama umida (regiao de brejo na fase)?
func _tem_regiao_de_brejo() -> bool:
	for layer: TileMapLayer in get_tree().get_nodes_in_group("solid_tiles"):
		if TipoAmbiente.chao_da_camada(layer) != TipoAmbiente.Chao.GRAMA:
			return true
	return false


## Adiado do _ready: le os solidos depois que a fase montou e auto-tilou as camadas.
func _ler_chao() -> void:
	var arvore := get_tree()
	LeituraChaoAmbiente.ler_blocos_parados(arvore.get_nodes_in_group("solid"), _mapa)
	LeituraChaoAmbiente.ler_comodos(arvore.get_nodes_in_group("comodo_fechado"), Game.sala.room_height, _mapa)
	LeituraChaoAmbiente.ler_camadas(arvore.get_nodes_in_group("solid_tiles"),
		tipo == TipoAmbiente.Tipo.TORRE, _mapa, detalhes)
	bichos.reiniciar()


func _view() -> Rect2:
	return Rect2(Game.sala.cam_pos, Game.sala.view_size)


func _drop_leaf() -> void:
	var v := _view()
	for arvore: Decoracao in get_tree().get_nodes_in_group("decoracao_arvore"):
		if v.grow(FOLHA_MARGEM_VISTA).has_point(arvore.position) and randf() < 0.5:
			var x := randf_range(-FOLHA_ESPALHA, FOLHA_ESPALHA)
			Particulas.emit(get_tree(), "folha", arvore.position + Vector2(x, -arvore.altura_copa()), 1)
