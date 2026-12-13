@tool
class_name Dica
extends Node2D
## Placa de madeira com dica. Com o pato bem perto (ALCANCE) aparece so uma setinha para CIMA
## piscando em cima da placa; o texto abre num balao quando o jogador aperta CIMA (no celular, o
## CIMA do direcional) e e escrito letra a letra. Apertar CIMA de novo ou se afastar fecha.
## Quem nao quer ler so passa reto. Agarrar cipo/escada (CIMA tambem) nao abre a placa.
## Use "|" para quebrar linha (ex.: "ESPAÇO NO AR:|PULO DUPLO").
## Origem = pe da placa, no chao.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const PixelFont := preload("res://scripts/interface/pixel_font.gd")
const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")

@export_multiline var texto := "DICA":
	set(v):
		texto = v
		queue_redraw()
## Distancia horizontal (px, do pe da placa ao pato) em que a setinha de ler aparece.
@export var alcance := 16.0
## Diferenca de altura (px) aceita entre o pe da placa e o do pato.
const ALTURA_LER := 20.0
## Largura maxima do texto no balao (px): linhas maiores quebram nas palavras.
const LARGURA_BALAO := 200.0

## Cores da reserva (sem a arte da caixa); animal.gd tambem usa.
const COL_BUBBLE := Color("#193c3e")  # Endesga 32, igual ao painel da UI
const COL_BUBBLE_EDGE := Color("#63c74d")

var _show := 0.0  # 0..1 (aparece/desaparece suave)
## O pato esta no alcance de leitura (a setinha aparece; CIMA abre). animal.gd usa para conversar.
var perto := false
## O jogador abriu a placa (CIMA) e o texto esta no balao.
var aberta := false
## Letras do texto ja escritas (maquina de escrever).
var _letras := 0.0
var _icone_t := 0.0
## A placa de madeira fica num filho interno com z relativo -100 (Dicas -450 -> -550): atras
## do pato (Jogador -500), na frente do terreno. So o balao fica neste no, acima do pato.
const Z_PLACA := -100


## O balao e desenhado num CanvasLayer interno (camada 6, seguindo a camera): acima da
## pelicula de luz (luz.gd, camada 5) para o texto sair em branco puro, e abaixo do HUD (10).
const CAMADA_BALAO := 6
## Margem (px de jogo) entre o balao e a borda da tela.
const MARGEM_TELA := 2.0

var _balao: Node2D = null

## dica.png (tools/arte/revisao_06_mecanismos.py): 16 quadros de 16x20. 0 = placa parada; com o
## pato perto ela balanca de leve e um brilho corre pela tabua (laco a DICA_FPS); com ele longe,
## termina o balanco e para no 0. A arte antiga (1 quadro) continua valendo.
const DICA_QUADROS := 16
const DICA_FPS := 10.0
var _placa: Node2D = null
var _dica_q := 0.0


func _ready() -> void:
	add_to_group("dica")
	add_to_group("placa_leitura")
	var placa := Node2D.new()
	placa.name = "Placa"
	placa.z_index = Z_PLACA
	placa.draw.connect(func() -> void:
		# placa de madeira (dica.png, 16x20 no jogo); o pe do poste fica na origem
		var n := maxi(1, roundi(Sprites.art("dica").get_width() / 16.0))
		var q := 0 if n < DICA_QUADROS else clampi(int(_dica_q), 0, DICA_QUADROS - 1)
		Sprites.draw_art(placa, "dica", -8.0, -20.0, q, n))
	add_child(placa, false, Node.INTERNAL_MODE_FRONT)
	_placa = placa
	# o balao aparece e some em pixel (alfa quadriculado em degraus, nunca meio transparente)
	material = PixelFx.material_dither()
	if not Engine.is_editor_hint():
		# no editor o CanvasLayer nao aparece na vista 2D: la o balao vai direto no _draw()
		var cl := CanvasLayer.new()
		cl.name = "CamadaBalao"
		cl.layer = CAMADA_BALAO
		cl.follow_viewport_enabled = true
		add_child(cl, false, Node.INTERNAL_MODE_FRONT)
		_balao = Node2D.new()
		_balao.name = "Balao"
		_balao.material = PixelFx.material_dither()
		_balao.draw.connect(func() -> void: _desenha_balao(_balao))
		cl.add_child(_balao)


func _lines() -> PackedStringArray:
	return TextoCaixa.quebra(texto, LARGURA_BALAO)


## O pato pode abrir a placa agora? (vivo, no chao e nao agarrado em cipo/escada nem nadando)
func _pode_ler(p: Player) -> bool:
	return p.corpo.player_state == "alive" and not p.corpo.climbing and p.corpo.swim == "none"


func _process(delta: float) -> void:
	var target := 0.0
	if Engine.is_editor_hint():
		target = 1.0
		aberta = true
		_letras = 1e9
	else:
		var p := get_tree().get_first_node_in_group("player") as Player
		perto = p != null and Game.estado.game_state == "playing" \
			and absf(p.position.x - position.x) < alcance \
			and absf(p.position.y - position.y) < ALTURA_LER
		if not perto:
			aberta = false
		elif not _pode_ler(p):
			aberta = false  # agarrou o cipo/escada com o mesmo CIMA (ou caiu na agua)
		elif Input.is_action_just_pressed("up"):
			aberta = not aberta
			_letras = 0.0
			Game.audio.play_sfx("select")
		if aberta:
			target = 1.0
	var before := _show
	var icone_antes := _icone_t
	_show = move_toward(_show, target, delta * 6.0)
	_icone_t = _icone_t + delta if perto and not aberta else 0.0
	_escreve(delta)
	_balanca(delta)
	_redesenha_balao(before, icone_antes)


