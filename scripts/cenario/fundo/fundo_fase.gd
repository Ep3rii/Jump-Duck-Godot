class_name FundoFase
extends Node2D
## Cenario de fundo de uma fase, todo em TileMapLayer parados no nivel (pedido 2026-12-21: nao ha
## parallax nenhum no jogo; nada aqui segue a camera nem anda). Ao _ready le o tema e monta as camadas:
## ar livre = CeuFundo (ceu pela fase, nuvens pelo clima) + ArLivreFundo; torre por dentro = TorreFundo.
##
## Este no e a borda com o autoload Game. De fora perguntam: por_dentro(), eh_brejo() (tilesets,
## ambiente, caixa de texto) e a luz (luz.gd: luz_ambiente, usa_luzes, luzes).

const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")
const T := 16
## Tiles alem da sala para cada lado: menu e cutscenes mostram um pouco alem dela.
const SOBRA := 8
const LUZ_JANELA_RAIO := 44.0
const LUZ_JANELA_FORCA := 0.75
## Penumbra do trecho escuro: o cenario continua legivel (decisao do dono, 2026-12-21).
const LUZ_PENUMBRA := Color(0.5, 0.56, 0.68)
## Fundo do poco (fase 9): mais fechado que a noite da torre; o pato e as tochas abrem o claro.
const LUZ_FUNDO_DO_POCO := Color(0.42, 0.46, 0.64)
const PASSAGEM_PARA_O_ESCURO := 160.0  # px
const SEM_CELEIRO := Vector2i(-1, -1)
## Passagem entre dois temas: quadriculado parado no mundo, cada vez mais cheio de 'de' a 'ate' (px).
const SHADER_PASSAGEM := """
shader_type canvas_item;
uniform float de;
uniform float ate;
varying vec2 mundo;
//BAYER

void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

void fragment() {
	float k = clamp((mundo.x - de) / (ate - de), 0.0, 1.0);
	if (k <= bayer4(mundo)) {
		discard;
	}
}
"""

@export var tema := TemasFundo.Tema.CAMPO
## Tiles que a base do fundo sobe em relacao ao fundo da sala (fase alta: os montes na altura do
## caminho).
@export var sobe := 0
## Celula do mundo do canto de cima/esquerda do celeiro do fundo ((-1, -1) = sem celeiro).
@export var celeiro := SEM_CELEIRO
## Tema que toma o lugar do primeiro entre estes dois x do mundo (0, 0 = a fase tem um tema so).
@export var tema_do_fim := TemasFundo.Tema.CAMPO
@export var muda_entre := Vector2.ZERO
## A fase comeca do lado de fora da torre: a esquerda deste x (px) fica o tema de fora (0 = nao).
@export var fora_ate := 0.0
@export var tema_de_fora := TemasFundo.Tema.BREJO_FUNDO
## Trecho coberto e escuro no meio da fase, em x do mundo (px): comeca a escurecer, coberto de, coberto
## ate, claro de novo. Ali acendem as luzes e nao chove. (Tudo 0 = nao ha.)
@export var trecho_escuro := Vector4.ZERO
## Patio a ceu aberto no meio de uma fase por dentro da torre (claustro da fase 6), em x do mundo
## (px): ali o fundo e o ceu de 'tema_do_ceu' e so ali chove. (ZERO = nao ha.)
@export var ceu_aberto := Vector2.ZERO
## Chao do patio (y do mundo, px): o horizonte e as nuvens se apoiam nele e abaixo dele volta a parede de
## pedra. (0 = o fundo da sala.)
@export var chao_do_patio := 0.0
@export var tema_do_ceu := TemasFundo.Tema.TOPO
## Andares do lado de fora numa fase por dentro da torre (muralha da fase 8), em y do mundo (px): de cima
## a baixo dali o fundo e o ceu de 'tema_do_ceu', na largura toda. (ZERO = nao ha.)
@export var andares_abertos := Vector2.ZERO
## Fase vertical: deste y do mundo (px) para baixo e penumbra (0 = nao ha).
@export var escuro_abaixo_de := 0.0

