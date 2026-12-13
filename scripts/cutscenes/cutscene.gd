extends Node2D
## Cutscene final (cena "cutscene_final"): no topo da torre o pato encontra a Pata e os dois
## olham o por do sol. Arte de tools/arte/revisao_08_cutscene.py: o ceu, as montanhas, as nuvens,
## o alto da torre e o ninho tem uma versao pintada para cada degrau de luz (PASSOS_LUZ, nada de
## tingir por codigo); a Pata (pata.png, 96 quadros), o casal de bico encostado (casal_final.png)
## e o coracao grande sao tiras de 16 quadros; o pato usa os sprites do jogador. O casal tambem
## pega a luz do poente: pato, Pata, casal e buque tem tiras '<nome>_poente' (os 6 degraus
## empilhados) e sao desenhados pela linha do degrau (_tira_luz); sem elas, nas cores originais.
## Linha do tempo em segundos (DURATION no total); ENTER / ESPACO / ESC pulam.
## No fim chama Game.finish_ending() (vai para os creditos).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")
const PlayerScript := preload("res://scripts/jogador/player.gd")
const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")
const CaixaTexto := preload("res://scripts/interface/caixa_texto.gd")
## O por do sol escurece o cenario em degraus (PASSOS_LUZ tons), nao num degrade continuo.
const PASSOS_LUZ := 6

const DURATION := 22.0
const FLOOR_Y := 140.0
const DUCK_STOP_X := 150.0
const PATA_START_X := 262.0
const PATA_STOP_X := 168.0
const PATA_PIVO := Vector2(8, 15)  # pes da Pata no quadro de 16 px (como o pato)

## Pata (pata.png, quadros de 16 px): blocos de 16 quadros por animacao.
const PATA_PARADA := 0
const PATA_ANDANDO := 16
const PATA_FELIZ := 32
const PATA_RECEBE := 64
const PATA_PULO := 80
## Pulinhos pintados: quantos px o quadro sobe em cada quadro do bloco (revisao_08_cutscene.py).
const SALTO_FELIZ := [0, 0, 1, 2, 4, 5, 4, 2, 1, 0, 0, 1, 3, 4, 2, 0]
const SALTO_PULO := [0, 0, 0, 0, 2, 5, 8, 10, 10, 9, 7, 4, 1, 0, 0, 0]
## Casal de bico encostado (casal_final.png: 16 quadros de 36x16, o pato tirado de pato_parado):
## o pato tem os pes em x = 8 e a Pata em x = 26 do quadro, os mesmos 18 px de DUCK_STOP_X a
## PATA_STOP_X. Entra quando os dois se viram um para o outro.
const CASAL := "casal_final"
const T_CASAL := 12.0
## Ceu de reserva (sem fundo/ceu_poente.png): faixas chapadas da Endesga 32 por degrau de luz.
const CEU_FAIXAS := [
	["#d77643", "#e4a672", "#feae34", "#fee761", "#ead4aa"],
	["#be4a2f", "#d77643", "#f77622", "#feae34", "#fee761"],
	["#b55088", "#e43b44", "#f77622", "#feae34", "#fee761"],
	["#68386c", "#b55088", "#e43b44", "#f6757a", "#feae34"],
	["#3a4466", "#68386c", "#b55088", "#e43b44", "#f6757a"],
	["#181425", "#262b44", "#3a4466", "#68386c", "#b55088"],
]
## Alto da torre pre-pintado (fundo/topo_torre_poente.png): canto de cima/esquerda no mundo.
const TORRE_ORIGEM := Vector2(-32, FLOOR_Y - 32.0)
## A tela tem 384x216 (TelaJanela.TELA) e a cena foi montada em 320x180: a camera mostra a cena
## centrada na horizontal e encostada embaixo; ceu, montanhas e torre cobrem a tela toda.
const CAM_POS := Vector2(-32, -36)
const ESQ := -32.0  # borda esquerda da tela, no mundo
const DIR := 352.0  # borda direita

var t := 0.0
var _done := false
var _letras_legenda := 0  # letras visiveis da legenda no quadro anterior (blip ao escrever)
var _duck: AnimatedSprite2D
var _anims := {}  # PlayerScript.anims() (lido uma vez, no _ready)
var _duck_luz := ""  # arte do pato com versao do poente (desenhada no _draw), ou ""
var _overlay: Node2D
var _sfx_heart := false
var _sfx_love := false
## O que o pato traz para a Pata (Pontuacao.buque_nivel, pelas flores colhidas): 0 nada, 1 uma flor,
## 2 buque pequeno, 3 buque grande.
var buque := 0
const BUQUE_ARTE := ["", "flor_unica", "buque_pequeno", "buque_grande"]
const BUQUE_TEXTO := ["SEM FLORES... MAS COM AMOR", "UMA FLOR PARA A PATA",
	"UM BUQUÊ PARA A PATA", "UM GRANDE BUQUÊ PARA A PATA!"]
