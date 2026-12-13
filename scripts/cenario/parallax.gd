extends Node2D
## Fundo das fases em camadas (parallax), com a arte de assets/sprites/arte/fundo/ (gerada por
## tools/arte/fundos.py). Desenha relativo ao canto superior esquerdo da camera (Game.cam_pos).
##
## Ceu aberto, do fundo para a frente: ceu em faixas chapadas, estrelas (a noite), sol ou lua,
## nuvens de longe, montanhas, nuvens de perto, torre do gaviao (opcional), colinas de longe,
## passaros e colinas de perto. Cada camada anda numa velocidade (quanto mais longe, mais
## devagar), na horizontal e na vertical.
## Torre por dentro: parede de tijolos com janelas e estandartes, e colunas na frente. As tochas
## sairam do fundo: agora sao decoracao do cenario (decoracao.gd, tipo "Tocha"), presas nas
## paredes das fases, e acendem o escuro sozinhas (grupo "luz").
##
## 'hora' muda as cores do ceu, o tom das camadas e a luz da fase (ver luz.gd): o sol fica
## sempre a esquerda, de onde vem a luz dos desenhos.
##
## PAISAGEM QUE MUDA: com 'tema_seguinte', perto do fim da fase (a 'transicao' px da placa de
## saida, distancia do meio da tela ate ela) o fundo vai virando o da proxima fase. O tema
## seguinte e desenhado por um filho ("TemaSeguinte", este mesmo script) por cima deste, em
## quadriculado (PixelFx.material_dither: cada pixel e de um fundo ou do outro, nada de cor fora
## da paleta), cada vez mais cheio ate a placa. 'tema' acrescenta as pecas do tema da propria
## fase (estrada, agua ao longe, arvores mortas, dourado...), para a fase seguinte comecar com
## o mesmo fundo em que a anterior terminou.
##
## BREJO (tools/arte/revisao_24_brejo_fundo.py): a peca "brejo" troca as colinas de longe pelo
## brejo raso com arvores mortas e mangues (fundo/brejo_longe), as colinas de perto pela margem
## escura com mangues e juncos (fundo/brejo_perto), poe faixas de nevoa baixa em quadriculado
## (fundo/nevoa, sem alfa) e vaga-lumes piscando; a hora "Brejo" e um entardecer enevoado com as
## camadas puxadas para o verde. Corrente de temas das fases ao ar livre (o FIM de cada fase e
## exatamente o COMECO da seguinte):
##   tutorial: tema Fazenda      -> tema_seguinte Caminho
##   fase1:    tema Caminho      -> tema_seguinte Brejo        (transicao longa: campo -> brejo)
##   fase2:    tema Brejo        -> tema_seguinte Brejo fundo  (so a torre ao fundo cresce)
##   fase3:    tema Brejo fundo  -> tema_seguinte Base da torre (com comeco_seguinte: na placa a
##             parede da torre para onde o TemaAnterior da fase4 a mostra no primeiro quadro,
##             atras da margem do brejo; o resto da tela continua brejo, como o comeco da fase4)
##   fase4:    tema_anterior Base da torre (anterior_ate = fachada) -> tema Corredor: a fase
##             comeca na beira do brejo, do lado de fora; a esquerda da fachada da torre a tela
##             mostra o brejo com a parede da torre crescendo atras dela, a direita o Corredor
##             (TemaAnterior recortado por RecorteAnterior, clip_children). Depois Trono no fim.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")

## Temas (mesma ordem nos dois enums abaixo). Cada um: cenario, hora, torre ao fundo, distancia
## da torre, andar (por dentro) e as pecas extras:
## - estrada: estrada de terra batida pela crista das colinas de perto (o caminho);
## - agua_longe: as colinas de longe dao lugar a margem com o lago ao longe;
## - arvores_mortas: arvores secas entre as colinas (o pantano);
## - torre_enorme: a parede da torre, enorme, toma o lado direito da tela (pantano -> torre);
## - dourado: friso dourado na parede e estandarte em toda janela (corredor -> trono).
const TEMAS := [
	{},  # Nenhum
	{"cenario": 0, "hora": 0, "torre": true, "dist": 0, "andar": 0, "pecas": []},  # Fazenda
	{"cenario": 0, "hora": 1, "torre": true, "dist": 1, "andar": 0, "pecas": ["estrada"]},  # Caminho
	{"cenario": 0, "hora": 2, "torre": true, "dist": 2, "andar": 0, "pecas": ["agua_longe"]},  # Lago
	{"cenario": 0, "hora": 3, "torre": true, "dist": 3, "andar": 0, "pecas": ["arvores_mortas"]},  # Pantano
	{"cenario": 0, "hora": 5, "torre": false, "dist": 3, "andar": 0,
		"pecas": ["brejo", "torre_enorme"], "luz": Color(0.66, 0.62, 0.8)},  # Base da torre (fim do brejo)
	{"cenario": 1, "hora": 3, "torre": false, "dist": 0, "andar": 0, "pecas": []},  # Corredor
	{"cenario": 1, "hora": 3, "torre": false, "dist": 0, "andar": 1, "pecas": ["dourado"]},  # Trono
	{"cenario": 1, "hora": 4, "torre": false, "dist": 0, "andar": 2, "pecas": []},  # Escadaria
	{"cenario": 1, "hora": 4, "torre": false, "dist": 0, "andar": 3, "pecas": []},  # Vento
	{"cenario": 1, "hora": 4, "torre": false, "dist": 0, "andar": 3, "pecas": []},  # Poco
	{"cenario": 1, "hora": 4, "torre": false, "dist": 0, "andar": 4, "pecas": []},  # Topo
	{"cenario": 0, "hora": 5, "torre": true, "dist": 2, "andar": 0, "pecas": ["brejo"]},  # Brejo
	{"cenario": 0, "hora": 5, "torre": true, "dist": 3, "andar": 0, "pecas": ["brejo"]},  # Brejo fundo
]
## Indices dos temas do brejo (para as cenas e os scripts de fase).
const TEMA_BREJO := 12
const TEMA_BREJO_FUNDO := 13
const TEMA_BASE_DA_TORRE := 5
## Abaixo desta distancia (px do meio da tela ate a placa) o tema seguinte ja esta inteiro.
const TRANSICAO_PERTO := 96.0

## Torre do gaviao ao fundo (fases do caminho ate a torre).
@export var mostrar_torre := false
## Ceu aberto (fazenda e caminho) ou parede de pedra por dentro da torre (Fases 4 a 8).
@export_enum("Céu", "Torre por dentro") var cenario := 0
## Hora do dia: cores do ceu, tom das camadas e luz ambiente da fase.
@export_enum("Manhã", "Dia", "Tarde", "Entardecer", "Noite", "Brejo") var hora := 1
## Tamanho da torre ao fundo: ela cresce de fase em fase, conforme o pato chega perto
## (fazenda = muito longe, caminho = longe, lago = media, pantano do jacare = perto; no fim do
## pantano o portal da saida ja e a base da torre).
@export_enum("Muito longe", "Longe", "Média", "Perto") var torre_distancia := 0
## Por dentro da torre: em que altura a fase fica. As janelas mostram o lado de fora cada vez
## mais do alto (0 = colinas logo abaixo ... 3 = acima das nuvens, 4 = topo, mar de nuvens).
@export_range(0, 4) var andar := 0
## Celeiro ao fundo (ceu aberto): uma peca so por fase, na camada mais perto da tela, que passa
## uma vez enquanto o pato anda (nao se repete como as tiras de morro). Fases com celeiro no
## plano do jogo (Decoracao "Celeiro") nao ganham outro ao fundo.
## So na fazenda (tutorial, A FAZENDA, em chao plano ao lado da cerca). Nas outras fases de ceu
## aberto mostrar_celeiro = false: na fase 1 o chao do comeco acaba num buraco logo depois da
## cerca (o pe dele passaria flutuando) e no lago e no pantano do jacare ele boiaria atras da agua.
@export var mostrar_celeiro := true
## X da camera (canto esquerdo) em que o celeiro fica no meio da tela. Negativo = escolhe
## sozinho um trecho de chao firme sem itens, placas e decoracao na frente (_escolhe_celeiro).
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
## Quando a PROXIMA fase comeca ao ar livre (o tema_anterior dela e este tema_seguinte, ex.: fase3
## -> fase4): x NA TELA (px) da fachada dela no primeiro quadro (anterior_ate - camera inicial).
## Na placa, o tema seguinte fica igual ao comeco dela: a parede da torre (peca torre_enorme)
## entra pela direita so ate onde ela esta no comeco da proxima fase, atras da margem do brejo e
## com a tinta da hora (como o TemaAnterior desenha), em vez de cobrir a tela toda. Negativo = a
## parede cobre a tela toda na placa (a proxima fase comeca por dentro da torre).
@export var comeco_seguinte := -1.0
## Tema da fase ANTERIOR, ao ar livre, no COMECO da fase (ex.: fase4 comeca na beira do brejo e
## entra na torre): a esquerda da fachada (anterior_ate) aparece o tema anterior inteiro, a
## direita o tema desta fase. Nenhum = a fase comeca no proprio tema.
@export_enum("Nenhum", "Fazenda", "Caminho", "Lago", "Pântano", "Base da torre", "Corredor",
	"Trono", "Escadaria", "Vento", "Poço", "Topo", "Brejo", "Brejo fundo") var tema_anterior := 0