var _janelas: Array[Vector2] = []


func _ready() -> void:
	add_to_group("luz")
	var colunas := ceili(Game.sala.room_width / float(T))
	var fachada := int(fora_ate / T)
	if TemasFundo.por_dentro(tema):
		_montar_torre(Vector2i(fachada if fachada > 0 else -SOBRA, colunas + SOBRA))
		if fachada > 0:
			_montar_ar_livre(tema_de_fora, Vector2i(-SOBRA, fachada), null)
		if ceu_aberto != Vector2.ZERO:
			_montar_ar_livre(tema_do_ceu, Vector2i(int(ceu_aberto.x / T), ceili(ceu_aberto.y / T)), null,
				Vector2(0.0, chao_do_patio))
		if andares_abertos != Vector2.ZERO:
			_montar_ar_livre(tema_do_ceu, Vector2i(-SOBRA, colunas + SOBRA), null, andares_abertos)
		return
	var faixa := Vector2i(-SOBRA, colunas + SOBRA)
	_montar_ar_livre(tema, faixa, null)
	if muda_entre != Vector2.ZERO:
		_montar_ar_livre(tema_do_fim, Vector2i(int(muda_entre.x / T), faixa.y), _material_da_passagem())
	if celeiro != SEM_CELEIRO:
		var camada := CamadaFundo.new("Celeiro", "celeiro", TemasFundo.do_tema(tema)["tinta"])
		camada.carimbar(celeiro, Rect2i(Vector2i.ZERO, camada.tamanho()), faixa)
		add_child(camada)


func por_dentro() -> bool:
	return TemasFundo.por_dentro(tema)


func eh_brejo() -> bool:
	return TemasFundo.eh_brejo(tema)


## Luz ambiente da fase (luz.gd multiplica a cena por ela).
func luz_ambiente() -> Color:
	var luz: Color = TemasFundo.do_tema(tema)["luz"]
	var meio := _meio_da_vista()
	if escuro_abaixo_de > 0.0:
		var y := Game.sala.cam_pos.y + Game.sala.view_size.y * 0.5
		return luz.lerp(LUZ_FUNDO_DO_POCO, clampf((y - escuro_abaixo_de) / PASSAGEM_PARA_O_ESCURO, 0.0, 1.0))
	if trecho_escuro != Vector4.ZERO:
		return luz.lerp(LUZ_PENUMBRA, escuridao_em(meio))
	if muda_entre == Vector2.ZERO:
		return luz
	return luz.lerp(TemasFundo.do_tema(tema_do_fim)["luz"], clampf(inverse_lerp(muda_entre.x, muda_entre.y, meio), 0.0, 1.0))


## So ha fontes de luz (tochas, janelas, brilho do pato e da chave) no escuro: torre e trecho escuro.
func usa_luzes() -> bool:
	return por_dentro() or escuridao_em(_meio_da_vista()) > 0.0


## 0 (claro) a 1 (penumbra) no x do mundo, pelo trecho_escuro.
func escuridao_em(x: float) -> float:
	var trecho := trecho_escuro
	if trecho == Vector4.ZERO:
		return 0.0
	return minf(clampf(inverse_lerp(trecho.x, trecho.y, x), 0.0, 1.0), clampf(inverse_lerp(trecho.w, trecho.z, x), 0.0, 1.0))


## Faixa de x (px) debaixo de teto, onde a chuva nao cai (ZERO = nenhuma).
func trecho_coberto() -> Vector2:
	return Vector2(trecho_escuro.y, trecho_escuro.z)


## Faixa de x (px) a ceu aberto numa fase por dentro: a chuva so cai nela (ZERO = em toda parte).
func trecho_aberto() -> Vector2:
	return ceu_aberto