const BUQUE_PIVO := Vector2(8, 15)


func _enter_tree() -> void:
	Game.leave_level()
	Game.sala.room = "cutscene_final"
	Game.sala.room_width = 320
	Game.sala.room_height = 180
	Game.sala.cam_pos = CAM_POS
	Game.sala.view_size = Vector2(TelaJanela.TELA)


func _ready() -> void:
	if Game.estado.game_state != "cutscene":
		Game.estado.game_state = "cutscene"
	var fl := Game.progresso.flores_colhidas()
	buque = Pontuacao.buque_nivel(fl.x, fl.y)
	var cam := Camera2D.new()
	cam.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT
	cam.position = CAM_POS
	add_child(cam)
	cam.make_current()
	# o pato com a arte nova: as animacoes do jogador e as poses de cutscene (give) que existirem
	_anims = PlayerScript.anims()
	_duck = Sprites.make_art_sprite(Sprites.art_frames(_anims), PlayerScript.ART_ORIGIN)
	_duck.position = Vector2(-16, FLOOR_Y)
	_duck.play("run")
	add_child(_duck)
	_overlay = Node2D.new()
	_overlay.z_index = 10
	# coracoes e textos desbotam em quadriculado (dither de Bayer), nunca por alfa
	_overlay.material = PixelFx.material_dither()
	_overlay.draw.connect(_draw_overlay)
	add_child(_overlay)


# ------------------------------------------------------------- linha do tempo
func _phase(a: float, b: float) -> float:
	return clampf((t - a) / (b - a), 0.0, 1.0)


func duck_x() -> float:
	return lerpf(-16.0, DUCK_STOP_X, _phase(0.5, 4.0))


## O pato: corre ate parar, estende o buque para a Pata que chega (give, se a tira existir e ele
## trouxer flores; a tira inteira cabe na janela T_GIVE) e fica parado.
const T_GIVE := Vector2(6.4, 7.4)


func duck_anim() -> String:
	if t > 0.5 and t < 4.0:
		return "run"
	if buque > 0 and t >= T_GIVE.x and t < T_GIVE.y and _duck != null \
			and _duck.sprite_frames.has_animation("give"):
		return "give"
	return "idle"


## Velocidade da tira 'give' para ela tocar inteira (sem laco) dentro de T_GIVE.
func _velocidade(anim: String) -> float:
	if anim != "give":
		return 1.0
	var sf := _duck.sprite_frames
	var dura := sf.get_frame_count(anim) / maxf(sf.get_animation_speed(anim), 0.001)
	return dura / (T_GIVE.y - T_GIVE.x)


func pata_x() -> float:
	return lerpf(PATA_START_X, PATA_STOP_X, _phase(5.0, 7.0))


## Quanto o sol ja se pos (0 = alto, 1 = atras das montanhas).
func sunset() -> float:
	return _phase(5.0, 18.0)


## O tom da luz do por do sol em degraus (0, 1/5 .. 1): o cenario escurece de tom em tom.
static func luz_degrau(k: float) -> float:
	return floorf(k * (PASSOS_LUZ - 1) + 0.5) / float(PASSOS_LUZ - 1)


## Indice do degrau (0 = tarde .. PASSOS_LUZ - 1 = noite) de um tom ja em degraus.
static func degrau(k: float) -> int:
	return clampi(int(roundf(k * (PASSOS_LUZ - 1))), 0, PASSOS_LUZ - 1)


## Desenha a versao do degrau 'd' de uma camada pre-pintada (tira vertical com PASSOS_LUZ
## copias empilhadas, '<nome>_poente'); sem ela, a camada original com as proprias cores.
func _camada(nome: String, x: float, y: float, d: int) -> void:
	var poente := nome + "_poente"
	if Sprites.has_art(poente):
		var tex := Sprites.art(poente)
		var h := tex.get_height() / float(PASSOS_LUZ)
		draw_texture_rect_region(tex, Rect2(x, y, tex.get_width(), h), Rect2(0, d * h, tex.get_width(), h))
	elif Sprites.has_art(nome):
		Sprites.draw_art(self, nome, x, y)


