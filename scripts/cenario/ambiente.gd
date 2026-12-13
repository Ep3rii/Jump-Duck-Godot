extends Node2D
## Vida no cenario, montada sozinha em cada fase (level.gd cria este no):
## - detalhes no chao: tufos de grama, florzinhas e pedrinhas (ao ar livre) ou musgo, entulho,
##   teias e musgo pendurado (dentro da torre), escolhidos por posicao (sempre iguais);
## - bichinhos: borboletas (fazenda), libelulas (lago), vaga-lumes (brejo) ou poeira flutuando
##   na luz (torre);
## - no brejo (blocos do tileset_brejo / tileset_grama_umida, tools/arte/revisao_19_brejo_tiles.py)
##   os detalhes de chao sao capim ralo, broto de junco, cogumelo, pocinha, raiz e pedra molhada
##   (ambiente/decalques_brejo.png, revisao_23_brejo_decoracao.py), nada de flor de fazenda; na
##   grama umida (transicao) metade tufo de fazenda, metade brejo, e flor rara;
## - folhas caindo das arvores.
## Desenhado com a arte 1:1 de tools/arte/revisao_12_ambiente.py (tiras de 16 quadros, ver
## ART_*), so o que esta perto da camera. Se a arte faltar, cai no desenho em codigo de reserva.

const Particulas := preload("res://scripts/cenario/particulas.gd")
const Sprites := preload("res://scripts/nucleo/sprites.gd")

## Arte (assets/sprites/arte/ambiente/, quadros de 8x8, 16 por linha):
## borboleta (linha 0 amarela, 1 laranja; centro (4,4)), libelula (olha para a direita; centro
## (4,4)) e decalques_chao (linhas DEC_*; tufo e flor com a base em (4,7), musgo pendurado com o
## topo em (4,0); a linha DEC_ESTATICOS tem quadros unicos).
const ART_BORBOLETA := "ambiente/borboleta"
const ART_LIBELULA := "ambiente/libelula"
const ART_DECALQUES := "ambiente/decalques_chao"
## Brejo: decalques_brejo (linha 0 capim ralo, 1 broto de junco, 2 estaticos: 0 cogumelo,
## 1 pocinha, 2 raiz, 3 pedra molhada; base em (4,7)) e vagalume (16 quadros de 8x8, centro (4,4)).
const ART_DECALQUES_BREJO := "ambiente/decalques_brejo"
const ART_VAGALUME := "ambiente/vagalume"
const DECB_CAPIM := 0
const DECB_BROTO := 1
const DECB_ESTATICOS := 2
const FPS_VAGALUME := 10.0
## Estilo de chao de cada camada (pelo tileset): grama da fazenda, grama umida ou brejo.
enum Chao { GRAMA, UMIDA, BREJO }
const CELULA := Vector2(8, 8)
const DEC_TUFO_BAIXO := 0
const DEC_TUFO_ALTO := 1
const DEC_FLOR := 2  # 2..5: branca, amarela, rosa, roxa (a mesma ordem de PETALS)
const DEC_MUSGO_CURTO := 6
const DEC_MUSGO_LONGO := 7
const DEC_ESTATICOS := 8  # quadro 0 pedrinha, 1 entulho, 2 teia (canto esquerdo), 3 musgo de chao
## Ritmo dos lacos (quadros por segundo): decalques devagar, asas mais rapidas.
const FPS_CHAO := 10.0
const FPS_BORBOLETA := 16.0
const FPS_LIBELULA := 32.0