## X do mundo (px) da fachada que separa o lado de fora (tema_anterior) do lado de dentro: fica
## atras da coluna de tiles da fachada, entao a troca nao aparece. Negativo = sem tema anterior.
@export var anterior_ate := -1.0

## Por hora: 5 faixas do ceu (de cima para baixo), tom das camadas, tom das nuvens, astro
## (sol/lua), posicao dele na tela (fracao), tom dele e luz ambiente da fase.
## As faixas do ceu usam so cores da ENDESGA 32 (a paleta da arte); como ela tem poucos
## azuis, faixas vizinhas podem repetir a cor. A faixa de baixo nunca e a cor das montanhas.
const HORAS := [
	{"ceu": [0x0099db, 0x0099db, 0x2ce8f5, 0xc0cbdc, 0xffffff], "tinta": Color(1, 1, 1),
		"nuvem": Color(1, 1, 1), "astro": "sol", "pos": Vector2(0.3, 0.37),
		"astro_tinta": Color(1, 1, 1), "ambiente": Color(1, 1, 1)},
	{"ceu": [0x0099db, 0x0099db, 0x0099db, 0x2ce8f5, 0xc0cbdc], "tinta": Color(1, 1, 1),
		"nuvem": Color(1, 1, 1), "astro": "sol", "pos": Vector2(0.23, 0.3),
		"astro_tinta": Color(1, 1, 1), "ambiente": Color(1, 1, 1)},
	{"ceu": [0x0099db, 0x0099db, 0xc0cbdc, 0xead4aa, 0xe8b796], "tinta": Color(1.0, 0.97, 0.9),
		"nuvem": Color(1.0, 0.97, 0.9), "astro": "sol", "pos": Vector2(0.3, 0.36),
		"astro_tinta": Color(1.0, 0.92, 0.72), "ambiente": Color(1, 1, 1)},
	{"ceu": [0x3a4466, 0x68386c, 0xb55088, 0xf77622, 0xfeae34], "tinta": Color(0.95, 0.7, 0.74),
		"nuvem": Color(1.0, 0.74, 0.68), "astro": "sol", "pos": Vector2(0.2, 0.6),
		"astro_tinta": Color(1.0, 0.66, 0.4), "ambiente": Color(1.0, 0.9, 0.82),
		"sobre_morros": false},
	{"ceu": [0x181425, 0x181425, 0x262b44, 0x262b44, 0x3a4466], "tinta": Color(0.42, 0.5, 0.8),
		"nuvem": Color(0.5, 0.56, 0.86), "astro": "lua", "pos": Vector2(0.24, 0.2),
		"astro_tinta": Color(1, 1, 1), "ambiente": Color(0.66, 0.72, 0.96)},
	# Brejo: entardecer enevoado, camadas puxadas para o verde, sol baixo atras do brejo; a faixa
	# de baixo (a que aparece nos vaos da margem) e o verde do vapor do pantano
	{"ceu": [0x262b44, 0x3a4466, 0x5a6988, 0x8b9bb4, 0x3e8948], "tinta": Color(0.78, 0.9, 0.8),
		"nuvem": Color(0.8, 0.88, 0.84), "astro": "sol", "pos": Vector2(0.2, 0.62),
		"astro_tinta": Color(1.0, 0.72, 0.5), "ambiente": Color(0.86, 0.95, 0.88),
		"sobre_morros": false},
]
## Onde cada faixa do ceu comeca (fracao da altura da tela).
const FAIXAS := [0.0, 0.24, 0.44, 0.6, 0.74]

## Camadas de morro: [arte, velocidade x, velocidade y, px acima da base da tela].
const MONTANHAS := ["fundo/montanhas", 0.12, 0.15, 56.0]
const COLINAS_LONGE := ["fundo/colinas_longe", 0.25, 0.3, 54.0]
const COLINAS_PERTO := ["fundo/colinas_perto", 0.45, 0.55, 22.0]
## Nuvens: [arte, deslocamento x dentro do periodo, y na tela].
const NUVENS_LONGE := [["fundo/nuvem_pequena", 0.0, 34.0], ["fundo/nuvem_media", 150.0, 20.0],
	["fundo/nuvem_pequena", 310.0, 50.0]]
const NUVENS_PERTO := [["fundo/nuvem_grande", 40.0, 58.0], ["fundo/nuvem_media", 300.0, 82.0]]
const TORRES := ["fundo/torre_muito_longe", "fundo/torre_longe", "fundo/torre_media",
	"fundo/torre_perto"]
## Quanto da base da torre fica escondido atras das colinas (px acima da base da tela).
const TORRE_BASE := [96.0, 92.0, 82.0, 62.0]
## Janela da torre por dentro, por andar: onde comeca o verde la embaixo (px a partir do topo
## do vidro, que tem 46 px; 99 = sem chao) e onde fica a faixa de nuvens (-1 = nenhuma).
const JANELA_CHAO := [28.0, 36.0, 43.0, 99.0, 99.0]
const JANELA_NUVEM := [-1.0, -1.0, 16.0, 30.0, 36.0]
## Vista pela janela pintada (fundo/janela_vista.png, tools/arte/revisao_11_fundos.py): 5 quadros
## de 24x46, um por andar, com o ceu transparente. As linhas [y0, y1) de JANELA_FAIXA emendam na
## horizontal (so nuvem, com linha vazia em cima e embaixo) e rolam 1 px a cada JANELA_ROLA_MS.
## Sem a peca, o lado de fora volta a ser desenhado com retangulos (_draw_lado_de_fora_reserva).
const JANELA_VISTA := "fundo/janela_vista"
const JANELA_VISTA_TAM := Vector2(24.0, 46.0)
const JANELA_FAIXA := [[5.0, 10.0], [9.0, 14.0], [13.0, 19.0], [9.0, 12.0], [11.0, 13.0]]
const JANELA_ROLA_MS := 400.0
## Estrelas da janela a noite: piscam alternando estas duas cores da paleta (sem alfa).
const ESTRELA_CORES := [Color("#ffffff"), Color("#8b9bb4")]
const ESTRELA_PISCA_MS := 700.0

## Ritmo das animacoes do fundo (quadros por segundo; tiras de 16 quadros).
const BANDEIRA_FPS := 8.0
const PASSARO_FPS := 16.0
## Passarinho distante (fundo/passaro.png: 16 quadros de 8x8, origem no centro).
const PASSARO_ARTE := "fundo/passaro"
## Estandarte da parede (fundo/bandeira.png): quadros de 20x44 lado a lado (1 = parado).
const BANDEIRA_ARTE := "fundo/bandeira"
const BANDEIRA_LARGURA := 20.0

# --- por dentro da torre
const FUNDO_FATOR := 0.5  # a parede anda na metade da velocidade da camera
const COLUNA_FATOR := 0.72
const CELULA := Vector2(160.0, 144.0)  # uma janela (e um estandarte em celula sim, celula nao)
const COLUNA_PASSO := 224.0
const LUZ_JANELA := [Color(0.9, 0.95, 1.0), Color(0.9, 0.95, 1.0), Color(1.0, 0.92, 0.8),
	Color(1.0, 0.78, 0.7), Color(0.7, 0.8, 1.0), Color(0.86, 0.95, 0.86)]
const AMBIENTE_TORRE := [Color(0.72, 0.72, 0.86), Color(0.72, 0.72, 0.86), Color(0.7, 0.68, 0.82),
	Color(0.66, 0.62, 0.8), Color(0.6, 0.62, 0.85), Color(0.64, 0.7, 0.74)]

## Tempo proprio (para de contar quando o jogo pausa; as nuvens nao "pulam" ao despausar).
var _time_ms := 0.0
var _base_cor := {}
## Pecas extras em uso (do 'tema', ou do tema seguinte no filho).
var _pecas: Array = []
## Este no e o filho que desenha o tema seguinte (nao cria outro filho nem ilumina).
var _eh_seguinte := false
var _seguinte = null  # (sem tipo: os metodos sao deste script)
## 0..1 (em degraus de 1/16): quanto do tema seguinte ja aparece.
var progresso_tema := 0.0
## Alcance da transicao nesta fase (px; < 0 = ainda nao medido, ver _progresso_da_transicao).
var _alcance := -1.0
## Luz ambiente propria do tema (campo "luz" de TEMAS; alfa 0 = usa a da hora).
var _luz_tema := Color(0, 0, 0, 0)
## TEMA ANTERIOR (comeco da fase ao ar livre): o filho "TemaAnterior" (este mesmo script) desenha
## o tema anterior por cima, dentro do filho "RecorteAnterior" (tambem este script, so desenha o
## retangulo da tela a esquerda da fachada) com clip_children: cada pixel a esquerda da fachada
## e do lado de fora, a direita e do lado de dentro, sem quadriculado nem fade.
var _eh_anterior := false
var _eh_recorte := false
var _anterior = null  # (sem tipo: os metodos sao deste script)
var _recorte: Node2D = null
## X do mundo da fachada, no filho TemaAnterior e no RecorteAnterior.
var _fachada_x := -1.0