func casal_visivel() -> bool:
	return t >= T_CASAL and Sprites.has_art(CASAL)


## Tira '<nome>_poente' valida: 6 degraus empilhados da tira atual (mesma largura). Se a tira
## original mudar de tamanho (outro lote refez a arte) a versao do poente e ignorada.
func _tem_poente(nome: String) -> bool:
	var p := nome + "_poente"
	if not Sprites.has_art(p) or not Sprites.has_art(nome):
		return false
	var a := Sprites.art(nome)
	var b := Sprites.art(p)
	return a.get_width() == b.get_width() and a.get_height() * PASSOS_LUZ == b.get_height()


## Quadro q (de n) de uma tira com o pivo em 'pos' (como Sprites.draw_bicho), na linha do degrau
## de luz d da tira '<nome>_poente'; sem ela, a tira original nas proprias cores.
func _tira_luz(nome: String, q: int, n: int, pivo: Vector2, esquerda: bool, pos: Vector2, d: int) -> void:
	if not _tem_poente(nome):
		Sprites.draw_bicho(self, nome, q, n, pivo, esquerda, Color.WHITE, pos)
		return
	var tex := Sprites.art(nome + "_poente")
	var fw := tex.get_width() / float(n)
	var fh := tex.get_height() / float(PASSOS_LUZ)
	draw_set_transform(pos, 0.0, Vector2(-1, 1) if esquerda else Vector2.ONE)
	draw_texture_rect_region(tex, Rect2(-pivo, Vector2(fw, fh)), Rect2(posmod(q, n) * fw, d * fh, fw, fh))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## Nome da arte (relativo a assets/sprites/arte) da animacao atual do pato, se ela tiver versao
## do poente com o mesmo numero de quadros; "" = o _duck aparece como sprite normal.
func _duck_arte() -> String:
	if _duck == null:
		return ""
	var anim := String(_duck.animation)
	if not _anims.has(anim):
		return ""
	var caminho: String = _anims[anim][0]
	var nome := caminho.trim_prefix("res://assets/sprites/arte/").trim_suffix(".png")
	if not _tem_poente(nome):
		return ""
	if int(Sprites.art(nome).get_width() / 16) != _duck.sprite_frames.get_frame_count(_duck.animation):
		return ""
	return nome


func _process(delta: float) -> void:
	if _done:
		return
	t += delta
	_duck.position.x = floorf(duck_x())
	var anim := duck_anim()
	if _duck.animation != anim:
		_duck.speed_scale = _velocidade(anim)
		_duck.play(anim)
	# no fim o casal_final desenha os dois juntos; com a tira do poente o pato e desenhado no
	# _draw (o sprite continua contando os quadros, invisivel)
	_duck_luz = _duck_arte()
	_duck.visible = not casal_visivel() and _duck_luz == ""
	if t >= 4.5 and not _sfx_heart:
		_sfx_heart = true
		Game.audio.play_sfx("life")
	if t >= 7.0 and not _sfx_love:
		_sfx_love = true
		Game.audio.play_sfx("flower")
	var skip := t > 0.5 and (Input.is_action_just_pressed("confirm")
		or Input.is_action_just_pressed("pause") or Input.is_action_just_pressed("jump"))
	if t >= DURATION or skip:
		_finish()
		return
	queue_redraw()
	_overlay.queue_redraw()


func _finish() -> void:
	if _done:
		return
	_done = true
	Game.finish_ending()


# ------------------------------------------------------------------- desenho
func _draw() -> void:
	var sol := sunset()
	var k := luz_degrau(sol)  # tons do cenario em degraus; o sol desce liso
	var d := degrau(k)
	_draw_sky(d)
	_draw_stars(k)
	_draw_sun(sol)
	_camada("fundo/montanhas", -96.0, 24.0, d)
	# nuvens opacas: nada do ceu ou das estrelas aparece atraves delas
	_camada("fundo/nuvem_grande", floorf(-40.0 + t * 2.0), 14.0, d)
	_camada("fundo/nuvem_media", floorf(150.0 + t * 1.2), 38.0, d)
	_draw_tower_top(d)
	_draw_nest(d)
	if casal_visivel():
		_draw_buque(d)  # o buque fica atras dela, segurado pela asa
		_draw_casal(d)
	else:
		_draw_pata(d)
		_draw_buque(d)
		_draw_duck(d)