# Cores so da ENDESGA 32 (a paleta da arte, ver tools/arte/pixelkit.py), sem clarear/escurecer
# em codigo: o tom de luz e o de sombra sao outra cor da paleta.
const GRASS := Color("#3e8948")
const GRASS_DARK := Color("#265c42")
const GRASS_LIGHT := Color("#63c74d")
const PETALS := [Color("#ffffff"), Color("#fee761"), Color("#f6757a"), Color("#b55088")]
const FLOWER_CORE := Color("#feae34")
const PEBBLE := Color("#8b9bb4")
const PEBBLE_LIGHT := Color("#c0cbdc")
const MOSS := Color("#3e8948")
const MOSS_DARK := Color("#265c42")
const RUBBLE := Color("#8b9bb4")
const RUBBLE_DARK := Color("#5a6988")
const WEB := Color("#c0cbdc")
## Borboletas amarelas e laranjas (a branca sumia nas nuvens): asa e ponta da asa, corpo escuro.
const BUTTERFLY := [[Color("#fee761"), Color("#feae34")], [Color("#feae34"), Color("#f77622")]]
const BUTTERFLY_BODY := Color("#3e2731")
## Borboleta em "V" (corpo em x = 0): asas abertas e fechadas (as duas para cima); as pontas
## das asas (BUTTERFLY_TIP_*) sao do tom mais forte, para ler como bicho ate em cima da nuvem.
const BUTTERFLY_OPEN := [Vector2i(-2, -1), Vector2i(2, -1), Vector2i(-2, 0), Vector2i(-1, 0),
	Vector2i(1, 0), Vector2i(2, 0), Vector2i(-1, 1), Vector2i(1, 1)]
const BUTTERFLY_TIP_OPEN := [Vector2i(-2, -2), Vector2i(2, -2), Vector2i(-1, -1), Vector2i(1, -1)]
const BUTTERFLY_SHUT := [Vector2i(-1, -1), Vector2i(1, -1)]
const BUTTERFLY_TIP_SHUT := [Vector2i(-1, -2), Vector2i(1, -2)]
const DRAGONFLY := Color("#0099db")
const DRAGONFLY_WING := Color("#c0cbdc")
## Cabeca (2 px de altura na frente do corpo de 5 px): da a forma de bicho, e nao de tracinho.
const DRAGONFLY_HEAD := Color("#124e89")
## Dois pares de asas (x para quem voa para a direita; espelha em x): erguidas e abertas.
const DRAGONFLY_WINGS_UP := [Vector2i(-2, -1), Vector2i(-2, -2), Vector2i(0, -1), Vector2i(0, -2)]
const DRAGONFLY_WINGS_OPEN := [Vector2i(-3, -1), Vector2i(-2, -1), Vector2i(0, -1),
	Vector2i(1, -1)]
## Poeira na luz da torre: pisca em degraus (clara -> apagada -> sumida), opaca e da paleta.
const DUST := Color("#ead4aa")
const DUST_DIM := Color("#c28569")
## Teia de canto (so onde parede encontra teto), pixel a pixel (1 px opaco), com o canto em
## (0, 0): um fio na diagonal e dois arcos ligando teto e parede. Sem fio colado no teto nem na
## parede (com eles a teia virava uma letra).
const WEB_PIXELS := [
	Vector2i(0, 0), Vector2i(1, 1), Vector2i(2, 2), Vector2i(3, 3), Vector2i(4, 4), Vector2i(5, 5),
	Vector2i(6, 6), Vector2i(7, 7),
	Vector2i(3, 0), Vector2i(3, 1), Vector2i(2, 1), Vector2i(1, 2), Vector2i(1, 3), Vector2i(0, 3),
	Vector2i(6, 0), Vector2i(6, 1), Vector2i(5, 2), Vector2i(5, 3), Vector2i(3, 5), Vector2i(2, 5),
	Vector2i(1, 6), Vector2i(0, 6)]

enum Tipo { FAZENDA, LAGO, TORRE, BREJO }

var tipo := Tipo.FAZENDA
var _details: Array = []  # [pos, kind, seed]
var _bugs: Array = []  # [pos, vel, phase, sentido, tipo do bicho (Tipo)]
## Fase de transicao (fase 2: fazenda -> brejo): o tipo da fase continua o do Terreno principal,
## mas cada bicho nasce conforme o chao embaixo dele (vaga-lume sobre o brejo). Colunas de 16 px
## (x do mundo / 16) -> Chao, so das colunas com tileset do brejo ou da grama umida.
var _chao_coluna := {}
## Celulas solidas (16 px, coordenadas do mundo) e retangulos dos blocos parados: os bichinhos
## so voam no ar (nunca na frente da terra).
var _solid_cells := {}
var _solid_rects: Array[Rect2] = []
var _time := 0.0
var _leaf_timer := 0
var _arte_chao := false
var _arte_borboleta := false
var _arte_libelula := false
var _arte_brejo := false
var _arte_vagalume := false
## Cores do vaga-lume de reserva (sem a arte): luz acesa e apagada, da paleta.
const VAGALUME := Color("#fee761")
const VAGALUME_FRACO := Color("#feae34")