func _ready() -> void:
	if _eh_seguinte or _eh_anterior or _eh_recorte:
		return
	add_to_group("luz")
	if tema > 0 and tema < TEMAS.size():
		_pecas = (TEMAS[tema]["pecas"] as Array).duplicate()
	if tema_seguinte > 0 and tema_seguinte < TEMAS.size() and transicao > 0.0:
		var f := _filho_do_tema(tema_seguinte, "TemaSeguinte")
		f.set("_eh_seguinte", true)
		f.material = PixelFx.material_dither()
		f.modulate.a = 0.0
		f.visible = false
		_seguinte = f
		add_child(f)
	if tema_anterior > 0 and tema_anterior < TEMAS.size() and anterior_ate > 0.0:
		var r: Node2D = (get_script() as GDScript).new()
		r.set("_eh_recorte", true)
		r.set("_fachada_x", anterior_ate)
		r.name = "RecorteAnterior"
		r.clip_children = CanvasItem.CLIP_CHILDREN_ONLY
		var a := _filho_do_tema(tema_anterior, "TemaAnterior")
		a.set("_eh_anterior", true)
		a.set("_fachada_x", anterior_ate)
		r.add_child(a)
		_anterior = a
		_recorte = r
		add_child(r)


## Filho que desenha o tema t (TEMAS) com este mesmo script.
func _filho_do_tema(t_idx: int, nome: String) -> Node2D:
	var t: Dictionary = TEMAS[t_idx]
	var f: Node2D = (get_script() as GDScript).new()
	f.name = nome
	f.set("cenario", t["cenario"])
	f.set("hora", t["hora"])
	f.set("mostrar_torre", t["torre"])
	f.set("torre_distancia", t["dist"])
	f.set("andar", t["andar"])
	f.set("mostrar_celeiro", false)
	f.set("_pecas", (t["pecas"] as Array).duplicate())
	if t.has("luz"):
		f.set("_luz_tema", t["luz"])
	return f


## Fracao da tela (0..1) a esquerda da fachada, do lado de fora (0 sem tema anterior).
func fracao_anterior() -> float:
	if _anterior == null:
		return 0.0
	return clampf((anterior_ate - Game.cam_pos.x) / maxf(1.0, Game.view_size.x), 0.0, 1.0)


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


## Distancia do meio da tela ate a placa de saida -> 0..1 em 16 degraus (o quadriculado tem 16).
## A mudanca comeca a 'transicao' px da placa, mas nunca antes de o pato sair do ponto inicial:
## em sala pequena (ou vertical, com a placa perto em linha reta) o alcance encolhe para 85% da
## distancia do meio da tela no comeco ate a placa, e a fase sempre comeca no proprio tema.
func _progresso_da_transicao() -> float:
	if not is_inside_tree():
		return 0.0
	var ex := get_tree().get_first_node_in_group("exit") as Node2D
	if ex == null:
		return 0.0
	# a placa costuma ficar perto da borda da sala, onde a camera para: mede ate o ponto mais
	# perto dela aonde o meio da tela chega (assim, parado na placa, a paisagem ja mudou toda)
	var vs: Vector2 = preload("res://scripts/nucleo/camera.gd").view_size()
	var alvo := _meio_da_tela_em(ex.global_position + Vector2(0.0, Game.camera_offset_y), vs)
	if _alcance < 0.0:
		var p = get_tree().get_first_node_in_group("player")  # (sem tipo: metodo do player.gd)
		if p == null:
			return 0.0
		var ini: Vector2 = p.ponto_inicial() if p.has_method("ponto_inicial") else p.global_position
		# meio da tela no comeco (a camera centra o pato, presa nos limites da sala)
		var d0 := _meio_da_tela_em(ini + Vector2(0.0, Game.camera_offset_y), vs).distance_to(alvo)
		_alcance = maxf(TRANSICAO_PERTO + 32.0, minf(transicao, d0 * 0.85))
	var meio: Vector2 = Game.cam_pos + Game.view_size * 0.5
	var d := meio.distance_to(alvo)
	var k := clampf((_alcance - d) / maxf(1.0, _alcance - TRANSICAO_PERTO), 0.0, 1.0)
	return floorf(k * 16.0) / 16.0


## Meio da tela com a camera centrada em p, presa nos limites da sala.
static func _meio_da_tela_em(p: Vector2, vs: Vector2) -> Vector2:
	var cx := clampf(p.x - vs.x * 0.5, 0.0, maxf(0.0, float(Game.room_width) - vs.x))
	var cy := clampf(p.y - vs.y * 0.5, 0.0, maxf(0.0, float(Game.room_height) - vs.y))
	return Vector2(cx, cy) + vs * 0.5


static func _cor(hex: int) -> Color:
	return Color8((hex >> 16) & 0xff, (hex >> 8) & 0xff, hex & 0xff)


## 1 pixel do jogo = 1 pixel da arte: as camadas param sempre na grade.
static func _grade(v: float) -> float:
	return floorf(v)


## A fase tem esta peca no proprio tema ("brejo", "estrada", ...)? (ambiente.gd e plataforma.gd
## perguntam "brejo" para escolher os detalhes e o tileset.)
func tem_peca(nome: String) -> bool:
	if _pecas.is_empty() and tema > 0 and tema < TEMAS.size() and not _eh_seguinte:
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
	var c: Color = AMBIENTE_TORRE[hora] if cenario == 1 else HORAS[hora]["ambiente"]
	if _luz_tema.a > 0.0:
		c = Color(_luz_tema, 1.0)
	var k_ant := fracao_anterior()
	if k_ant > 0.0:
		# no comeco ao ar livre, a luz do lado de fora conforme a parte da tela do lado de fora
		c = c.lerp(_anterior.luz_ambiente(), k_ant)
	if _seguinte != null and progresso_tema > 0.0:
		c = c.lerp(_seguinte.luz_ambiente(), progresso_tema)
	return c


func _draw() -> void:
	var vx := floorf(Game.cam_pos.x)
	var vy := floorf(Game.cam_pos.y)
	var vw: float = Game.view_size.x
	var vh: float = Game.view_size.y
	if _eh_recorte:
		# mascara do clip_children: a parte da tela a esquerda da fachada
		var fx := minf(floorf(_fachada_x), vx + vw)
		if fx > vx:
			draw_rect(Rect2(vx, vy, fx - vx, vh), Color(1, 1, 1))
		return
	if cenario == 1:
		_draw_tower_inside(vx, vy, vw, vh)
		return
	var h: Dictionary = HORAS[hora]
	var tinta: Color = h["tinta"]
	_draw_sky(vx, vy, vw, vh, h["ceu"])
	if h["astro"] == "lua":
		_draw_stars(vx, vy, vw, vh)
	_draw_astro(vx, vy, vw, vh, h)
	var brejo := "brejo" in _pecas and Sprites.has_art(BREJO_LONGE[0])
	_draw_clouds(NUVENS_LONGE, vx, vy, vw, 0.04, 0.003, 420.0, h["nuvem"].lerp(tinta, 0.35))
	_draw_strip(MONTANHAS, vx, vy, vw, vh, tinta)
	if brejo:
		_draw_nevoa(vx, vy, vw, vh, NEVOA_LONGE, tinta)
	_draw_clouds(NUVENS_PERTO, vx, vy, vw, 0.08, 0.006, 520.0, h["nuvem"])
	if mostrar_torre:
		_draw_tower(vx, vy, vw, vh, tinta)
	if brejo:
		_draw_strip(BREJO_LONGE, vx, vy, vw, vh, tinta)
		_draw_nevoa(vx, vy, vw, vh, NEVOA_MEIO, tinta)
		_draw_vagalumes(vx, vy, vw, vh, VAGALUMES_LONGE)
	elif "agua_longe" in _pecas:
		_draw_agua_longe(vx, vy, vw, vh, tinta)
	else:
		_draw_strip(COLINAS_LONGE, vx, vy, vw, vh, tinta)
	if "arvores_mortas" in _pecas:
		_draw_arvores_mortas(vx, vy, vw, vh, tinta)
	if not brejo:
		_draw_birds(vx, vy, vw)
	# parede da torre: no tema principal fica atras da margem do brejo; no filho do tema seguinte
	# vai por ultimo (abaixo), para cobrir a margem, a nevoa e os vaga-lumes de perto na placa;
	# se a proxima fase comeca ao ar livre (comeco_seguinte), fica atras da margem como no
	# TemaAnterior dela
	var parede_por_ultimo := _eh_seguinte and _comeco_seguinte() < 0.0
	if "torre_enorme" in _pecas and not parede_por_ultimo:
		_draw_torre_enorme(vx, vy, vw, vh, tinta)
	if brejo:
		_draw_strip(BREJO_PERTO, vx, vy, vw, vh, tinta)
		_draw_nevoa(vx, vy, vw, vh, NEVOA_PERTO, tinta)
		_draw_vagalumes(vx, vy, vw, vh, VAGALUMES_PERTO)
	else:
		_draw_strip(COLINAS_PERTO, vx, vy, vw, vh, tinta)
	if "estrada" in _pecas:
		_draw_estrada(vx, vy, vw, vh, tinta)
	if mostrar_celeiro:
		_draw_celeiro(vx, vy, vw, vh, tinta)
	if "torre_enorme" in _pecas and parede_por_ultimo:
		# sem a tinta verde do brejo: na placa, os tijolos ficam iguais aos do Corredor (fase4), que
		# a luz ambiente propria do tema ("luz" = Corredor, hora 3) escurece do mesmo jeito
		_draw_torre_enorme(vx, vy, vw, vh, Color(1, 1, 1))