## Maquina de escrever do balao aberto, com o blip a cada BLIP_A_CADA letras.
func _escreve(delta: float) -> void:
	if not aberta or Engine.is_editor_hint():
		return
	var linhas := _lines()
	var total := MaquinaEscrever.total_letras(linhas)
	var antes := int(_letras)
	if antes >= total:
		return
	_letras = minf(float(total), _letras + delta * MaquinaEscrever.LETRAS_POR_SEG)
	for k in range(antes, int(_letras)):
		if k % MaquinaEscrever.BLIP_A_CADA == 0 and not MaquinaEscrever.eh_espaco(linhas, k):
			Game.audio.tocar_blip()
			break


## Redesenha o balao/seta. `icone_antes` e o _icone_t do quadro anterior: quando o pato
## se afasta sem abrir a placa, _icone_t volta a 0 e ainda falta um ultimo desenho (vazio)
## para apagar a seta de ler; sem ele a seta ficava presa sobre a placa.
func _redesenha_balao(before: float, icone_antes: float = 0.0) -> void:
	if _balao != null:
		_balao.visible = is_visible_in_tree()
		if _show > 0.0 or before > 0.0 or perto or _icone_t > 0.0 or icone_antes > 0.0:
			# acompanha a placa e a camera (o balao se prende a borda da tela)
			_balao.global_transform = global_transform
			_balao.queue_redraw()
	elif _show != before or Engine.is_editor_hint():
		queue_redraw()


## Balanco da placa: roda enquanto o pato esta perto e termina o laco ao sair.
func _balanca(delta: float) -> void:
	if Engine.is_editor_hint() or _placa == null:
		return
	if not perto and _show <= 0.0 and _dica_q <= 0.0:
		return
	var antes := int(_dica_q)
	_dica_q += delta * DICA_FPS
	if _dica_q >= DICA_QUADROS:
		_dica_q = fposmod(_dica_q, DICA_QUADROS) if (perto or _show > 0.0) else 0.0
	if int(_dica_q) != antes:
		_placa.queue_redraw()


## O balao com o texto esta aberto (o jogador apertou CIMA perto da placa).
func is_showing() -> bool:
	return _show > 0.5


func _draw() -> void:
	if _balao == null:
		_desenha_balao(self)


## Altura (px acima do pe) onde fica a setinha de ler e o bico do balao: logo acima da placa.
func _topo() -> float:
	return -22.0


## Desenha o balao (ou a setinha de ler) em `n` (coordenadas locais da placa: origem no pe).
func _desenha_balao(n: CanvasItem) -> void:
	if _show <= 0.01:
		_desenha_seta_de_ler(n)
		return
	var lines := _lines()
	var tam := TextoCaixa.tamanho_caixa(lines)
	var canto := _canto_do_balao(tam.x, tam.y)
	# a caixa fica opaca por mais tempo que o texto: no fade o texto some primeiro (o material de
	# dither troca o alfa por pixels cheios ou vazios)
	var a_caixa := minf(1.0, _show * 2.0)
	var a_texto := clampf(_show * 2.0 - 1.0, 0.0, 1.0)
	var tema := MolduraCaixa.tema_da_cena(get_tree()) if is_inside_tree() else MolduraCaixa.MADEIRA
	MolduraCaixa.desenha_caixa(n, Rect2(canto, Vector2(tam.x, tam.y)), tema, a_caixa)
	# bico sobre a placa, sempre encostado no balao (embaixo da moldura, por cima da sombra)
	var px := clampf(-4.0, canto.x + 2.0, canto.x + tam.x - 10.0)
	MolduraCaixa.desenha_bico(n, px, canto.y + tam.y - 1.0, tema, a_caixa)
	if a_texto <= 0.0:
		return
	TextoCaixa.desenha_linhas(n, canto.x + floorf(tam.x * 0.5), canto.y + TextoCaixa.PAD_Y, lines,
		int(_letras), Color(TextoCaixa.COR_TEXTO, a_texto), PixelFont.CENTER)


## Balao fechado com o pato perto: a setinha de ler sobre a placa.
func _desenha_seta_de_ler(n: CanvasItem) -> void:
	if not perto or aberta or Engine.is_editor_hint():
		return
	var t := IconesCaixa.ICONE_LER_TAM
	IconesCaixa.desenha(n, IconesCaixa.ICONE_LER, -floorf(t.x * 0.5), _topo() - t.y, _icone_t)


## Canto superior esquerdo do balao de bw x h px: centrado acima da placa (subindo no fade), preso
## dentro da tela e sempre na grade de pixels do jogo (inclusive durante o fade).
func _canto_do_balao(bw: float, h: float) -> Vector2:
	var canto := Vector2(floorf(-bw * 0.5), _topo() - 4.0 - h - floorf((1.0 - _show) * 6.0))
	if not Engine.is_editor_hint() and is_inside_tree():
		canto = _preso_na_tela(canto, bw)
	return canto.floor()


## Prende o balao dentro da area visivel da camera (coordenadas locais da placa).
func _preso_na_tela(canto: Vector2, bw: float) -> Vector2:
	var inv := get_global_transform_with_canvas().affine_inverse()
	var vr := get_viewport_rect()
	var tl := inv * (vr.position + Vector2(MARGEM_TELA, MARGEM_TELA))
	var br := inv * (vr.end - Vector2(MARGEM_TELA, MARGEM_TELA))
	var left := minf(tl.x, br.x)
	var right := maxf(tl.x, br.x)
	if right - left >= bw:
		canto.x = floorf(clampf(canto.x, left, right - bw))
	if canto.y < minf(tl.y, br.y):
		canto.y = ceilf(minf(tl.y, br.y))
	return canto