func _ready() -> void:
	z_index = -790  # na frente do terreno, atras de itens e personagens
	_arte_chao = Sprites.has_art(ART_DECALQUES)
	_arte_borboleta = Sprites.has_art(ART_BORBOLETA)
	_arte_libelula = Sprites.has_art(ART_LIBELULA)
	_arte_brejo = Sprites.has_art(ART_DECALQUES_BREJO)
	_arte_vagalume = Sprites.has_art(ART_VAGALUME)
	var level := get_parent()
	var par := level.get_node_or_null("Parallax")
	if par != null and int(par.get("cenario")) == 1:
		tipo = Tipo.TORRE
	elif _fase_do_brejo(par):
		tipo = Tipo.BREJO
	elif not get_tree().get_nodes_in_group("agua").is_empty():
		tipo = Tipo.LAGO
	_scan_ground.call_deferred()
	var n := 16 if tipo == Tipo.TORRE else (9 if tipo == Tipo.BREJO or _tem_regiao_de_brejo() else 5)
	for i in n:
		_bugs.append([Vector2(-99999, -99999), Vector2.ZERO, i * 1.7, 1.0, tipo])


## Fase do brejo: o parallax tem a peca "brejo" no tema PRINCIPAL (o tema seguinte nao conta),
## alguma agua e do estilo "brejo" ou o Terreno principal usa o tileset do brejo. As camadas extras
## (TerrenoSeguinte, ChaoSeguinte, mescla gradual da fase 2) nao mudam a fase inteira: so os bichos
## da regiao delas (ver _tipo_em).
func _fase_do_brejo(par: Node) -> bool:
	if par != null and par.has_method("tem_peca") and par.tem_peca("brejo"):
		return true
	for a in get_tree().get_nodes_in_group("agua"):
		if str(a.get("estilo")) == "brejo":
			return true
	var terreno := get_parent().get_node_or_null("Terreno") as TileMapLayer
	return terreno != null and _chao_da_camada(terreno) == Chao.BREJO


## Ha alguma camada solida com tileset do brejo ou da grama umida (regiao de brejo na fase)?
func _tem_regiao_de_brejo() -> bool:
	for layer: TileMapLayer in get_tree().get_nodes_in_group("solid_tiles"):
		if _chao_da_camada(layer) != Chao.GRAMA:
			return true
	return false


## Tipo do bicho que nasce em p: na fazenda/lago, sobre o brejo vira vaga-lume (na grama umida,
## metade, pelo ponto onde nasce); fora disso, o tipo da fase.
func _tipo_em(p: Vector2) -> Tipo:
	if tipo == Tipo.TORRE or tipo == Tipo.BREJO or _chao_coluna.is_empty():
		return tipo
	var c := Vector2i(floori(p.x / 16.0), floori(p.y / 16.0))
	var chao: int = _chao_coluna.get(c.x, Chao.GRAMA)
	if chao == Chao.BREJO or (chao == Chao.UMIDA and _hash(c, 5) % 2 == 0):
		return Tipo.BREJO
	return tipo


## Estilo do chao da camada pelo nome da textura do tileset.
static func _chao_da_camada(layer: TileMapLayer) -> Chao:
	if layer == null or layer.tile_set == null or not layer.tile_set.has_source(0):
		return Chao.GRAMA
	var src := layer.tile_set.get_source(0) as TileSetAtlasSource
	if src == null or src.texture == null:
		return Chao.GRAMA
	var caminho := src.texture.resource_path
	if caminho.contains("brejo"):
		return Chao.BREJO
	if caminho.contains("umida"):
		return Chao.UMIDA
	return Chao.GRAMA


static func _hash(c: Vector2i, salt: int) -> int:
	return absi((c.x * 73856093) ^ (c.y * 19349663) ^ (salt * 83492791)) % 1000