func _draw_sky(vx: float, vy: float, vw: float, vh: float, ceu: Array) -> void:
	for i in FAIXAS.size():
		var y0 := floorf(vh * FAIXAS[i])
		var y1 := vh if i == FAIXAS.size() - 1 else floorf(vh * FAIXAS[i + 1])
		draw_rect(Rect2(vx, vy + y0, vw, y1 - y0), _cor(ceu[i]))


func _draw_stars(vx: float, vy: float, vw: float, vh: float) -> void:
	for i in 46:
		var sx := float((i * 97 + 31) % int(vw))
		var sy := float((i * 53 + 17) % int(vh * 0.6))
		var on := int(_time_ms / 600.0 + i * 3) % 5 != 0
		var s := 1.0
		draw_rect(Rect2(vx + sx, vy + sy, s, s), Color.WHITE if on else Color("#8b9bb4"))  # pisca trocando de cor da paleta, sem alfa


func _draw_astro(vx: float, vy: float, vw: float, vh: float, h: Dictionary) -> void:
	var pos: Vector2 = h["pos"]
	var c := Vector2(vx + floorf(vw * pos.x), vy + floorf(vh * pos.y))
	# o disco fica sempre acima do pico mais alto das montanhas (elas sobem e descem com o
	# parallax vertical): sem sol "se pondo" atras de um pico ao meio-dia. So o sol do
	# entardecer fica baixo de proposito, atras dos morros.
	if h.get("sobre_morros", true):
		var tam := Sprites.art_size(MONTANHAS[0])
		var topo := _layer_base(vy, vh, MONTANHAS[2], MONTANHAS[3]) - tam.y + _topo_arte(MONTANHAS[0])
		# disco do sol: c.y - 11 a c.y + 10; da lua: c.y - 10 a c.y + 11
		c.y = minf(c.y, _grade(topo) - (12.0 if h["astro"] == "lua" else 11.0))
	if h["astro"] == "lua":
		Sprites.draw_art(self, "fundo/lua", c.x - 16.0, c.y - 16.0)
	else:
		var quadro := int(_time_ms / 220.0) % 16
		Sprites.draw_art(self, "fundo/sol", c.x - 24.0, c.y - 24.0, quadro, 16, h["astro_tinta"])


## Fileira de nuvens que se repete a cada 'periodo' px e anda sozinha com o vento.
func _draw_clouds(lista: Array, vx: float, vy: float, vw: float, fator: float, vento: float,
		periodo: float, cor: Color) -> void:
	var x0 := vx - fposmod(vx * fator + _time_ms * vento, periodo) - periodo
	while x0 < vx + vw:
		for n: Array in lista:
			Sprites.draw_art(self, n[0], _grade(x0 + n[1]), vy + n[2], 0, 1, cor)
		x0 += periodo


## Tira de morros que se repete na horizontal. camada = [arte, fator x, fator y, altura].
func _draw_strip(camada: Array, vx: float, vy: float, vw: float, vh: float, cor: Color) -> void:
	var tam := Sprites.art_size(camada[0])
	var base := _layer_base(vy, vh, camada[2], camada[3])
	var x := vx - fposmod(vx * camada[1], tam.x)
	while x < vx + vw:
		Sprites.draw_art(self, camada[0], _grade(x), _grade(base - tam.y), 0, 1, cor)
		x += tam.x
	# abaixo da tira, a cor da base dela (salas altas mostram mais do morro)
	var fundo := vy + vh - base
	if fundo > 0.0:
		draw_rect(Rect2(vx, _grade(base), vw, fundo + 1.0), _base_color(camada[0]) * cor)


## Cor da ultima linha da tira (lida uma vez so).
func _base_color(arte: String) -> Color:
	if not _base_cor.has(arte):
		var t := Sprites.art(arte)
		_base_cor[arte] = t.get_image().get_pixel(0, t.get_height() - 1)
	return _base_cor[arte]


## Primeira linha com pixel da arte (o pico mais alto de uma tira de morros), lida uma vez so.
func _topo_arte(arte: String) -> float:
	var chave := arte + "#topo"
	if not _base_cor.has(chave):
		_base_cor[chave] = float(Sprites.art(arte).get_image().get_used_rect().position.y)
	return _base_cor[chave]


## Y da base de uma camada: 'acima' px acima da base da tela quando a camera esta no fundo da
## sala; conforme a camera sobe, a camada desce mais devagar que o mundo (fator_y).
func _layer_base(vy: float, vh: float, fator_y: float, acima: float) -> float:
	return vy + vh - acima + (Game.room_height - vh - vy) * fator_y


## Torre ao longe: perto da borda direita no inicio da fase, 90 px mais para o meio no fim.
func _draw_tower(vx: float, vy: float, vw: float, vh: float, cor: Color) -> void:
	var arte: String = TORRES[torre_distancia]
	if not Sprites.has_art(arte):
		return
	var tam := Sprites.art_size(arte)
	var progress := clampf(vx / maxf(1.0, Game.room_width - vw), 0.0, 1.0)
	var cx := floorf(vx + vw - 34.0 - 90.0 * progress)
	var base := _layer_base(vy, vh, COLINAS_LONGE[2], TORRE_BASE[torre_distancia])
	Sprites.draw_art(self, arte, cx - tam.x * 0.5, _grade(base - tam.y), 0, 1, cor)


## Bandinhos de passaros ao longe cruzando o ceu (de tempos em tempos).
func _draw_birds(vx: float, vy: float, vw: float) -> void:
	var now := _time_ms
	var period := 14000.0
	var col := _cor(0x3a4466) if hora < 4 else _cor(0x181425)
	var arte := Sprites.has_art(PASSARO_ARTE)
	for flock in 2:
		var t := fposmod(now + flock * 6100.0, period) / period  # 0..1 atravessando a tela
		var bx := vx - 40.0 + t * (vw + 80.0)
		var by := vy + 26.0 + flock * 18.0 + sin(now * 0.001 + flock) * 4.0
		for i in 3:
			var px := floorf(bx - i * 9.0)
			var py := floorf(by + absf(i - 1) * 4.0 + (i % 2) * 2.0)
			if arte:
				# cada passaro com a batida de asas defasada (nada de bando batendo junto)
				var q := posmod(int(now * PASSARO_FPS / 1000.0) + i * 5 + flock * 7, 16)
				Sprites.draw_art(self, PASSARO_ARTE, px - 4.0, py - 4.0, q, 16)
				continue
			var up := int(now / 180.0 + i) % 2 == 0
			var wy := py - 1.0 if up else py + 1.0
			draw_rect(Rect2(px - 2, wy, 2, 1), col)
			draw_rect(Rect2(px + 1, wy, 2, 1), col)
			draw_rect(Rect2(px, py, 1, 1), col)


# ------------------------------------------------- pecas dos temas (ceu aberto)
## Estrada: 3 linhas de terra batida a ESTRADA_FUNDO px abaixo da crista das colinas de perto.
const ESTRADA_FUNDO := 7.0
const COR_TERRA_LUZ := 0xe4a672
const COR_TERRA := 0xb86f50
const COR_TERRA_SOMBRA := 0x733e39
## Lago ao longe: a margem de cima fica AGUA_ACIMA px acima da base da tela (com a camera no
## fundo da sala), cobrindo o pe das montanhas e o da torre media/perto.
const AGUA_ACIMA := 86.0
const AGUA_FATOR_Y := 0.3
## Arvores secas: camada entre as colinas de longe e as de perto.
const ARVORE_FATOR := 0.35
const ARVORE_PERIODO := 172.0
const ARVORE_ACIMA := 40.0
## Silhueta de arvore seca: retangulos [x, y, largura, altura] a partir do pe.
const ARVORES_SECAS := [
	[[-1, -34, 3, 34], [-6, -26, 5, 1], [-7, -30, 1, 4], [2, -20, 6, 1], [7, -25, 1, 5],
		[-3, -38, 1, 4], [1, -40, 1, 6]],
	[[-1, -26, 2, 26], [1, -18, 5, 1], [5, -23, 1, 5], [-5, -14, 4, 1], [-5, -19, 1, 5],
		[0, -30, 1, 4]],
]
## Torre enorme (pantano -> torre): fator da camada e onde fica a beira esquerda (fracao da tela)
## com o meio da tela na placa.
const TORRE_ENORME_FATOR := 0.3
const TORRE_ENORME_BEIRA := 0.5

