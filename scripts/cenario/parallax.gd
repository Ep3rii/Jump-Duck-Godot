class_name ParallaxFase
extends Node2D
## Fundo das fases, arte de assets/sprites/arte/fundo/. Este no le o autoload e a arvore e monta os
## modulos de scripts/cenario/parallax/ (o nome ficou de quando havia parallax):
## - ar livre: o CEU (ceu_da_fase.gd) e desenhado aqui, pela tela; o CENARIO (cenario_fixo.gd) sao
##   Sprite2D filhos, presos ao nivel;
## - torre por dentro: a parede, as janelas e as colunas, tambem presas ao nivel.
## Mais o celeiro de fundo (celeiro_fundo.gd) e a transicao entre temas (transicao_tema.gd).
##
## 'hora' muda as cores do ceu, o tom das camadas e a luz da fase (ver luz.gd e horas_ceu.gd).
##
## PAISAGEM QUE MUDA: com 'tema_seguinte', perto da placa de saida (a 'transicao' px) o fundo vai
## virando o da proxima fase: um filho ("TemaSeguinte", este mesmo script) por cima deste, em
## quadriculado (PixelFx.material_dither) cada vez mais cheio (temas em temas_parallax.gd).

const FilhosTema := preload("res://scripts/cenario/parallax/filhos_tema.gd")
const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")
const TemasParallax := preload("res://scripts/cenario/parallax/temas_parallax.gd")
const HorasCeu := preload("res://scripts/cenario/parallax/horas_ceu.gd")
const CeuDaFase := preload("res://scripts/cenario/parallax/ceu_da_fase.gd")
const MontagemArLivre := preload("res://scripts/cenario/parallax/montagem_ar_livre.gd")
const TorreEnorme := preload("res://scripts/cenario/parallax/torre_enorme.gd")
const TorrePorDentro := preload("res://scripts/cenario/parallax/torre_por_dentro.gd")
const TerrenoFixo := preload("res://scripts/cenario/parallax/terreno_fixo.gd")
const EnfeitesTorre := preload("res://scripts/cenario/parallax/enfeites_torre.gd")
const CeleiroFundo := preload("res://scripts/cenario/parallax/celeiro_fundo.gd")
const TransicaoTema := preload("res://scripts/cenario/parallax/transicao_tema.gd")

## Torre do gaviao ao fundo (fases do caminho ate a torre).
@export var mostrar_torre := false
## Ceu aberto (fazenda e caminho) ou parede de pedra por dentro da torre (Fases 4 a 8).
@export_enum("Céu", "Torre por dentro") var cenario := 0
## Hora do dia: cores do ceu, tom das camadas e luz ambiente da fase.
@export_enum("Manhã", "Dia", "Tarde", "Entardecer", "Noite", "Brejo", "Tarde sombria") var hora := 1
## Tamanho da torre ao fundo: ela cresce de fase em fase, conforme o pato chega perto.
@export_enum("Muito longe", "Longe", "Média", "Perto") var torre_distancia := 0
## Por dentro da torre: a altura que as janelas mostram (0 = colinas ... 3 = acima das nuvens).
@export_range(0, 4) var andar := 0
## Celeiro ao fundo (ceu aberto). So na fazenda: nas outras o pe dele passaria por cima de buraco ou
## de agua. Fase com celeiro no plano do jogo (Decoracao "Celeiro") nao ganha outro ao fundo.
@export var mostrar_celeiro := true
## X da camera em que o celeiro fica no meio da tela. Negativo = escolhe sozinho (celeiro_fundo.gd).
@export var celeiro_camera_x := -1.0
## Pecas do tema da propria fase (hora, torre e andar continuam vindo dos campos acima).
@export_enum("Nenhum", "Fazenda", "Caminho", "Lago", "Pântano", "Base da torre", "Corredor",
	"Trono", "Escadaria", "Vento", "Poço", "Topo", "Brejo", "Brejo fundo") var tema := 0
## Tema da PROXIMA fase: perto da placa de saida o fundo vai virando ele. Nenhum = nao muda.
@export_enum("Nenhum", "Fazenda", "Caminho", "Lago", "Pântano", "Base da torre", "Corredor",
	"Trono", "Escadaria", "Vento", "Poço", "Topo", "Brejo", "Brejo fundo") var tema_seguinte := 0