func _scan_ground() -> void:
	for n in get_tree().get_nodes_in_group("solid"):
		var parado: bool = not (n.is_in_group("caixa") or n.is_in_group("plataforma")
			or n.is_in_group("plataforma_cai") or n.is_in_group("porta"))
		if parado and n.has_method("get_rect"):
			_solid_rects.append(n.get_rect())
	var tetos: Array = []  # [canto de cima do bloco de ar embaixo do teto, hash]
	for layer: TileMapLayer in get_tree().get_nodes_in_group("solid_tiles"):
		var chao := _chao_da_camada(layer)
		for cell in layer.get_used_cells():
			if _fino(layer, cell):
				continue  # degrau fino (escada de mao unica): sem musgo, teia nem entulho
			var centro := layer.to_global(layer.map_to_local(cell))
			_solid_cells[Vector2i(floori(centro.x / 16.0), floori(centro.y / 16.0))] = true
			if chao != Chao.GRAMA:
				# regiao do brejo (o brejo vence a grama umida na mesma coluna)
				var col := floori(centro.x / 16.0)
				_chao_coluna[col] = maxi(int(_chao_coluna.get(col, Chao.GRAMA)), int(chao))
			var above := layer.get_cell_source_id(cell + Vector2i(0, -1)) != -1 				and not _fino(layer, cell + Vector2i(0, -1))
			var below := layer.get_cell_source_id(cell + Vector2i(0, 1)) != -1 				and not _fino(layer, cell + Vector2i(0, 1))
			var top_pos := layer.to_global(layer.map_to_local(cell)) + Vector2(-8, -8)
			if not above:
				_add_top(cell, top_pos, chao)
			if not below and tipo == Tipo.TORRE:
				tetos.append([top_pos + Vector2(0, 16), _hash(cell, 7)])
	# teto: teia so num canto de verdade (parede encostada no bloco de ar embaixo do teto);
	# no meio do teto, so musgo pendurado. Depois de ler todos os solidos (paredes de outra camada).
	for t: Array in tetos:
		var p: Vector2 = t[0]
		var h: int = t[1]
		var meio := p + Vector2(8, 8)
		var esq := _solido(meio + Vector2(-16, 0)) and not _solido(meio)
		var dire := _solido(meio + Vector2(16, 0)) and not _solido(meio)
		if (esq or dire) and h < 700:
			# h par = canto esquerdo, impar = direito (quando so ha um, fica nele)
			var direita := dire and (not esq or h % 2 == 1)
			_details.append([p, "teia", 1 if direita else 0])
		elif h < 100:
			_details.append([p, "musgo_pendurado", h])
	# os bichos nascem de novo, agora com as regioes do chao conhecidas
	for b: Array in _bugs:
		b[0] = Vector2(-99999, -99999)


## Degrau fino do tileset de pedra (custom data "fino", solids.gd): fica de fora dos enfeites.
static func _fino(layer: TileMapLayer, cell: Vector2i) -> bool:
	var data := layer.get_cell_tile_data(cell)
	if data == null:
		return false
	var ts := layer.tile_set
	return ts.get_custom_data_layer_by_name("fino") >= 0 and bool(data.get_custom_data("fino"))


func _add_top(cell: Vector2i, p: Vector2, chao := Chao.GRAMA) -> void:
	# alguns detalhes por bloco, em pontos diferentes do topo
	for slot in 2:
		var h := _hash(cell, slot)
		var x := p.x + 2.0 + slot * 8.0 + (h % 5)
		var brejo := chao == Chao.BREJO or (chao == Chao.UMIDA and (h / 7) % 2 == 0)
		if tipo != Tipo.TORRE and brejo:
			if h < 300:
				_details.append([Vector2(x, p.y), "capim", h])
			elif h < 400:
				_details.append([Vector2(x, p.y), "broto", h])
			elif h < 450:
				_details.append([Vector2(x, p.y), "cogumelo", h])
			elif h < 490:
				_details.append([Vector2(x, p.y), "poca", h])
			elif h < 520:
				_details.append([Vector2(x, p.y), "raiz", h])
			elif h < 545:
				_details.append([Vector2(x, p.y), "pedra_molhada", h])
			continue
		if chao == Chao.UMIDA and tipo != Tipo.TORRE and h >= 380 and h < 500 and h % 3 != 0:
			continue  # grama umida: flor rara
		if tipo == Tipo.TORRE:
			if h < 220:
				_details.append([Vector2(x, p.y), "musgo", h])
			elif h < 330:
				_details.append([Vector2(x, p.y), "entulho", h])
		else:
			if h < 380:
				_details.append([Vector2(x, p.y), "tufo", h])
			elif h < 500:
				_details.append([Vector2(x, p.y), "flor", h])
			elif h < 560:
				_details.append([Vector2(x, p.y), "pedrinha", h])