## Brejo: tiras no lugar das colinas (mesmas velocidades e alturas delas, para a torre ao fundo
## continuar com o pe escondido), nevoa e vaga-lumes.
const BREJO_LONGE := ["fundo/brejo_longe", 0.25, 0.3, 54.0]
const BREJO_PERTO := ["fundo/brejo_perto", 0.45, 0.55, 22.0]
## Faixas de nevoa (fundo/nevoa.png, 128x16 que emenda dos lados): [fator x, fator y, px acima da
## base da tela (meio da faixa), vento (px/s)]. A de perto passa na frente do pe da margem.
const NEVOA_ARTE := "fundo/nevoa"
const NEVOA_LONGE := [0.1, 0.15, 92.0, 2.0]
const NEVOA_MEIO := [0.3, 0.35, 52.0, 4.0]
const NEVOA_PERTO := [0.5, 0.6, 12.0, 7.0]
## Vaga-lumes do fundo: [fator x, fator y, faixa de altura (px acima da base da tela: de, ate),
## quantos por periodo de 384 px]. Piscam trocando entre duas cores da paleta e somem (sem alfa).
const VAGALUMES_LONGE := [0.3, 0.35, 40.0, 90.0, 7]
const VAGALUMES_PERTO := [0.5, 0.6, 10.0, 60.0, 9]
const VAGALUME_CORES := [Color("#fee761"), Color("#feae34")]


## Primeira linha opaca de cada coluna da arte (a crista de uma tira de morros), lida uma vez.
func _cristas(arte: String) -> PackedInt32Array:
	var chave := arte + "#cristas"
	if not _base_cor.has(chave):
		var img := Sprites.art(arte).get_image()
		var out := PackedInt32Array()
		out.resize(img.get_width())
		for x in img.get_width():
			var topo := img.get_height()
			for y in img.get_height():
				if img.get_pixel(x, y).a > 0.5:
					topo = y
					break
			out[x] = topo
		_base_cor[chave] = out
	return _base_cor[chave]


## Linha da estrada sobre as colinas de perto: a crista sem as moitas (o ponto mais baixo numa
## janela de +-ESTRADA_JANELA colunas) e depois suavizada (media de +-ESTRADA_SUAVE), para a
## estrada nao subir nos arbustos nem virar degraus soltos nas encostas. Lida uma vez.
const ESTRADA_JANELA := 16
const ESTRADA_SUAVE := 10


func _trilho_estrada(arte: String) -> PackedInt32Array:
	var chave := arte + "#estrada"
	if not _base_cor.has(chave):
		var cristas := _cristas(arte)
		var n := cristas.size()
		var baixo := PackedInt32Array()
		baixo.resize(n)
		for x in n:
			var m := 0
			for d in range(-ESTRADA_JANELA, ESTRADA_JANELA + 1):
				m = maxi(m, cristas[posmod(x + d, n)])
			baixo[x] = m
		var out := PackedInt32Array()
		out.resize(n)
		for x in n:
			var soma := 0
			for d in range(-ESTRADA_SUAVE, ESTRADA_SUAVE + 1):
				soma += baixo[posmod(x + d, n)]
			out[x] = roundi(float(soma) / float(ESTRADA_SUAVE * 2 + 1))
		_base_cor[chave] = out
	return _base_cor[chave]


func _draw_estrada(vx: float, vy: float, vw: float, vh: float, cor: Color) -> void:
	var arte: String = COLINAS_PERTO[0]
	var tam := Sprites.art_size(arte)
	var cristas := _trilho_estrada(arte)
	var base := _grade(_layer_base(vy, vh, COLINAS_PERTO[2], COLINAS_PERTO[3]))
	var x0 := _grade(vx - fposmod(vx * COLINAS_PERTO[1], tam.x))
	var luz := _cor(COR_TERRA_LUZ) * cor
	var meio := _cor(COR_TERRA) * cor
	var sombra := _cor(COR_TERRA_SOMBRA) * cor
	for i in int(vw) + 1:
		var sx := vx + i
		var col := posmod(int(sx - x0), int(tam.x))
		if cristas[col] >= int(tam.y) - 4:
			continue
		var y := base - tam.y + cristas[col] + ESTRADA_FUNDO
		# degrau de mais de 1 px para a coluna anterior: emenda com terra para nao abrir buraco
		var antes: int = cristas[posmod(col - 1, int(tam.x))]
		var salto := float(antes - cristas[col])
		if absf(salto) > 1.0:
			var y0 := minf(y, y + salto)
			draw_rect(Rect2(sx, y0, 1.0, absf(salto) + 1.0), meio)
		draw_rect(Rect2(sx, y, 1.0, 1.0), luz)
		draw_rect(Rect2(sx, y + 1.0, 1.0, 1.0), meio)
		draw_rect(Rect2(sx, y + 2.0, 1.0, 1.0), sombra)


func _draw_agua_longe(vx: float, vy: float, vw: float, vh: float, cor: Color) -> void:
	var topo := _grade(_layer_base(vy, vh, AGUA_FATOR_Y, AGUA_ACIMA))
	var fundo := vy + vh - topo
	if fundo <= 0.0:
		return
	draw_rect(Rect2(vx, topo, vw, fundo + 1.0), _cor(0x0099db) * cor)
	draw_rect(Rect2(vx, topo, vw, 1.0), _cor(0xc0cbdc) * cor)  # brilho da margem de la
	draw_rect(Rect2(vx, topo + 1.0, vw, 1.0), _cor(0x2ce8f5) * cor)
	# reflexos: tracinhos que piscam trocando de cor (sem alfa), andando devagar
	var passo := 0
	for linha: float in [5.0, 11.0, 18.0, 26.0, 35.0]:
		passo += 1
		var desl := fposmod(vx * (AGUA_FATOR_Y + 0.05 * passo) + _time_ms * 0.004 * passo, 48.0)
		var x := vx - desl
		var n := 0
		while x < vx + vw:
			var on := posmod(int(_time_ms / 500.0) + n + passo, 3) != 0
			var c := _cor(0xffffff) if on else _cor(0x2ce8f5)
			draw_rect(Rect2(_grade(x + (n * 17) % 23), topo + linha, 4.0 + float(n % 3), 1.0), c * cor)
			x += 48.0
			n += 1


func _draw_arvores_mortas(vx: float, vy: float, vw: float, vh: float, cor: Color) -> void:
	var pe := _grade(_layer_base(vy, vh, COLINAS_LONGE[2], ARVORE_ACIMA))
	var c := _cor(0x3e2731) * cor
	var desloc := [12.0, 70.0, 131.0]
	var afunda := [0.0, 6.0, 2.0]
	var x := vx - fposmod(vx * ARVORE_FATOR, ARVORE_PERIODO) - ARVORE_PERIODO
	while x < vx + vw + ARVORE_PERIODO:
		for k in 3:
			var forma: Array = ARVORES_SECAS[k % 2]
			var bx := _grade(x + desloc[k])
			var by: float = pe + afunda[k]
			for r: Array in forma:
				draw_rect(Rect2(bx + r[0], by + r[1], r[2], r[3]), c)
		x += ARVORE_PERIODO


## Parede da torre, enorme, do lado direito: chega mais perto conforme o pato chega na placa.
## Desenhada pelo filho do tema seguinte (fim do brejo -> torre), a parede entra pela direita
## junto com o quadriculado e, na placa (progresso 1), cobre a tela inteira: o fim da fase fica
## com a mesma parede de tijolos do comeco da fase seguinte, por dentro da torre. Com
## comeco_seguinte (a proxima fase comeca ao ar livre, ex.: fase3 -> fase4), na placa ela para
## onde o TemaAnterior da proxima fase a desenha no primeiro quadro: o fim e o comeco iguais.
func _draw_torre_enorme(vx: float, vy: float, vw: float, vh: float, cor: Color) -> void:
	var falta := 0.0
	if _eh_anterior:
		# comeco da fase ao ar livre: a parede cresce atras da fachada (a torre onde o pato entra)
		falta = _fachada_x - (vx + vw * 0.5)
	elif is_inside_tree():
		var ex := get_tree().get_first_node_in_group("exit") as Node2D
		if ex != null:
			falta = ex.global_position.x - (vx + vw * 0.5)
	var beira := _grade(vx + _beira_torre_enorme(vw, falta))
	var pai := get_parent()
	if _eh_seguinte and pai != null and "progresso_tema" in pai:
		var k: float = pai.progresso_tema
		var fim := _comeco_seguinte()
		if fim >= 0.0:
			# para onde o TemaAnterior da proxima fase a desenha no primeiro quadro dela (falta =
			# fachada na tela - meio da tela); entra pela direita (a coluna sobra 14 px a esquerda)
			var de := vw + 14.0
			var ate := _beira_torre_enorme(vw, fim - vw * 0.5)
			beira = _grade(vx + de + (ate - de) * k)
		else:
			beira = _grade(vx + (vw + 30.0) * (1.0 - k) - 30.0)
	if beira >= vx + vw:
		return
	var y := vy - fposmod(vy * 0.5, 64.0)
	while y < vy + vh:
		var x := beira
		while x < vx + vw:
			Sprites.draw_art(self, "fundo/parede", x, y, 0, 1, cor)
			x += 64.0
		Sprites.draw_art(self, "fundo/coluna", beira - 14.0, y, 0, 1, cor)
		y += 64.0
	# janela acesa (a noite) no alto da parede
	var jx := beira + 64.0
	if jx + 18.0 < vx + vw:
		var jy := _grade(vy + vh * 0.32)
		draw_rect(Rect2(jx - 12.0, jy - 22.0, 24.0, 46.0), _cor(0xfeae34) * cor)
		draw_rect(Rect2(jx - 12.0, jy + 6.0, 24.0, 18.0), _cor(0xf77622) * cor)
		Sprites.draw_art(self, "fundo/janela", jx - 18.0, jy - 30.0, 0, 1, cor)