## A quantos px da placa de saida (do meio da tela ate ela) a paisagem comeca a mudar (~2 telas).
@export var transicao := 768.0
## Quando a PROXIMA fase comeca ao ar livre (fase3 -> fase4): x NA TELA (px) da fachada dela no
## primeiro quadro; na placa a parede da torre entra pela direita so ate ali. Negativo = cobre tudo.
@export var comeco_seguinte := -1.0
## Tema da fase ANTERIOR, ao ar livre, no COMECO da fase (fase4: beira do brejo -> torre): ele aparece
## a esquerda da fachada (anterior_ate). Nenhum = a fase comeca no proprio tema.
@export_enum("Nenhum", "Fazenda", "Caminho", "Lago", "Pântano", "Base da torre", "Corredor",
	"Trono", "Escadaria", "Vento", "Poço", "Topo", "Brejo", "Brejo fundo") var tema_anterior := 0
## X do mundo (px) da fachada, atras da coluna de tiles dela. Negativo = sem tema anterior.
@export var anterior_ate := -1.0
## O que as nuvens fazem com a camera andando (CeuDaFase.Modo). O cenario nao muda: e preso ao nivel.
@export_enum("Fixo na tela", "Parallax lento", "Preso ao nível") var ceu_modo := 0
## Px que a base do cenario sobe em relacao ao fundo da sala: em fase alta (ponte, bosque) os montes
## ficam na altura do caminho.
@export var cenario_sobe := 0.0

## 0..1 (em degraus de 1/16): quanto do tema seguinte ja aparece.
var progresso_tema := 0.0
## Tempo proprio (para de contar quando o jogo pausa; as nuvens nao "pulam" ao despausar).
var _time_ms := 0.0
## Pecas extras em uso (do 'tema', ou do tema seguinte no filho).
var _pecas: Array = []
## Luz ambiente propria do tema (campo "luz" de TemasParallax.TEMAS; alfa 0 = usa a da hora).
var _luz_tema := Color(0, 0, 0, 0)
## Este no e o filho que desenha o tema seguinte (nao cria outro filho nem ilumina).
var _eh_seguinte := false
var _seguinte: ParallaxFase = null
## TEMA ANTERIOR: os filhos "RecorteAnterior" e "TemaAnterior" (este mesmo script; filhos_tema.gd)
## desenham o tema anterior a esquerda da fachada.
var _eh_anterior := false
var _eh_recorte := false
var _anterior: ParallaxFase = null
var _recorte: Node2D = null
## X do mundo da fachada, no filho TemaAnterior e no RecorteAnterior.
var _fachada_x := -1.0
var _montagem: MontagemArLivre
var _terreno: TerrenoFixo
var _enfeites: EnfeitesTorre
var _celeiro: CeleiroFundo
var _transicao := TransicaoTema.new()


func _init() -> void:
	_terreno = TerrenoFixo.new(_arvore_se_pronta)
	_enfeites = EnfeitesTorre.new(_terreno)
	_celeiro = CeleiroFundo.new(_arvore_se_pronta, _terreno)


func _ready() -> void:
	if _eh_seguinte or _eh_anterior:
		_montar_cenario()
	if _eh_seguinte or _eh_anterior or _eh_recorte:
		return
	add_to_group("luz")
	if TemasParallax.tema_valido(tema):
		_pecas = TemasParallax.pecas_do_tema(tema)
	_montar_cenario()  # (antes dos temas vizinhos, que ficam por cima)
	if TemasParallax.tema_valido(tema_seguinte) and transicao > 0.0:
		_seguinte = FilhosTema.criar_tema_seguinte(tema_seguinte)
		add_child(_seguinte)
	if TemasParallax.tema_valido(tema_anterior) and anterior_ate > 0.0:
		_recorte = FilhosTema.criar_recorte_anterior(tema_anterior, anterior_ate)
		_anterior = _recorte.get_node("TemaAnterior") as ParallaxFase
		add_child(_recorte)


## Os Sprite2D do ar livre (montagem_ar_livre.gd).
func _montar_cenario() -> void:
	if cenario != 0:
		return
	var papel := MontagemArLivre.Papel.PRINCIPAL
	if _eh_seguinte or _eh_anterior:
		papel = MontagemArLivre.Papel.SEGUINTE if _eh_seguinte else MontagemArLivre.Papel.ANTERIOR
	var sala := Vector2(Game.sala.room_width, Game.sala.room_height)
	_montagem = MontagemArLivre.new(papel, sala, Game.sala.cam_pos, cenario_sobe, _vista, _parede_na_frente())
	add_child(_montagem.montar(_pecas, HorasCeu.HORAS[hora]["tinta"], torre_distancia if mostrar_torre else -1,
		_desenhar_torre_enorme, _desenhar_celeiro))


func _parede_na_frente() -> bool:
	return _eh_seguinte and _comeco_seguinte() < 0.0