func _process(delta: float) -> void:
	_time += delta
	_update_bugs()
	_leaf_timer -= 1
	if _leaf_timer <= 0 and tipo != Tipo.TORRE and tipo != Tipo.BREJO:
		_leaf_timer = 50
		_drop_leaf()
	queue_redraw()


func _view() -> Rect2:
	return Rect2(Game.sala.cam_pos, Game.sala.view_size)


## Ponto dentro de terra/pedra solida?
func _solido(p: Vector2) -> bool:
	if _solid_cells.has(Vector2i(floori(p.x / 16.0), floori(p.y / 16.0))):
		return true
	for r in _solid_rects:
		if r.has_point(p):
			return true
	return false


## Ponto de ar com folga embaixo (o bicho nao nasce encostado no chao).
func _no_ar(p: Vector2) -> bool:
	return not _solido(p) and not _solido(p + Vector2(0, 4))


func _update_bugs() -> void:
	var v := _view()
	for b: Array in _bugs:
		var pos: Vector2 = b[0]
		b[2] += 0.05
		if not v.grow(60).has_point(pos):
			# entra de novo perto da camera, so num lugar de ar (ate 8 tentativas)
			var ph: float = b[2]
			pos = Vector2(-99999, -99999)
			for k in 8:
				var q := ph + k * 0.37
				var cand := v.position + Vector2(fposmod(q * 97.0, v.size.x),
					30.0 + fposmod(q * 53.0, v.size.y - 60.0))
				if _no_ar(cand):
					pos = cand
					break
			if pos.x < -9999.0:
				b[0] = pos
				continue
			b[4] = _tipo_em(pos)
		var t: float = b[2]
		var bicho: Tipo = b[4]
		var vel := Vector2(cos(t * 0.7) * 0.5 + sin(t * 1.9) * 0.3, sin(t * 1.3) * 0.35)
		if bicho == Tipo.TORRE:
			vel *= 0.25
		elif bicho == Tipo.LAGO:
			vel = Vector2(cos(t * 0.5) * 1.2, sin(t * 2.3) * 0.4)
		elif bicho == Tipo.BREJO:
			vel *= 0.4  # vaga-lume: paira devagar
		vel *= float(b[3])
		var nova := pos + vel
		if _solido(nova):
			# bateu na terra: fica onde esta e volta pelo outro lado
			b[3] = -float(b[3])
			nova = pos
		b[1] = vel
		b[0] = nova


func _drop_leaf() -> void:
	var v := _view()
	for d in get_tree().get_nodes_in_group("decoracao_arvore"):
		if v.grow(40).has_point(d.position) and randf() < 0.5:
			Particulas.emit(get_tree(), "folha", d.position + Vector2(randf_range(-22, 22), -d.altura_copa()), 1)


## Desenha o quadro q da linha 'linha' de uma tira de celulas 8x8 com o canto em pos (1:1).
## espelha = vira na horizontal dentro da propria celula.
func _quadro(nome: String, linha: int, q: int, pos: Vector2, espelha := false) -> void:
	var src := Rect2(posmod(q, 16) * CELULA.x, linha * CELULA.y, CELULA.x, CELULA.y)
	if espelha:
		draw_set_transform(pos + Vector2(CELULA.x, 0), 0.0, Vector2(-1, 1))
		draw_texture_rect_region(Sprites.art(nome), Rect2(Vector2.ZERO, CELULA), src)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	else:
		draw_texture_rect_region(Sprites.art(nome), Rect2(pos, CELULA), src)