## X na tela (px) da beira esquerda da parede enorme, com a placa (ou a fachada) a 'falta' px do
## meio da tela.
static func _beira_torre_enorme(vw: float, falta: float) -> float:
	return vw * TORRE_ENORME_BEIRA + maxf(-vw * 0.3, falta * TORRE_ENORME_FATOR)


## comeco_seguinte do Parallax principal (no filho TemaSeguinte, o do pai); < 0 = nao usa.
func _comeco_seguinte() -> float:
	if not _eh_seguinte:
		return -1.0
	var pai := get_parent()
	if pai == null or not ("comeco_seguinte" in pai):
		return -1.0
	return float(pai.get("comeco_seguinte"))


## Faixa de nevoa em quadriculado rolando com o vento. n = [fator x, fator y, acima, vento].
func _draw_nevoa(vx: float, vy: float, vw: float, vh: float, n: Array, cor: Color) -> void:
	if not Sprites.has_art(NEVOA_ARTE):
		return
	var tam := Sprites.art_size(NEVOA_ARTE)
	var meio := _layer_base(vy, vh, n[1], n[2])
	var y := _grade(meio - tam.y * 0.5)
	if y > vy + vh or y + tam.y < vy:
		return
	var x := vx - fposmod(vx * float(n[0]) + _time_ms * 0.001 * float(n[3]), tam.x)
	while x < vx + vw:
		Sprites.draw_art(self, NEVOA_ARTE, _grade(x), y, 0, 1, cor)
		x += tam.x


## Vaga-lumes piscando no ar do brejo (1 px, cores da paleta, presos a camada).
## v = [fator x, fator y, de, ate, quantos por 384 px].
func _draw_vagalumes(vx: float, vy: float, vw: float, vh: float, v: Array) -> void:
	var periodo := 384.0
	var base := _layer_base(vy, vh, v[1], 0.0)
	var x0 := vx - fposmod(vx * float(v[0]), periodo)
	var n: int = v[4]
	while x0 < vx + vw:
		for i in n:
			var semente := i * 7 + 3
			var t := _time_ms * 0.001 + semente * 1.3
			var pisca := sin(t * 2.1 + semente)
			if pisca < -0.2:
				continue
			var px := x0 + fposmod(semente * 53.0 + sin(t * 0.4) * 10.0, periodo)
			var alto := lerpf(float(v[2]), float(v[3]), fposmod(semente * 0.37, 1.0))
			var py := base - alto + sin(t * 0.9) * 4.0
			if px < vx or px >= vx + vw:
				continue
			var cor: Color = VAGALUME_CORES[0] if pisca > 0.4 else VAGALUME_CORES[1]
			draw_rect(Rect2(_grade(px), _grade(py), 1.0, 1.0), cor)
		x0 += periodo


# ------------------------------------------------- celeiro ao fundo
## Arte do celeiro de fundo (tools/arte/cenario.py: menor e um tom mais apagado que o do jogo,
## para ler como "perto, mas atras"). Enquanto ela nao foi gravada, usa o celeiro do jogo.
const CELEIRO_ARTE := "cenario/celeiro_fundo"
const CELEIRO_ARTE_RESERVA := "cenario/celeiro"
## Velocidade da camada do celeiro: entre as colinas de perto (0.45) e o mundo (1.0).
const CELEIRO_FATOR := 0.78
## Px do pe do celeiro escondidos atras do chao, no ponto mais baixo do chao embaixo dele.
const CELEIRO_AFUNDA := 4.0
## Fracao minima da altura do celeiro que precisa aparecer acima do chao.
const CELEIRO_VISIVEL := 0.55
## Passo da busca do lugar (px de camera) e da leitura do chao (px do mundo).
const CELEIRO_PASSO := 8.0

## [x da camera com o celeiro no meio da tela, y do pe no mundo]; [] = sem celeiro nesta fase;
## null = ainda nao escolhido (espera o terreno da fase existir).
var _celeiro: Variant = null
var _chao_cache := {}


func _celeiro_arte() -> String:
	return CELEIRO_ARTE if Sprites.has_art(CELEIRO_ARTE) else CELEIRO_ARTE_RESERVA


## X na tela do canto esquerdo do celeiro (inteiro: 1 px do jogo) com a camera em vx.
static func _celeiro_x_tela(cam_meio: float, vx: float, vw: float, w: float) -> float:
	return floorf(vw * 0.5 - w * 0.5 + (cam_meio - vx) * CELEIRO_FATOR)


## Camera em que o celeiro aparece (de -> ate): fora dessa faixa ele esta fora da tela.
static func _celeiro_alcance(vw: float, w: float) -> float:
	return (vw + w) * 0.5 / CELEIRO_FATOR


func _draw_celeiro(vx: float, vy: float, vw: float, vh: float, cor: Color) -> void:
	var c := celeiro_lugar()
	if c.is_empty():
		return
	var arte := _celeiro_arte()
	var tam := Sprites.art_size(arte)
	var x := _celeiro_x_tela(c[0], vx, vw, tam.x)
	var y: float = c[1] - tam.y
	if x >= vw or x + tam.x <= 0.0 or y >= vy + vh or c[1] <= vy:
		return
	Sprites.draw_art(self, arte, vx + x, y, 0, 1, cor)


## Lugar do celeiro desta fase ([] = nenhum). Escolhido uma vez, quando o terreno ja existe.
func celeiro_lugar() -> Array:
	if not mostrar_celeiro:
		return []
	if _celeiro == null:
		_celeiro = _escolhe_celeiro()
	return _celeiro if _celeiro != null else []


## Topo do chao firme na coluna x do mundo: o solido que vem de baixo da sala sem buraco (as
## plataformas soltas no ar nao contam); um lago conta pela superficie (o fundo dele e opaco,
## na frente do parallax). INF = buraco (o pe do celeiro apareceria).
func _chao_em(x: float) -> float:
	var chave := int(x)
	if _chao_cache.has(chave):
		return _chao_cache[chave]
	var topo := INF
	var y := float(Game.room_height) - 8.0
	while y > 0.0 and _bate(Rect2(x, y, 1.0, 1.0)):
		topo = floorf(y / 16.0) * 16.0
		y -= 16.0
	if is_inside_tree():
		for a in get_tree().get_nodes_in_group("agua"):
			if a is Node2D and a.get("tiles_w") != null:
				var p: Vector2 = (a as Node2D).global_position
				var sup: float = p.y - 16.0 * float(a.tiles_h) + 4.0
				if x >= p.x and x < p.x + 16.0 * float(a.tiles_w):
					topo = minf(topo, sup)
	_chao_cache[chave] = topo
	return topo


## Retangulos (no mundo) do que o celeiro nao deve ficar atras, com o peso de cada um: itens,
## placas de dica, saida e checkpoints (pesam muito: se misturam com ele) e o moinho e as
## arvores do plano do jogo (pesam menos: escondem o celeiro). Arbusto, cerca e junco na
## frente dele sao naturais.
func _celeiro_obstaculos() -> Array:
	var out := []
	for g in ["item", "dica", "exit", "checkpoint", "chave"]:
		for n in get_tree().get_nodes_in_group(g):
			if n is Node2D:
				var p: Vector2 = (n as Node2D).global_position
				out.append([Rect2(p.x - 12.0, p.y - 28.0, 24.0, 30.0), 100.0])
	for n in get_tree().get_nodes_in_group("sombra_cenario"):
		if n is Node2D and n.get("tipo") in [0, 3, 8]:
			var p: Vector2 = (n as Node2D).global_position
			out.append([Rect2(p.x - 32.0, p.y - 96.0, 64.0, 96.0), 30.0])
	return out


## Escolhe a camera em que o celeiro fica no meio da tela: o trecho em que ele aparece inteiro
## sobre chao firme (sem buraco embaixo, mostrando pelo menos CELEIRO_VISIVEL dele), longe da
## arena do chefe, sem itens nem placas na frente e, de preferencia, fora da tela no comeco
## (ele "passa" uma vez). null = o terreno ainda nao existe; [] = nao ha celeiro nesta fase.
func _escolhe_celeiro() -> Variant:
	if cenario != 0 or not is_inside_tree() or Game.room == "menu":
		return []
	var snap := _solidos_fixos()
	if snap.is_empty() or ((snap[0] as Array).is_empty() and (snap[1] as Array).is_empty()):
		return null
	for n in get_tree().get_nodes_in_group("sombra_cenario"):
		if n.get("tipo") == 1:
			return []  # ja ha um celeiro no plano do jogo
	var tam := Sprites.art_size(_celeiro_arte())
	var vw: float = Game.view_size.x
	var vx_max := maxf(0.0, float(Game.room_width) - vw)
	var alcance := _celeiro_alcance(vw, tam.x)
	# as fases da fazenda comecam na beira esquerda; a conta nao usa o pato (ao voltar de um
	# checkpoint ele nasce mais adiante, e o celeiro tem de ficar no mesmo lugar)
	var vx0 := 0.0
	var limite := vx_max + alcance * 0.5
	# faixas de camera da arena do chefe (arena_chefe.gd): la dentro o celeiro nunca aparece.
	# Sem arena na fase, vale o no do chefe (nada de celeiro dali em diante).
	var arenas := celeiro_faixas_proibidas()
	if arenas.is_empty():
		for ch in get_tree().get_nodes_in_group("chefe"):
			if ch is Node2D:
				limite = minf(limite, (ch as Node2D).global_position.x - vw - alcance)
	var obst := _celeiro_obstaculos()
	var candidatos: Array[float] = []
	if celeiro_camera_x >= 0.0:
		candidatos.append(celeiro_camera_x)
	else:
		var c := vx0 + 64.0
		while c <= limite:
			candidatos.append(c)
			c += CELEIRO_PASSO
	var melhor: Array = []
	var melhor_nota := INF
	for c in candidatos:
		if _celeiro_na_arena(c, alcance, arenas):
			continue
		var r := _avalia_celeiro(c, vx0, vx_max, alcance, tam, obst)
		if not r.is_empty() and (r[2] < melhor_nota or celeiro_camera_x >= 0.0):
			melhor_nota = r[2]
			melhor = [r[0], r[1]]
	return melhor


