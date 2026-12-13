extends Node2D
## Fundo das fases em camadas (parallax), arte de assets/sprites/arte/fundo/ (tools/arte/fundos.py),
## desenhado relativo ao canto superior esquerdo da camera (Game.sala.cam_pos). Este no le o
## autoload e a arvore e repassa a cada modulo de scripts/cenario/parallax/: ceu aberto, torre por
## dentro, celeiro de fundo (celeiro_fundo.gd) e a transicao entre temas (transicao_tema.gd).
##
## 'hora' muda as cores do ceu, o tom das camadas e a luz da fase (ver luz.gd e horas_ceu.gd).
##
## PAISAGEM QUE MUDA: com 'tema_seguinte', perto do fim da fase (a 'transicao' px da placa de
## saida) o fundo vai virando o da proxima fase. O tema seguinte e desenhado por um filho
## ("TemaSeguinte", este mesmo script) por cima deste, em quadriculado (PixelFx.material_dither:
## cada pixel e de um fundo ou do outro, nada de cor fora da paleta), cada vez mais cheio ate a
## placa. 'tema' acrescenta as pecas do tema da propria fase, para a fase seguinte comecar com o
## mesmo fundo em que a anterior terminou (corrente de temas em temas_parallax.gd).

const FilhosTema := preload("res://scripts/cenario/parallax/filhos_tema.gd")
const CameraJogo := preload("res://scripts/nucleo/camera.gd")
const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")
const TemasParallax := preload("res://scripts/cenario/parallax/temas_parallax.gd")
const HorasCeu := preload("res://scripts/cenario/parallax/horas_ceu.gd")
const CamadasMorro := preload("res://scripts/cenario/parallax/camadas_morro.gd")
const CeuAberto := preload("res://scripts/cenario/parallax/ceu_aberto.gd")
const TorreEnorme := preload("res://scripts/cenario/parallax/torre_enorme.gd")
const TorrePorDentro := preload("res://scripts/cenario/parallax/torre_por_dentro.gd")
const TerrenoFixo := preload("res://scripts/cenario/parallax/terreno_fixo.gd")
const EnfeitesTorre := preload("res://scripts/cenario/parallax/enfeites_torre.gd")
const CeleiroFundo := preload("res://scripts/cenario/parallax/celeiro_fundo.gd")
const TransicaoTema := preload("res://scripts/cenario/parallax/transicao_tema.gd")

# Constantes lidas de fora (cenas, testes e scripts de fase) pelo no do Parallax.
const TEMAS := TemasParallax.TEMAS
const TEMA_BREJO := TemasParallax.TEMA_BREJO
const TEMA_BREJO_FUNDO := TemasParallax.TEMA_BREJO_FUNDO
const TEMA_BASE_DA_TORRE := TemasParallax.TEMA_BASE_DA_TORRE
const TRANSICAO_PERTO := TransicaoTema.TRANSICAO_PERTO
const HORAS := HorasCeu.HORAS
const MONTANHAS := CamadasMorro.MONTANHAS
const COLINAS_LONGE := CamadasMorro.COLINAS_LONGE
const COLINAS_PERTO := CamadasMorro.COLINAS_PERTO

## Torre do gaviao ao fundo (fases do caminho ate a torre).
@export var mostrar_torre := false
## Ceu aberto (fazenda e caminho) ou parede de pedra por dentro da torre (Fases 4 a 8).
@export_enum("Céu", "Torre por dentro") var cenario := 0
## Hora do dia: cores do ceu, tom das camadas e luz ambiente da fase.
@export_enum("Manhã", "Dia", "Tarde", "Entardecer", "Noite", "Brejo") var hora := 1
## Tamanho da torre ao fundo: ela cresce de fase em fase, conforme o pato chega perto.
@export_enum("Muito longe", "Longe", "Média", "Perto") var torre_distancia := 0
## Por dentro da torre: em que altura a fase fica. As janelas mostram o lado de fora cada vez
## mais do alto (0 = colinas logo abaixo ... 3 = acima das nuvens, 4 = topo, mar de nuvens).
@export_range(0, 4) var andar := 0
## Celeiro ao fundo (ceu aberto). So na fazenda (tutorial, em chao plano ao lado da cerca): na
## fase 1 o chao do comeco acaba num buraco logo depois da cerca (o pe dele passaria flutuando) e
## no lago e no pantano do jacare ele boiaria atras da agua. Fases com celeiro no plano do jogo
## (Decoracao "Celeiro") nao ganham outro ao fundo.
@export var mostrar_celeiro := true
## X da camera (canto esquerdo) em que o celeiro fica no meio da tela. Negativo = escolhe
## sozinho um trecho de chao firme sem itens, placas e decoracao na frente (celeiro_fundo.gd).
@export var celeiro_camera_x := -1.0
## Pecas extras do tema da propria fase (so as pecas: hora, torre e andar continuam vindo dos
## campos acima). Nenhum = so os campos acima.
@export_enum("Nenhum", "Fazenda", "Caminho", "Lago", "Pântano", "Base da torre", "Corredor",
	"Trono", "Escadaria", "Vento", "Poço", "Topo", "Brejo", "Brejo fundo") var tema := 0