## O pato pela tira do poente do degrau d (mesmo quadro e pivo do sprite _duck).
func _draw_duck(d: int) -> void:
	if _duck_luz == "" or not Sprites.has_art(_duck_luz):
		return
	var n := _duck.sprite_frames.get_frame_count(_duck.animation)
	_tira_luz(_duck_luz, _duck.frame, n, PlayerScript.ART_ORIGIN, _duck.flip_h, _duck.position, d)


## Onde fica o buque: na frente do pato ate ele entregar (7,4 s a 8,2 s), depois com a Pata
## (na frente dela: olhando para o pato ate 9 s, depois para o sol). x, y = pivo (pe do cabo).
func buque_pos() -> Vector2:
	var com_pato := Vector2(floorf(duck_x()) + 7.0, FLOOR_Y - 2.0)
	var frente := -7.0 if t < 9.0 else 7.0
	var com_pata := Vector2(floorf(pata_x()) + frente, FLOOR_Y - 2.0)
	return com_pato.lerp(com_pata, _phase(7.4, 8.2)).floor()


func _draw_buque(d: int) -> void:
	if buque <= 0 or t < 0.5 or duck_anim() == "give":  # na tira 'give' o pato ja segura o buque
		return
	var arte: String = BUQUE_ARTE[buque]
	if not Sprites.has_art(arte):
		return
	var q := int(t * 12.0) % 16
	var olha_esq := t >= 8.2 and t < 9.0  # com a Pata, virado para o lado dela
	var pos := buque_pos()
	if casal_visivel():
		pos = Vector2(floorf(PATA_STOP_X) + 7.0, FLOOR_Y - 2.0)
	_tira_luz(arte, q, 16, BUQUE_PIVO, olha_esq, pos, d)


## O casal de bico encostado: o pato com os pes em x = 8 do quadro, no lugar dele (pivo zero: o
## canto de cima/esquerda do quadro de 36x16 fica em 'pos').
func _draw_casal(d: int) -> void:
	var q := int((t - T_CASAL) * 10.0) % 16
	_tira_luz(CASAL, q, 16, Vector2.ZERO, false, Vector2(floorf(DUCK_STOP_X) - 8.0, FLOOR_Y - 15.0), d)


## Ceu do degrau de luz d: a coluna d de fundo/ceu_poente.png (1 px de largura, altura da tela)
## esticada na horizontal; sem ela, 5 faixas chapadas de CEU_FAIXAS.
func _draw_sky(d: int) -> void:
	if Sprites.has_art("fundo/ceu_poente"):
		var tex := Sprites.art("fundo/ceu_poente")
		draw_texture_rect_region(tex, Rect2(ESQ, CAM_POS.y, DIR - ESQ, tex.get_height()),
			Rect2(d, 0, 1, tex.get_height()))
		return
	var faixas: Array = CEU_FAIXAS[d]
	var alto := float(TelaJanela.TELA.y) / faixas.size()
	for i in faixas.size():
		draw_rect(Rect2(ESQ, CAM_POS.y + i * alto, DIR - ESQ, ceilf(alto)), Color(faixas[i]))


func _draw_stars(k: float) -> void:
	# estrelas opacas: com a noite chegando acendem mais delas (e nao mais forte); cada uma
	# pisca entre branco e cinza-azulado da paleta, e no apagar some de vez
	var a := clampf((k - 0.5) * 2.0, 0.0, 1.0)
	if a <= 0.0:
		return
	for i in 24:
		if a <= float((i * 7) % 24) / 24.0:
			continue
		var x := ESQ + fposmod(i * 67.0 + 13.0, DIR - ESQ)
		var y := CAM_POS.y + fposmod(i * 29.0 + 7.0, 90.0 - CAM_POS.y)
		var tw := sin(t * 3.0 + i)
		if tw > -0.6:
			draw_rect(Rect2(floorf(x), floorf(y), 1, 1), ESTRELA if tw > 0.2 else ESTRELA_FRACA)


## Sol da arte dos fundos (16 quadros), descendo, sempre com as cores do proprio sprite.
const ESTRELA := Color("#ffffff")
const ESTRELA_FRACA := Color("#8b9bb4")


func _draw_sun(k: float) -> void:
	var c := Vector2(252, floorf(lerpf(62.0, 132.0, k)))
	Sprites.draw_art(self, "fundo/sol", c.x - 24.0, c.y - 24.0, int(t * 4.5) % 16, 16)