## Faixas [de, ate] do X da camera em que ela esta dentro de uma arena de chefe da fase (grupo
## "arena_chefe", retangulo no mundo): com a arena fechada a camera fica presa ali.
func celeiro_faixas_proibidas() -> Array:
	var out := []
	if not is_inside_tree():
		return out
	var vw: float = Game.view_size.x
	for a in get_tree().get_nodes_in_group("arena_chefe"):
		var r: Variant = a.get("retangulo")
		if r is Rect2:
			var ret: Rect2 = r
			out.append([ret.position.x, maxf(ret.position.x, ret.end.x - vw)])
	return out


## O celeiro centrado na camera 'c' aparece (c - alcance .. c + alcance) com a camera em alguma
## das faixas proibidas? Uma margem de 8 px evita que a borda dele encoste na tela da arena.
static func _celeiro_na_arena(c: float, alcance: float, faixas: Array) -> bool:
	for f: Array in faixas:
		if c - alcance < f[1] + 8.0 and c + alcance > f[0] - 8.0:
			return true
	return false


## [camera, y do pe, nota] do celeiro centrado na camera 'c' (nota menor = melhor), ou [].
func _avalia_celeiro(c: float, vx0: float, vx_max: float, alcance: float, tam: Vector2,
		obst: Array) -> Array:
	var vw: float = Game.view_size.x
	var a := maxf(0.0, c - alcance)
	var b := minf(vx_max, c + alcance)
	# chao embaixo de tudo o que o celeiro cobre enquanto aparece na tela
	var x_ini := a + _celeiro_x_tela(c, a, vw, tam.x) + 2.0
	var x_fim := b + _celeiro_x_tela(c, b, vw, tam.x) + tam.x - 2.0
	var pe := -INF
	var x := x_ini
	while x <= x_fim:
		var g := _chao_em(x)
		if g == INF:
			return []
		pe = maxf(pe, g)
		x += CELEIRO_PASSO
	if pe == -INF:
		return []
	pe += CELEIRO_AFUNDA
	# quanto dele aparece acima do chao com ele no meio da tela
	var topo := pe - tam.y
	var soma := 0.0
	var n := 0
	var x_meio := c + _celeiro_x_tela(c, c, vw, tam.x)
	x = x_meio + 2.0
	while x <= x_meio + tam.x - 2.0:
		soma += clampf((_chao_em(x) - topo) / tam.y, 0.0, 1.0)
		n += 1
		x += CELEIRO_PASSO
	var visivel := soma / maxf(1.0, n)
	if visivel < CELEIRO_VISIVEL:
		return []
	# itens e placas na frente dele (em cinco pontos da passagem)
	var nota := 0.0
	for i in 5:
		var v := lerpf(a, b, i / 4.0)
		var ret := Rect2(v + _celeiro_x_tela(c, v, vw, tam.x), topo, tam.x, tam.y)
		for o: Array in obst:
			if ret.intersects(o[0]):
				nota += o[1]
	if c - alcance < vx0:
		nota += 50.0 + (vx0 - (c - alcance)) * 0.2  # ja aparece no comeco da fase
	nota += (1.0 - visivel) * 40.0
	nota += absf(c - (vx0 + alcance + 96.0)) * 0.01  # cedo na fase, depois de sair da tela
	return [c, pe, nota]


# ------------------------------------------------- por dentro da torre
## Enfeites da parede (janelas e estandartes) ficam presos ao mundo (fator 1.0), e nao a parede
## de tijolos (FUNDO_FATOR): assim cada um tem um lugar fixo e da para escolher esse lugar pelo
## terreno, sem arco de janela nascendo no chao nem estandarte atravessado por plataforma.
const ENFEITE_FATOR := 1.0
## Retangulo de cada enfeite em volta do seu ponto (x, y, largura, altura) e quanto precisa
## ficar livre embaixo dele.
const RET_JANELA := Rect2(-18.0, -30.0, 36.0, 60.0)
const LIVRE_JANELA := 16.0
const RET_BANDEIRA := Rect2(-10.0, 0.0, 20.0, 56.0)
const LIVRE_BANDEIRA := 16.0

const Solids := preload("res://scripts/nucleo/solids.gd")

## Celula da grade (Vector2i) -> [janela, bandeira] ja testados no terreno (Vector2 no mundo,
## ou null quando nao coube na celula).
var _enfeites := {}
var _solidos: Array = []


## Solidos parados da fase (tiles, blocos, portas), as placas de pressao e os enfeites da torre
## (grupo enfeite_torre, decoracao.gd). Caixas e
## plataformas moveis ficam de fora: mudam de lugar.
func _solidos_fixos() -> Array:
	if (_solidos.is_empty() or _solidos[1].is_empty()) and is_inside_tree():
		var nos := []
		for n in get_tree().get_nodes_in_group("solid"):
			var movel: bool = (n.is_in_group("caixa") or n.is_in_group("plataforma")
				or n.is_in_group("plataforma_cai"))
			if not movel:
				nos.append(n)
		_solidos = [nos, get_tree().get_nodes_in_group("solid_tiles"),
			get_tree().get_nodes_in_group("placa"), get_tree().get_nodes_in_group("enfeite_torre")]
	return _solidos


## Solidos fixos ainda vivos (is_instance_valid e fora da fila de remocao). O _bate roda
## centenas de vezes por quadro ao espalhar enfeites: filtra uma vez por quadro (ou quando a
## lista de origem muda) e reaproveita.
var _validos: Array = []
var _validos_quadro := -1
var _validos_de: Array = []


func _solidos_validos(origem: Array) -> Array:
	var quadro := Engine.get_process_frames()
	if quadro != _validos_quadro or not is_same(origem, _validos_de):
		_validos = origem.filter(func(n): return is_instance_valid(n) and not n.is_queued_for_deletion())
		_validos_quadro = quadro
		_validos_de = origem
	return _validos


func _bate(ret: Rect2) -> bool:
	var snap := _solidos_fixos()
	if snap.is_empty():
		return false
	var nos := _solidos_validos(snap[0])
	if Solids.hits([nos, snap[1]], ret):
		return true
	for p in snap[2]:
		if not is_instance_valid(p):
			continue
		var tw: int = p.get("tiles_w") if p.get("tiles_w") != null else 1
		if ret.intersects(Rect2(p.global_position.x, p.global_position.y - 16.0, 16.0 * tw, 16.0)):
			return true
	# enfeites da torre e tochas (decoracao.gd caixa_enfeite): janela e estandarte do fundo nao
	# ficam atras de tapecaria, armadura, estante... (nada sobreposto na parede)
	for d in snap[3]:
		if is_instance_valid(d) and ret.intersects((d as Node2D).call("caixa_enfeite").grow(2.0)):
			return true
	return false


## Ponto livre para um enfeite: tenta o lugar original e depois sobe de 16 em 16 px (ate 3
## vezes); se ainda bater em algo solido, o enfeite nao aparece nessa celula.
func _lugar_livre(p: Vector2, ret: Rect2, livre_embaixo: float) -> Variant:
	for i in 4:
		var q := p - Vector2(0.0, 16.0 * i)
		var r := Rect2(q + ret.position, ret.size)
		r.size.y += livre_embaixo
		if not _bate(r):
			return q
	return null


func _enfeites_da_celula(c: int, r: int) -> Array:
	var chave := Vector2i(c, r)
	if _enfeites.has(chave):
		return _enfeites[chave]
	var bx := c * CELULA.x
	var by := r * CELULA.y
	var out := [_lugar_livre(Vector2(bx + 60.0, by + 62.0), RET_JANELA, LIVRE_JANELA), null]
	if posmod(c + r, 2) == 0 or "dourado" in _pecas:  # sala do trono: estandarte em toda celula
		out[1] = _lugar_livre(Vector2(bx + 96.0, by + 30.0), RET_BANDEIRA, LIVRE_BANDEIRA)
	# so guarda depois que o terreno da fase existe (o teste e feito uma vez por celula)
	if not _solidos_fixos().is_empty() and not _solidos[1].is_empty():
		_enfeites[chave] = out
	return out