## Tema da PROXIMA fase: perto da placa de saida o fundo vai virando ele. Nenhum = nao muda.
@export_enum("Nenhum", "Fazenda", "Caminho", "Lago", "Pântano", "Base da torre", "Corredor",
	"Trono", "Escadaria", "Vento", "Poço", "Topo", "Brejo", "Brejo fundo") var tema_seguinte := 0
## A quantos px da placa de saida (do meio da tela ate ela) a paisagem comeca a mudar (~2 telas).
@export var transicao := 768.0
## Quando a PROXIMA fase comeca ao ar livre (ex.: fase3 -> fase4): x NA TELA (px) da fachada dela
## no primeiro quadro (anterior_ate - camera inicial). Na placa, a parede da torre entra pela
## direita so ate ali, atras da margem do brejo. Negativo = a parede cobre a tela toda na placa.
@export var comeco_seguinte := -1.0
## Tema da fase ANTERIOR, ao ar livre, no COMECO da fase (ex.: fase4 comeca na beira do brejo e
## entra na torre): a esquerda da fachada (anterior_ate) aparece o tema anterior inteiro, a
## direita o tema desta fase. Nenhum = a fase comeca no proprio tema.
@export_enum("Nenhum", "Fazenda", "Caminho", "Lago", "Pântano", "Base da torre", "Corredor",
	"Trono", "Escadaria", "Vento", "Poço", "Topo", "Brejo", "Brejo fundo") var tema_anterior := 0
## X do mundo (px) da fachada que separa o lado de fora (tema_anterior) do lado de dentro: fica
## atras da coluna de tiles da fachada, entao a troca nao aparece. Negativo = sem tema anterior.
@export var anterior_ate := -1.0

## 0..1 (em degraus de 1/16): quanto do tema seguinte ja aparece.
var progresso_tema := 0.0
## Tempo proprio (para de contar quando o jogo pausa; as nuvens nao "pulam" ao despausar).
var _time_ms := 0.0
## Pecas extras em uso (do 'tema', ou do tema seguinte no filho).
var _pecas: Array = []
## Luz ambiente propria do tema (campo "luz" de TEMAS; alfa 0 = usa a da hora).
var _luz_tema := Color(0, 0, 0, 0)
## Este no e o filho que desenha o tema seguinte (nao cria outro filho nem ilumina).
var _eh_seguinte := false
var _seguinte = null  # (sem tipo: os metodos sao deste script)
## TEMA ANTERIOR: os filhos "RecorteAnterior" e "TemaAnterior" (este mesmo script; filhos_tema.gd)
## desenham o tema anterior a esquerda da fachada.
var _eh_anterior := false
var _eh_recorte := false
var _anterior = null  # (sem tipo: os metodos sao deste script)
var _recorte: Node2D = null
## X do mundo da fachada, no filho TemaAnterior e no RecorteAnterior.
var _fachada_x := -1.0
var _terreno: TerrenoFixo
var _enfeites: EnfeitesTorre
var _celeiro: CeleiroFundo
var _transicao := TransicaoTema.new()
var _ceu_aberto := CeuAberto.new()


func _init() -> void:
	_terreno = TerrenoFixo.new(_arvore_se_pronta)
	_enfeites = EnfeitesTorre.new(_terreno)
	_celeiro = CeleiroFundo.new(_arvore_se_pronta, _terreno)