## Luz de cada janela: [posicao, raio, cor, forca, true] (true = luz da parede, ver luz.gd).
func luzes() -> Array:
	return _janelas.map(func(centro: Vector2) -> Array:
		return [centro + Vector2(6.0, 14.0), LUZ_JANELA_RAIO, TemasFundo.do_tema(tema)["luz_janela"], LUZ_JANELA_FORCA, true])


func _meio_da_vista() -> float:
	return Game.sala.cam_pos.x + Game.sala.view_size.x * 0.5


## andares = y de cima e de baixo (px) quando o ceu nao vai do teto ao fundo da sala.
func _montar_ar_livre(qual: TemasFundo.Tema, faixa: Vector2i, passagem: ShaderMaterial,
		andares := Vector2.ZERO) -> void:
	var dados := TemasFundo.do_tema(qual)
	var base: float = Game.sala.room_height - sobe * T
	var alto := ceili(base / T) + SOBRA
	var fundo := sobe + SOBRA
	if andares != Vector2.ZERO:
		base = andares.y
		alto = int((andares.y - andares.x) / T)
		fundo = -1  # nada passa da base: dali para baixo e a parede
	var camadas := CeuFundo.montar(dados, ListaFases.clima_da_fase(Game.sala.room), faixa, alto)
	camadas.append_array(ArLivreFundo.montar(dados, faixa, fundo))
	for camada in camadas:
		camada.position.y = base
		camada.material = passagem
		add_child(camada, true)


## As janelas esperam o terreno da fase existir para escolher onde cabem.
func _montar_torre(faixa: Vector2i) -> void:
	for camada in TorreFundo.parede(TemasFundo.do_tema(tema), faixa, ceili(Game.sala.room_height / float(T))):
		add_child(camada)
	_montar_enfeites_da_torre.call_deferred(faixa)


func _montar_enfeites_da_torre(faixa: Vector2i) -> void:
	if not is_inside_tree():
		return
	var dados := TemasFundo.do_tema(tema)
	var sala := Rect2(faixa.x * T, 0.0, (faixa.y - faixa.x) * T, Game.sala.room_height)
	var lugares := LugaresTorre.new(TerrenoFixo.new(get_tree), _na_frente_da_parede()).escolher(sala, dados.get("dourado", false))
	for i in lugares.size():
		lugares[i] = lugares[i].filter(func(lugar: Vector2) -> bool: return not _no_ceu_aberto(lugar))
	_janelas.assign(lugares[0])
	for camada in TorreFundo.enfeites(dados, lugares[0], lugares[1], faixa, ceili(Game.sala.room_height / float(T))):
		_tira_do_ceu_aberto(camada)
		add_child(camada)


## Pecas do grupo na_frente_da_parede: cada uma diz o retangulo que tampa (caixa_na_frente).
func _na_frente_da_parede() -> Array[Rect2]:
	var caixas: Array[Rect2] = []
	for peca in get_tree().get_nodes_in_group("na_frente_da_parede"):
		caixas.append(peca.caixa_na_frente())
	return caixas


func _no_ceu_aberto(lugar: Vector2) -> bool:
	var no_patio := lugar.x >= ceu_aberto.x and lugar.x < ceu_aberto.y
	return no_patio or lugar.y >= andares_abertos.x and lugar.y < andares_abertos.y


## Janelas, estandartes e colunas da parede nao aparecem na frente do ceu.
func _tira_do_ceu_aberto(camada: TileMapLayer) -> void:
	for celula in camada.get_used_cells():
		if _no_ceu_aberto(celula * T + Vector2i(T, T) / 2):
			camada.erase_cell(celula)


func _material_da_passagem() -> ShaderMaterial:
	var shader := Shader.new()
	shader.code = PixelFx.com_bayer(SHADER_PASSAGEM)
	var material_novo := ShaderMaterial.new()
	material_novo.shader = shader
	material_novo.set_shader_parameter("de", muda_entre.x)
	material_novo.set_shader_parameter("ate", muda_entre.y)
	return material_novo