## Janelas e estandartes da parede que aparecem na tela: [[centro da janela...],
## [canto do estandarte...]], em coordenadas do mundo.
func _wall_points(vx: float, vy: float, vw: float, vh: float) -> Array:
	var ox := vx * ENFEITE_FATOR
	var oy := vy * ENFEITE_FATOR
	var janelas: Array[Vector2] = []
	var bandeiras: Array[Vector2] = []
	var c0 := floori((ox - 120.0) / CELULA.x)
	var r0 := floori((oy - 110.0) / CELULA.y)
	for r in range(r0, r0 + int(vh / CELULA.y) + 3):
		for c in range(c0, c0 + int(vw / CELULA.x) + 3):
			var e := _enfeites_da_celula(c, r)
			var d := Vector2(vx - ox, vy - oy).floor()
			if e[0] != null:
				janelas.append(e[0] + d)
			if e[1] != null:
				bandeiras.append(e[1] + d)
	return [janelas, bandeiras]


func _draw_tower_inside(vx: float, vy: float, vw: float, vh: float) -> void:
	var now := _time_ms
	# parede de tijolos (bloco de 64 px que emenda nos quatro lados)
	var ox := fposmod(vx * FUNDO_FATOR, 64.0)
	var oy := fposmod(vy * FUNDO_FATOR, 64.0)
	var y := vy - oy
	while y < vy + vh:
		var x := vx - ox
		while x < vx + vw:
			Sprites.draw_art(self, "fundo/parede", floorf(x), floorf(y))
			x += 64.0
		y += 64.0
	if "dourado" in _pecas:
		_draw_friso_dourado(vx, vy, vw, vh)
	var pts := _wall_points(vx, vy, vw, vh)
	var ceu: Array = HORAS[hora]["ceu"]
	for j: Vector2 in pts[0]:
		# o ceu da hora da fase atras do vidro, as estrelas (a noite), o lado de fora e a janela
		# de pedra por cima
		draw_rect(Rect2(j.x - 12.0, j.y - 22.0, 24.0, 22.0), _cor(ceu[1]))
		draw_rect(Rect2(j.x - 12.0, j.y, 24.0, 24.0), _cor(ceu[3]))
		if hora == 4:
			for i in 4:
				var pisca := posmod(int(now / ESTRELA_PISCA_MS) + i, 2)
				draw_rect(Rect2(j.x - 9.0 + i * 5.0, j.y - 16.0 + (i * 7) % 26, 1, 1),
					ESTRELA_CORES[pisca])
		_draw_lado_de_fora(j)
		Sprites.draw_art(self, "fundo/janela", j.x - 18.0, j.y - 30.0)
	var b_quadros := maxi(1, int(Sprites.art_size(BANDEIRA_ARTE).x / BANDEIRA_LARGURA))
	for b: Vector2 in pts[1]:
		var bq := 0
		if b_quadros > 1:
			bq = int(fposmod(now * BANDEIRA_FPS / 1000.0 + b.x * 0.13, float(b_quadros)))
		Sprites.draw_art(self, BANDEIRA_ARTE, b.x - 10.0, b.y, bq, b_quadros)
	# colunas na frente da parede (andam um pouco mais rapido: dao profundidade)
	var cx := vx - fposmod(vx * COLUNA_FATOR, COLUNA_PASSO) - COLUNA_PASSO + 100.0
	var coy := fposmod(vy * COLUNA_FATOR, 64.0)
	while cx < vx + vw:
		var cy := vy - coy
		while cy < vy + vh:
			Sprites.draw_art(self, "fundo/coluna", floorf(cx), floorf(cy))
			cy += 64.0
		cx += COLUNA_PASSO


## Friso dourado na parede (corredor -> trono): uma faixa por linha da grade das janelas, presa
## ao mundo como as janelas (so cores da paleta: contorno, luz, ouro e sombra).
func _draw_friso_dourado(vx: float, vy: float, vw: float, vh: float) -> void:
	var r0 := floori(vy / CELULA.y) - 1
	for r in range(r0, r0 + int(vh / CELULA.y) + 3):
		var y := r * CELULA.y + 10.0
		if y + 5.0 < vy or y > vy + vh:
			continue
		draw_rect(Rect2(vx, y, vw, 1.0), _cor(0x3e2731))
		draw_rect(Rect2(vx, y + 1.0, vw, 1.0), _cor(0xfee761))
		draw_rect(Rect2(vx, y + 2.0, vw, 2.0), _cor(0xfeae34))
		draw_rect(Rect2(vx, y + 4.0, vw, 1.0), _cor(0xf77622))
		draw_rect(Rect2(vx, y + 5.0, vw, 1.0), _cor(0x3e2731))
		# rebites de ouro claro a cada 16 px (presos ao mundo)
		var x := floorf(vx / 16.0) * 16.0
		while x < vx + vw:
			draw_rect(Rect2(x + 7.0, y + 2.0, 2.0, 2.0), _cor(0xfee761))
			x += 16.0


## O que se ve pela janela conforme o andar: colinas cada vez mais baixas, depois nuvens.
## Com a arte (JANELA_VISTA), o quadro do andar e desenhado 1:1 em tres fatias: acima da faixa
## que rola, a faixa (deslocada 1 px a cada JANELA_ROLA_MS, dando a volta em 24 px) e abaixo.
func _draw_lado_de_fora(j: Vector2) -> void:
	var a := clampi(andar, 0, 4)
	if not Sprites.has_art(JANELA_VISTA):
		_draw_lado_de_fora_reserva(j, a)
		return
	var tex := Sprites.art(JANELA_VISTA)
	var w := JANELA_VISTA_TAM.x
	var h := JANELA_VISTA_TAM.y
	var x0 := j.x - 12.0
	var y0 := j.y - 22.0
	var sx := a * w
	var f0: float = JANELA_FAIXA[a][0]
	var f1: float = JANELA_FAIXA[a][1]
	draw_texture_rect_region(tex, Rect2(x0, y0, w, f0), Rect2(sx, 0.0, w, f0))
	draw_texture_rect_region(tex, Rect2(x0, y0 + f1, w, h - f1), Rect2(sx, f1, w, h - f1))
	var s := float(posmod(int(_time_ms / JANELA_ROLA_MS), int(w)))
	var fh := f1 - f0
	draw_texture_rect_region(tex, Rect2(x0, y0 + f0, w - s, fh), Rect2(sx + s, f0, w - s, fh))
	if s > 0.0:
		draw_texture_rect_region(tex, Rect2(x0 + w - s, y0 + f0, s, fh), Rect2(sx, f0, s, fh))


## Lado de fora desenhado com retangulos (reserva, quando a arte da vista nao existe).
func _draw_lado_de_fora_reserva(j: Vector2, a: int) -> void:
	var topo := j.y - 22.0
	var chao: float = JANELA_CHAO[a]
	if chao < 46.0:
		draw_rect(Rect2(j.x - 12.0, topo + chao, 24.0, 46.0 - chao), _cor(0x3e8948))
		draw_rect(Rect2(j.x - 12.0, topo + chao, 24.0, 1.0), _cor(0x63c74d))
		if a == 0:  # colina e arvorezinha bem perto
			draw_rect(Rect2(j.x - 12.0, topo + chao - 3.0, 9.0, 3.0), _cor(0x3e8948))
			draw_rect(Rect2(j.x + 5.0, topo + chao - 5.0, 3.0, 5.0), _cor(0x265c42))
	var nuvem: float = JANELA_NUVEM[a]
	if nuvem >= 0.0:
		var branco := _cor(0xffffff)
		var sombra := _cor(0xc0cbdc)
		if a >= 3:  # acima das nuvens: um mar de nuvens embaixo
			draw_rect(Rect2(j.x - 12.0, topo + nuvem + 2.0, 24.0, 46.0 - nuvem - 2.0), sombra)
			for i in 4:
				draw_rect(Rect2(j.x - 12.0 + i * 6.0, topo + nuvem + float(i % 2), 5.0, 3.0), branco)
		else:  # uma nuvem passando na altura da janela
			draw_rect(Rect2(j.x - 7.0, topo + nuvem, 10.0, 3.0), branco)
			draw_rect(Rect2(j.x - 5.0, topo + nuvem - 2.0, 5.0, 2.0), branco)
			draw_rect(Rect2(j.x - 7.0, topo + nuvem + 3.0, 10.0, 1.0), sombra)


## Luzes da parede da torre para luz.gd: [posicao, raio, cor, forca, true]. O ultimo campo
## marca "luz do fundo" (janela; a tocha do cenario usa o mesmo campo): as pedras que caem nao
## se deixam clarear por ela. As tochas acendem sozinhas (decoracao.gd, tipo "Tocha").
func luzes() -> Array:
	if _seguinte != null and progresso_tema >= 0.5:
		return _seguinte.luzes()
	if cenario != 1:
		return []
	var out := []
	var pts := _wall_points(floorf(Game.cam_pos.x), floorf(Game.cam_pos.y), Game.view_size.x,
		Game.view_size.y)
	for j: Vector2 in pts[0]:
		out.append([j + Vector2(6.0, 14.0), 44.0, LUZ_JANELA[hora], 0.75, true])
	return out