func _ready() -> void:
	if _eh_seguinte or _eh_anterior or _eh_recorte:
		return
	add_to_group("luz")
	if TemasParallax.tema_valido(tema):
		_pecas = TemasParallax.pecas_do_tema(tema)
	var script_parallax := get_script() as GDScript
	if TemasParallax.tema_valido(tema_seguinte) and transicao > 0.0:
		_seguinte = FilhosTema.criar_tema_seguinte(script_parallax, tema_seguinte)
		add_child(_seguinte)
	if TemasParallax.tema_valido(tema_anterior) and anterior_ate > 0.0:
		_recorte = FilhosTema.criar_recorte_anterior(script_parallax, tema_anterior, anterior_ate)
		_anterior = _recorte.get_node("TemaAnterior")
		add_child(_recorte)


func _process(delta: float) -> void:
	_time_ms += delta * 1000.0
	if _seguinte != null:
		progresso_tema = _progresso_da_transicao()
		_seguinte.visible = progresso_tema > 0.0
		_seguinte.modulate.a = progresso_tema
	if _recorte != null:
		# fachada fora da tela pela esquerda: o lado de fora ja nao aparece
		_recorte.visible = fracao_anterior() > 0.0
	queue_redraw()


## Fracao da tela (0..1) a esquerda da fachada, do lado de fora (0 sem tema anterior).
func fracao_anterior() -> float:
	if _anterior == null:
		return 0.0
	return clampf((anterior_ate - Game.sala.cam_pos.x) / maxf(1.0, Game.sala.view_size.x), 0.0, 1.0)


## Distancia do meio da tela ate a placa de saida -> 0..1 (regras em transicao_tema.gd).
func _progresso_da_transicao() -> float:
	var ex := _placa_de_saida()
	if ex == null:
		return 0.0
	var tela: Vector2 = CameraJogo.view_size()
	var sala := Vector2(Game.sala.room_width, Game.sala.room_height)
	var ajuste := Vector2(0.0, Game.sala.camera_offset_y)
	var alvo := TransicaoTema.meio_da_tela_em(ex.global_position + ajuste, tela, sala)
	if not _transicao.tem_alcance():
		var p = get_tree().get_first_node_in_group("player")  # (sem tipo: metodo do player.gd)
		if p == null:
			return 0.0
		var ini: Vector2 = p.ponto_inicial() if p.has_method("ponto_inicial") else p.global_position
		# meio da tela no comeco (a camera centra o pato, presa nos limites da sala)
		var d0 := TransicaoTema.meio_da_tela_em(ini + ajuste, tela, sala).distance_to(alvo)
		_transicao.medir_alcance(transicao, d0)
	var meio: Vector2 = Game.sala.cam_pos + Game.sala.view_size * 0.5
	return _transicao.progresso(meio.distance_to(alvo))


## A fase tem esta peca no proprio tema ("brejo", "estrada", ...)? (ambiente.gd e plataforma.gd
## perguntam "brejo" para escolher os detalhes e o tileset.)
func tem_peca(nome: String) -> bool:
	if _pecas.is_empty() and TemasParallax.tema_valido(tema) and not _eh_seguinte:
		return nome in (TEMAS[tema]["pecas"] as Array)
	return nome in _pecas


## So ha fontes de luz (tochas do cenario, janelas, brilho do pato e da chave) no escuro da
## torre; ao ar livre a hora do dia so da o tom da cena.
func usa_luzes() -> bool:
	if _seguinte != null and progresso_tema >= 0.5:
		return _seguinte.usa_luzes()
	return cenario == 1


## Luz ambiente da fase (luz.gd multiplica a cena por ela); na transicao, a do tema seguinte vai
## entrando nos mesmos degraus do quadriculado.
func luz_ambiente() -> Color:
	var c: Color = HorasCeu.luz_da_hora(cenario, hora)
	if _luz_tema.a > 0.0:
		c = Color(_luz_tema, 1.0)
	var k_ant := fracao_anterior()
	if k_ant > 0.0:
		# no comeco ao ar livre, a luz do lado de fora conforme a parte da tela do lado de fora
		c = c.lerp(_anterior.luz_ambiente(), k_ant)
	if _seguinte != null and progresso_tema > 0.0:
		c = c.lerp(_seguinte.luz_ambiente(), progresso_tema)
	return c


## Luzes da parede da torre para luz.gd (so as janelas: as tochas acendem sozinhas, decoracao.gd).
func luzes() -> Array:
	if _seguinte != null and progresso_tema >= 0.5:
		return _seguinte.luzes()
	if cenario != 1:
		return []
	var pontos := _enfeites.pontos_na_tela(_vista_do_quadro(), "dourado" in _pecas)
	return TorrePorDentro.luzes_das_janelas(pontos[0], hora)