## Topo da torre: muro baixo com ameias ao fundo (mais escuro) e o piso em lajes, ja pintado
## por degrau de luz (fundo/topo_torre_poente.png). Sem ele, monta com o tileset de pedra das
## fases nas cores originais.
func _draw_tower_top(d: int) -> void:
	if Sprites.has_art("fundo/topo_torre_poente"):
		_camada("fundo/topo_torre", TORRE_ORIGEM.x, TORRE_ORIGEM.y, d)
		return
	var claro := Color.WHITE
	var fundo := Color.WHITE
	var tiles := Sprites.art("tileset_pedra")
	for i in range(-2, 22):
		var x := i * 16.0
		if posmod(i, 2) == 0:
			# ameia: continua o muro (tile de miolo embaixo) e tem contorno em cima e dos
			# lados, sem linha na base (tile 25, topo de coluna)
			_bloco_pedra(tiles, 13, x, FLOOR_Y - 16.0, fundo)
			_bloco_pedra(tiles, 25, x, FLOOR_Y - 32.0, fundo)
		else:
			# vao entre ameias: o muro tem a capa de cima (tile 5)
			_bloco_pedra(tiles, 5, x, FLOOR_Y - 16.0, fundo)
		_bloco_pedra(tiles, 5, x, FLOOR_Y, claro)  # laje do piso
		_bloco_pedra(tiles, 13, x, FLOOR_Y + 16.0, claro)
		_bloco_pedra(tiles, 13, x, FLOOR_Y + 32.0, claro)


func _bloco_pedra(tiles: Texture2D, idx: int, x: float, y: float, cor: Color) -> void:
	draw_texture_rect_region(tiles, Rect2(x, y, 16, 16), Rect2((idx % 4) * 16.0, (idx / 4) * 16.0, 16, 16), cor)


func _draw_nest(d: int) -> void:
	# ninho de 20x8, apoiado no piso (ninho_poente.png: escurece com o piso, em degraus)
	_camada("ninho", 260.0, FLOOR_Y - 8.0, d)


## A Pata (assets/sprites/arte/pata.png, 16 quadros por animacao): parada, pulo alegre quando
## ve o pato, andando, feliz, recebe o buque (abraca e fica balancando) e parada olhando o sol.
## Com a tira antiga (48 quadros) usa so parada/andando/feliz e o pulinho por codigo.
func pata_quadro() -> Vector2i:  # x = quadro, y = px que o quadro sobe (pulos pintados)
	var nova := Sprites.art("pata").get_width() >= 96 * 16
	var q := PATA_PARADA + int(t * 8.0) % 16
	if t > 4.2 and t < 4.8:
		if nova:
			var i := clampi(int(_phase(4.2, 4.8) * 16.0), 0, 15)
			return Vector2i(PATA_PULO + i, SALTO_PULO[i])
		return Vector2i(q, int(floorf(sin(_phase(4.2, 4.8) * PI) * 8.0)))
	if t > 5.0 and t < 7.0:
		return Vector2i(PATA_ANDANDO + int(t * 20.0) % 16, 0)
	if nova and t >= 7.4 and t < 9.0:
		# abraca o buque (0..15 uma vez) e depois balanca abracada (8..15 em laco)
		var r := int((t - 7.4) * 16.0)
		return Vector2i(PATA_RECEBE + (r if r < 16 else 8 + (r - 16) % 8), 0)
	if t > 7.0 and t < 9.5:
		var f := int(t * 16.0) % 16
		return Vector2i(PATA_FELIZ + f, SALTO_FELIZ[f] if nova else 0)
	return Vector2i(q, 0)


func _draw_pata(d: int) -> void:
	var x := floorf(pata_x())
	var pq := pata_quadro()
	var n := int(Sprites.art("pata").get_width() / 16)
	var face := -1.0 if t < 9.0 else 1.0  # olha para o pato; depois para o sol
	# draw_bicho poe o pivo (os pes) no ponto do deslocamento
	_tira_luz("pata", pq.x, n, PATA_PIVO, face < 0.0, Vector2(x, FLOOR_Y - pq.y), d)