## Decalque da arte (base em (4,7) para os de chao); devolve false se a arte falta.
func _draw_detalhe_arte(p: Vector2, kind: String, h: int) -> bool:
	if not _arte_chao:
		return false
	var q := int(_time * FPS_CHAO) + h  # fase por posicao (o vento nao bate igual em todos)
	var base := p.floor() - Vector2(4, 8)
	match kind:
		"tufo":
			_quadro(ART_DECALQUES, DEC_TUFO_ALTO if h % 3 == 2 else DEC_TUFO_BAIXO, q, base)
		"flor":
			_quadro(ART_DECALQUES, DEC_FLOR + h % PETALS.size(), q, base)
		"pedrinha":
			_quadro(ART_DECALQUES, DEC_ESTATICOS, 0, base)
		"entulho":
			_quadro(ART_DECALQUES, DEC_ESTATICOS, 1, base)
		"musgo":
			_quadro(ART_DECALQUES, DEC_ESTATICOS, 3, base)
		"capim", "broto", "cogumelo", "poca", "raiz", "pedra_molhada":
			if not _arte_brejo:
				return false
			match kind:
				"capim":
					_quadro(ART_DECALQUES_BREJO, DECB_CAPIM, q, base, h % 2 == 1)
				"broto":
					_quadro(ART_DECALQUES_BREJO, DECB_BROTO, q, base, h % 2 == 1)
				"cogumelo":
					_quadro(ART_DECALQUES_BREJO, DECB_ESTATICOS, 0, base)
				"poca":
					_quadro(ART_DECALQUES_BREJO, DECB_ESTATICOS, 1, base + Vector2(0, 1))
				"raiz":
					_quadro(ART_DECALQUES_BREJO, DECB_ESTATICOS, 2, base, h % 2 == 1)
				_:
					_quadro(ART_DECALQUES_BREJO, DECB_ESTATICOS, 3, base)
		"teia":
			# canto esquerdo ou direito do bloco de ar (h = 1: direito, espelhada)
			var direita := h == 1
			_quadro(ART_DECALQUES, DEC_ESTATICOS, 2, p.floor() + Vector2(8.0 if direita else 0.0, 0.0), direita)
		"musgo_pendurado":
			# topo (4,0) do quadro preso no teto, onde ficavam os fios do desenho antigo
			var longo := h % 6 >= 3
			_quadro(ART_DECALQUES, DEC_MUSGO_LONGO if longo else DEC_MUSGO_CURTO, q, p.floor() + Vector2(2, 0))
		_:
			return false
	return true


func _draw() -> void:
	var v := _view().grow(16)
	for d: Array in _details:
		var p: Vector2 = d[0]
		if not v.has_point(p):
			continue
		var h: int = d[2]
		if _draw_detalhe_arte(p, d[1], h):
			continue
		match d[1]:
			"tufo":
				# 3 folhinhas de 1 px; so a ponta balanca, 1 px inteiro por vez
				var sway := roundf(sin(_time * 2.0 + p.x * 0.1) * 0.8)
				var tall := 2.0 + h % 3
				p = p.floor()
				var altos := [tall, tall + 1.0, tall - 1.0]
				var cores := [GRASS_DARK, GRASS, GRASS_LIGHT]
				for f in 3:
					var alto: float = altos[f]
					var cor: Color = cores[f]
					draw_rect(Rect2(p.x + f, p.y - alto + 1.0, 1, alto - 1.0), cor)
					draw_rect(Rect2(p.x + f + sway, p.y - alto, 1, 1), cor)
			"flor":
				var sway := roundf(sin(_time * 1.6 + p.x * 0.13) * 0.7)
				var c: Color = PETALS[h % PETALS.size()]
				p = p.floor()
				draw_rect(Rect2(p.x, p.y - 3, 1, 3), GRASS_DARK)
				draw_rect(Rect2(p.x - 1 + sway, p.y - 6, 3, 2), c)
				draw_rect(Rect2(p.x + sway, p.y - 7, 1, 4), c)
				draw_rect(Rect2(p.x + sway, p.y - 6, 1, 1), FLOWER_CORE)
			"pedrinha":
				draw_rect(Rect2(p.x, p.y - 2, 3, 2), PEBBLE)
				draw_rect(Rect2(p.x, p.y - 2, 2, 1), PEBBLE_LIGHT)
			"musgo":
				draw_rect(Rect2(p.x - 1, p.y - 1, 5, 2), MOSS_DARK)
				draw_rect(Rect2(p.x, p.y - 2, 3, 1), MOSS)
			"entulho":
				draw_rect(Rect2(p.x, p.y - 2, 2, 2), RUBBLE)
				draw_rect(Rect2(p.x + 2, p.y - 1, 2, 1), RUBBLE_DARK)
			"teia":
				# canto esquerdo ou direito do bloco de ar (espelhada em x); h = 1: direito
				var direita := h == 1
				var x0 := floorf(p.x) + (15.0 if direita else 0.0)
				for c: Vector2i in WEB_PIXELS:
					var dx := -c.x if direita else c.x
					draw_rect(Rect2(x0 + dx, floorf(p.y) + c.y, 1, 1), WEB)
			"musgo_pendurado":
				var len := 3.0 + h % 6
				var sway := roundf(sin(_time * 1.2 + p.x) * 0.6)
				p = p.floor()
				draw_rect(Rect2(p.x + 4, p.y, 1, len - 1.0), MOSS_DARK)
				draw_rect(Rect2(p.x + 4 + sway, p.y + len - 1.0, 1, 1), MOSS_DARK)
				var curto := maxf(2.0, floorf(len * 0.6))
				draw_rect(Rect2(p.x + 7, p.y, 1, curto - 1.0), MOSS)
				draw_rect(Rect2(p.x + 7 + sway, p.y + curto - 1.0, 1, 1), MOSS)
	_draw_bugs()