func _vista_do_quadro() -> Vista:
	var sala := Vector2(Game.sala.room_width, Game.sala.room_height)
	return Vista.new(self, floorf(Game.sala.cam_pos.x), floorf(Game.sala.cam_pos.y), Game.sala.view_size, sala,
		_time_ms)


func _draw() -> void:
	var v := _vista_do_quadro()
	if _eh_recorte:
		# mascara do clip_children: a parte da tela a esquerda da fachada
		var fx := minf(floorf(_fachada_x), v.x + v.largura)
		if fx > v.x:
			draw_rect(Rect2(v.x, v.y, fx - v.x, v.altura), Color(1, 1, 1))
		return
	if cenario == 1:
		var dourado := "dourado" in _pecas
		TorrePorDentro.desenhar(v, hora, andar, dourado, _enfeites.pontos_na_tela(v, dourado))
		return
	_ceu_aberto.hora = hora
	_ceu_aberto.pecas = _pecas
	_ceu_aberto.mostrar_torre = mostrar_torre
	_ceu_aberto.torre_distancia = torre_distancia
	_ceu_aberto.celeiro = celeiro_lugar()
	_ceu_aberto.parede_por_ultimo = _eh_seguinte and _comeco_seguinte() < 0.0
	if "torre_enorme" in _pecas:
		_ceu_aberto.beira_torre_enorme = _beira_torre_enorme(v)
	_ceu_aberto.desenhar(v)


## Beira da parede enorme: no filho do tema seguinte entra com o quadriculado; nos outros fica a
## uma fracao da distancia ate a placa (ou ate a fachada, no TemaAnterior).
func _beira_torre_enorme(v: Vista) -> float:
	var pai := get_parent()
	if _eh_seguinte and pai != null and "progresso_tema" in pai:
		return TorreEnorme.beira_entrando(v, pai.progresso_tema, _comeco_seguinte())
	var meio_x := v.x + v.largura * 0.5
	if _eh_anterior:
		# comeco da fase ao ar livre: a parede cresce atras da fachada (a torre onde o pato entra)
		return TorreEnorme.beira_pela_falta(v, _fachada_x - meio_x)
	var ex := _placa_de_saida()
	if ex == null:
		return TorreEnorme.beira_pela_falta(v, 0.0)
	return TorreEnorme.beira_pela_falta(v, ex.global_position.x - meio_x)


## Placa de saida da fase (null fora da arvore ou sem placa).
func _placa_de_saida() -> Node2D:
	if not is_inside_tree():
		return null
	return get_tree().get_first_node_in_group("exit") as Node2D


## comeco_seguinte do Parallax principal (no filho TemaSeguinte, o do pai); < 0 = nao usa.
func _comeco_seguinte() -> float:
	if not _eh_seguinte:
		return -1.0
	var pai := get_parent()
	if pai == null or not ("comeco_seguinte" in pai):
		return -1.0
	return float(pai.get("comeco_seguinte"))


## Lugar do celeiro desta fase ([] = nenhum). Escolhido uma vez, quando o terreno ja existe.
func celeiro_lugar() -> Array:
	if not mostrar_celeiro:
		return []
	if not _celeiro.escolhido():
		var permitido := cenario == 0 and is_inside_tree() and Game.sala.room != "menu"
		_celeiro.escolher(permitido, Game.sala.view_size.x, Vector2(Game.sala.room_width, Game.sala.room_height),
			celeiro_camera_x)
	return _celeiro.lugar()


## Faixas [de, ate] do X da camera presa numa arena de chefe (o celeiro nunca aparece nelas).
func celeiro_faixas_proibidas() -> Array:
	return _celeiro.faixas_proibidas(Game.sala.view_size.x)


static func _celeiro_na_arena(c: float, alcance: float, faixas: Array) -> bool:
	return CeleiroFundo.na_arena(c, alcance, faixas)


## Y da base de uma camada (vista_parallax.gd base_da_camada), com a altura da sala atual.
func _layer_base(vy: float, vh: float, fator_y: float, acima: float) -> float:
	return Vista.base_da_camada_em(vy, vh, float(Game.sala.room_height), fator_y, acima)


## Arvore da cena para o terreno e o celeiro (null fora dela: a fase ainda nao carregou).
func _arvore_se_pronta() -> SceneTree:
	return get_tree() if is_inside_tree() else null