# --------------------------------------------------------- textos e coracoes
func _draw_overlay() -> void:
	# coracaozinho quando ela ve o pato e coracao grande quando se encontram
	if t > 4.5 and t < 6.5:
		var p := _phase(4.5, 6.5)
		_heart(_overlay, Vector2(pata_x(), FLOOR_Y - 30 - p * 14.0), 1.0 - p)
	if t > 7.0:
		var p := _phase(7.0, 9.0)
		var mid := (DUCK_STOP_X + PATA_STOP_X) * 0.5
		var a := 1.0 if t < 16.0 else 1.0 - _phase(16.0, 18.0)
		var batida := t - 9.0 if p >= 1.0 else -1.0
		_big_heart(_overlay, Vector2(mid, FLOOR_Y - 34 - p * 10.0), p, a, batida)
	# legendas na caixa de texto do jogo, letra a letra (passam sozinhas, pelo tempo)
	var letras := 0
	if t > 8.3 and t < 11.0:
		var ab := _phase(8.3, 8.9) * (1.0 - _phase(10.3, 10.9))
		letras = CaixaTexto.desenha_legenda(_overlay, Vector2(160, 160), BUQUE_TEXTO[buque], t - 8.3,
			CaixaTexto.MADEIRA, CaixaTexto.COR_TEXTO, ab)
	if t > 11.0 and t < 18.0:
		var a := _phase(11.0, 12.5) * (1.0 - _phase(17.0, 18.0))
		letras = CaixaTexto.desenha_legenda(_overlay, Vector2(160, 160), "JUNTOS, ENFIM.", t - 11.0,
			CaixaTexto.MADEIRA, CaixaTexto.COR_TEXTO, a)
	if letras > _letras_legenda and letras / CaixaTexto.BLIP_A_CADA != _letras_legenda / CaixaTexto.BLIP_A_CADA:
		Game.audio.tocar_blip()
	_letras_legenda = letras
	if t > 18.5:
		_fading_text(Vector2(160, 92), "FIM", Color(1, 0.86, 0.3), _phase(18.5, 19.5), 3.0)
	if t > 1.0:
		_dica_pular()


## "ENTER: PULAR" no canto de baixo: sobre as lajes claras do piso o texto sumia, entao vai
## numa faixa escura (#181425, Endesga 32) encostada no canto, em branco opaco com sombra.
## A faixa e opaca (o overlay transforma alfa em quadriculado).
const DICA := "ENTER: PULAR"
const DICA_FUNDO := Color("#181425")
const DICA_SOMBRA := Color("#181425")


func _dica_pular() -> void:
	var w := PixelFont.width(DICA)
	var x := DIR - 4.0
	_overlay.draw_rect(Rect2(floorf(x - w - 3.0), 168.0, DIR - floorf(x - w - 3.0), 180.0 - 168.0), DICA_FUNDO)
	PixelFont.draw_plain(_overlay, x + 1.0, 175.0, DICA, DICA_SOMBRA, PixelFont.RIGHT)
	PixelFont.draw_plain(_overlay, x, 174.0, DICA, Color.WHITE, PixelFont.RIGHT)


## Texto centralizado com sombra que tambem desbota (a sombra da fonte e opaca); no overlay o
## alfa vira dither: o texto some/aparece em quadriculado de 1 px.
func _fading_text(at: Vector2, text: String, col: Color, alpha: float, scale: float) -> void:
	if alpha <= 0.01:
		return
	var sh := Color(PixelFont.SHADOW, alpha)
	PixelFont.draw_plain(_overlay, at.x + scale, at.y + scale, text, sh, PixelFont.CENTER, scale)
	PixelFont.draw_plain(_overlay, at.x, at.y, text, Color(col, alpha), PixelFont.CENTER, scale)


## Coracaozinho (a mesma arte do HUD, 16x16, 1:1) centrado em c.
static func _heart(ci: CanvasItem, c: Vector2, alpha: float) -> void:
	Sprites.draw_frame(ci, "coracao", Rect2(floorf(c.x - 8.0), floorf(c.y - 8.0), 16, 16), 0,
		Color(1, 1, 1, alpha))


## Coracao grande crescendo (p de 0 a 1): o sprite coracao_grande (16 tamanhos de 32x32,
## sempre 1:1), quadro = p * 15. Depois de crescido (batida >= 0, em segundos) bate trocando de
## tamanho (15, 13, 14, 15...), nunca ampliando por codigo.
const BATIDA := [15, 15, 13, 14, 15, 15, 15, 15]


static func _big_heart(ci: CanvasItem, c: Vector2, p: float, alpha: float, batida := -1.0) -> void:
	var q := clampi(int(p * 15.0), 0, 15)
	if batida >= 0.0:
		q = BATIDA[int(batida * 8.0) % BATIDA.size()]
	Sprites.draw_coracao_grande(ci, c.floor(), q, Color(1, 1, 1, alpha))