func _draw_bugs() -> void:
	for b: Array in _bugs:
		var p: Vector2 = (b[0] as Vector2).floor()
		var t: float = b[2]
		if p.x < -9999.0 or _solido(p):
			continue
		var bicho: Tipo = b[4]
		if bicho == Tipo.FAZENDA and _arte_borboleta:
			# borboleta da arte: 16 fases da batida de asa, cor por bicho (linha 0 ou 1)
			_quadro(ART_BORBOLETA, int(t) % 2, int(_time * FPS_BORBOLETA + t * 5.0), p - Vector2(4, 4))
			continue
		if bicho == Tipo.BREJO:
			# vaga-lume: a luz pulsa no tempo de cada bicho (com a arte, a tira de 16 quadros)
			if _arte_vagalume:
				_quadro(ART_VAGALUME, 0, int(_time * FPS_VAGALUME + t * 7.0), p - Vector2(4, 4),
					(b[1] as Vector2).x < 0.0)
			else:
				var s := sin(_time * 3.0 + t * 2.0)
				if s > 0.3:
					draw_rect(Rect2(p.x, p.y, 1, 1), VAGALUME)
				elif s > -0.2:
					draw_rect(Rect2(p.x, p.y, 1, 1), VAGALUME_FRACO)
			continue
		if bicho == Tipo.LAGO and _arte_libelula:
			# libelula da arte: olha para onde voa (a arte olha para a direita)
			var esq := (b[1] as Vector2).x < 0.0
			_quadro(ART_LIBELULA, 0, int(_time * FPS_LIBELULA + t * 5.0), p - Vector2(4, 4), esq)
			continue
		match bicho:
			Tipo.FAZENDA:  # borboleta: asas abrindo e fechando
				var open := int(_time * 8.0 + t) % 2 == 0
				var cores: Array = BUTTERFLY[int(t) % 2]
				for a: Vector2i in (BUTTERFLY_OPEN if open else BUTTERFLY_SHUT):
					draw_rect(Rect2(p.x + a.x, p.y + a.y, 1, 1), cores[0])
				for a: Vector2i in (BUTTERFLY_TIP_OPEN if open else BUTTERFLY_TIP_SHUT):
					draw_rect(Rect2(p.x + a.x, p.y + a.y, 1, 1), cores[1])
				draw_rect(Rect2(p.x, p.y - (0 if open else 1), 1, 2 if open else 3), BUTTERFLY_BODY)
			Tipo.LAGO:  # libelula azul, olhando para onde voa
				var flick := int(_time * 20.0 + t) % 2 == 0
				var s := 1.0 if (b[1] as Vector2).x >= 0.0 else -1.0
				for a: Vector2i in (DRAGONFLY_WINGS_UP if flick else DRAGONFLY_WINGS_OPEN):
					draw_rect(Rect2(p.x + a.x * s, p.y + a.y, 1, 1), DRAGONFLY_WING)
				draw_rect(Rect2(p.x - 3.0 if s > 0.0 else p.x - 1.0, p.y, 5, 1), DRAGONFLY)
				draw_rect(Rect2(p.x + 2.0 * s, p.y - 1.0, 1, 2), DRAGONFLY_HEAD)
			Tipo.TORRE:  # poeira na luz: dois tons opacos e um tempo sumida, sem alfa
				var s := sin(_time * 2.0 + t * 3.0)
				if s > 0.2:
					draw_rect(Rect2(p.x, p.y, 1, 1), DUST)
				elif s > -0.5:
					draw_rect(Rect2(p.x, p.y, 1, 1), DUST_DIM)