func _desenhar_celeiro(canvas: CanvasItem) -> void:
	CeleiroFundo.desenhar(_vista(canvas), celeiro_lugar(), HorasCeu.HORAS[hora]["tinta"])


## (no fim do brejo, sem a tinta verde dele: na placa os tijolos ficam iguais aos do Corredor, que a
## luz ambiente propria do tema escurece do mesmo jeito)
func _desenhar_torre_enorme(canvas: CanvasItem) -> void:
	var v := _vista(canvas)
	var cor: Color = Color.WHITE if _parede_na_frente() else HorasCeu.HORAS[hora]["tinta"]
	TorreEnorme.desenhar(v, _beira_torre_enorme(v), cor)


## Filho criado por filhos_tema.gd: so desenha ('papel' = "seguinte", "anterior" ou "recorte"),
## com as pecas e a luz do tema dele; nao cria outros filhos nem entra no grupo "luz".
func preparar_filho(papel: String, pecas: Array, luz_tema: Color, fachada_x := -1.0) -> void:
	_eh_seguinte = papel == "seguinte"
	_eh_anterior = papel == "anterior"
	_eh_recorte = papel == "recorte"
	_pecas = pecas
	_luz_tema = luz_tema
	_fachada_x = fachada_x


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


## Quanto do tema seguinte aparece agora, 0..1 (regras em transicao_tema.gd).
func _progresso_da_transicao() -> float:
	var ex := _placa_de_saida()
	var p := get_tree().get_first_node_in_group("player") as Player
	if ex == null or p == null:
		return 0.0
	return _transicao.progresso_ate(ex.global_position, p.caminhada.ponto_inicial(), transicao, Game.sala)


## A fase tem esta peca no proprio tema ("brejo", "estrada", ...)? (ambiente.gd e plataforma.gd
## perguntam "brejo" para escolher os detalhes e o tileset.)
func tem_peca(nome: String) -> bool:
	if _pecas.is_empty() and TemasParallax.tema_valido(tema) and not _eh_seguinte:
		return nome in (TemasParallax.TEMAS[tema]["pecas"] as Array)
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
	var pontos := _enfeites.pontos_na_tela(_vista(self), "dourado" in _pecas)
	return TorrePorDentro.luzes_das_janelas(pontos[0], hora)


func _vista(canvas: CanvasItem) -> Vista:
	var sala := Vector2(Game.sala.room_width, Game.sala.room_height)
	return Vista.new(canvas, floorf(Game.sala.cam_pos.x), floorf(Game.sala.cam_pos.y), Game.sala.view_size, sala,
		_time_ms)


func _draw() -> void:
	var v := _vista(self)
	if _eh_recorte:
		# mascara do clip_children: a parte da tela a esquerda da fachada
		var fx := minf(floorf(_fachada_x), v.x + v.largura)
		if fx > v.x:
			draw_rect(Rect2(v.x, v.y, fx - v.x, v.altura), Color(1, 1, 1))
		return
	if cenario == 1:
		var dourado := "dourado" in _pecas
		TorrePorDentro.desenhar(v, hora, andar, TorrePorDentro.arte_da_parede(_pecas), dourado,
			_enfeites.pontos_na_tela(v, dourado))
		return
	CeuDaFase.desenhar(v, hora, _modo_do_ceu(), not "brejo" in _pecas)


## Os temas vizinhos usam o modo da fase.
func _modo_do_ceu() -> CeuDaFase.Modo:
	var pai := get_parent() as ParallaxFase
	return (pai.ceu_modo if _eh_seguinte and pai != null else ceu_modo) as CeuDaFase.Modo


## Beira da parede enorme: no tema seguinte entra com o quadriculado; nos outros, pela distancia ate
## a placa (ou na fachada, no TemaAnterior).
func _beira_torre_enorme(v: Vista) -> float:
	var pai := get_parent() as ParallaxFase
	if _eh_seguinte and pai != null:
		return TorreEnorme.beira_entrando(v, pai.progresso_tema, _comeco_seguinte())
	var meio_x := v.x + v.largura * 0.5
	if _eh_anterior:
		# comeco da fase ao ar livre (pedido 2026-12-13): a parede da torre comeca NA fachada (a
		# coluna da beira inclusive), presa ao mundo: nada de parede escura antes da entrada
		return floorf(_fachada_x) + TorreEnorme.COLUNA_SOBRA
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
	var pai := get_parent() as ParallaxFase
	return pai.comeco_seguinte if pai != null else -1.0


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


## Arvore da cena para o terreno e o celeiro (null fora dela: a fase ainda nao carregou).
func _arvore_se_pronta() -> SceneTree:
	return get_tree() if is_inside_tree() else null
