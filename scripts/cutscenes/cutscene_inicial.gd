extends Node2D
## Cutscene inicial (cena "cutscene_inicial"): numa manha na fazenda o pato e a Pata passeiam
## entre os bichos e ele da uma flor para ela. Uma sombra cruza o ceu e assusta os bichos; o
## Rei Gaviao mergulha, agarra a Pata (a flor cai), provoca o pato e voa para a torre. O pato
## guarda a flor, toma coragem e parte para salva-la. Abre o jogo novo (Game.start_new_game) e
## termina no tutorial (Game.finish_intro).
## Cenario: o fundo das fases (parallax.gd, manha, torre bem longe), chao de grama, celeiro,
## cerca, arvore e os bichos da fazenda; pato e Pata com a arte do jogo; o Rei Gaviao com a
## arte do chefe. Linha do tempo em segundos (DURATION, ~38 s, ritmo calmo); ENTER / ESPACO /
## ESC pulam.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")
const PlayerScript := preload("res://scripts/jogador/player.gd")
const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")
const ParallaxScript := preload("res://scripts/cenario/parallax.gd")
const CaixaTexto := preload("res://scripts/interface/caixa_texto.gd")

const DURATION := 38.0
const FLOOR_Y := 176.0  # topo do chao (px do mundo = px da tela: a camera fica parada em 0,0)
const DUCK_START := -20.0
const DUCK_STOP := 162.0  # para entre o celeiro e a cerca (nao some na porta do celeiro)
const CERCA_X := 200.0  # canto esquerdo da cerca (entre o casal parado e a arvore)
const CERCA_N := 6  # mouroes da cerca (quadros de 16 px da tira cenario/cerca)
const PATA_GAP := 20.0  # a Pata anda ao lado, um pouco a frente
const PATA_PIVO := Vector2(8, 15)
## pata.png (tools/arte/revisao_08_cutscene.py): blocos de 16 quadros. Agarrada = pendurada pelas
## costas, desenhada com o pivo no ponto de agarre (o alto das costas) em vez dos pes.
const PATA_ANDANDO := 16
const PATA_FELIZ := 32
const PATA_AGARRADA := 48
const PATA_RECEBE := 64
const PATA_PIVO_AGARRADA := Vector2(5, 6)
## Rei Gaviao: chefe_gaviao.png, a mesma tira do chefe (gaviao_chefe.gd: 192 quadros de 48 por
## linha, 5 linhas de dano; aqui so a linha 0). Blocos, tamanho do quadro e pivo vem de la
## (B_VOO, B_GRITO, B_MERGULHO, _quadro_arte(), _n_quadros(), _pivo()): refazer a arte nao
## desalinha a cutscene.
const GaviaoChefe := preload("res://scripts/chefes/gaviao_chefe.gd")
const GAVIAO := GaviaoChefe.ARTE
const GAVIAO_INICIO := Vector2(430, -40)
const GAVIAO_PAIRA := Vector2(232, 92)  # pairando para provocar o pato
const GAVIAO_SAIDA := Vector2(340, -60)  # para o alto, rumo a torre ao fundo (a direita)
## Ponto das garras (onde ele segura a Pata pelas costas), a partir do centro do gaviao olhando
## para a ESQUERDA (como na hora de agarrar); virado para a direita o x troca de sinal (garras()).
const GARRAS := Vector2(-4, 9)

# --- momentos (s)
const T_PARA := 5.0  # o casal chega e para
const T_FLOR := 5.6  # o pato mostra a flor
const T_ENTREGA := 7.6  # a flor vai para a Pata (ate 8,4)
const T_SOMBRA := 11.0  # a sombra cruza o chao (ate 12,6)
const T_MERGULHO := 14.0  # o gaviao mergulha (ate T_AGARRA)
const T_AGARRA := 15.4  # agarra a Pata (a flor cai)
const T_SOBE := 16.0  # sobe ate pairar (ate T_PAIRA)
const T_PAIRA := 17.0  # paira e provoca (ate T_VOA)
const T_VOA := 23.0  # voa para a torre (ate 25,4)
const T_PEGA_FLOR := 28.8  # o pato volta e pega a flor (ate 30,0)
const T_CORAGEM := 32.2
const T_PARTE := 35.4

const TEXTOS := [
	[0.6, 4.8, "UMA MANHÃ TRANQUILA NA FAZENDA..."],
	[5.8, 10.6, "O PATO TROUXE UMA FLOR PARA A PATA."],
	[11.2, 13.8, "DE REPENTE, UMA SOMBRA CRUZOU O CÉU!"],
	[17.4, 20.0, "REI GAVIÃO: ESSA PATA AGORA É MINHA!", true],
	[20.2, 22.8, "QUER ELA DE VOLTA? VENHA ATÉ A MINHA TORRE!", true],
	[25.4, 28.6, "O REI GAVIÃO LEVOU A PATA PARA A TORRE!"],
	[29.0, 32.0, "O PATO GUARDOU A FLOR PARA ENTREGAR A ELA."],
	[32.4, 35.2, "ENTÃO REUNIU TODA A SUA CORAGEM..."],
	[35.6, 38.0, "...E PARTIU PARA SALVAR A PATA!"],
]
## Bichos da fazenda: [arte, x, largura do quadro, olha para a esquerda, foge correndo].
## <bicho>.png e so o parado (16 quadros); o susto e a corrida da galinha sao tiras proprias
## (<bicho>_susto.png, galinha_corre.png: 16 quadros do mesmo tamanho). Reserva: tiras antigas
## com os blocos susto 32-47 e corre 48-63 na tira principal; sem nada disso, pulinho por codigo.
const BICHOS := [
	["galinha", 46.0, 16, false, true],
	["porco", 78.0, 24, false, false],
	["ovelha", 232.0, 24, true, false],
	["vaca", 340.0, 32, true, false],
]
const BICHO_SUSTO := 32
const BICHO_CORRE := 48

var t := 0.0
var _done := false
var _letras_legenda := 0  # letras visiveis da legenda no quadro anterior (blip ao escrever)
var _duck: AnimatedSprite2D
var _overlay: Node2D
var _sfx := {}


func _enter_tree() -> void:
	Game.leave_level()
	Game.sala.room = "cutscene_inicial"
	Game.sala.room_width = TelaJanela.TELA.x
	Game.sala.room_height = TelaJanela.TELA.y
	Game.sala.cam_pos = Vector2.ZERO
	Game.sala.view_size = Vector2(TelaJanela.TELA)


func _ready() -> void:
	if Game.estado.game_state != "cutscene":
		Game.estado.game_state = "cutscene"
	var cam := Camera2D.new()
	cam.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT
	add_child(cam)
	cam.make_current()
	# o mesmo fundo das fases de ceu aberto: manha, torre do gaviao bem longe
	var fundo := ParallaxScript.new()
	fundo.hora = 0
	fundo.mostrar_torre = true
	fundo.torre_distancia = 0
	fundo.mostrar_celeiro = false
	fundo.z_index = -10
	add_child(fundo)
	# anims() traz as poses de cutscene (scared, offer, pick) quando as tiras existem
	var anims := PlayerScript.anims()
	if not anims.has("coragem"):
		anims["coragem"] = ["res://assets/sprites/arte/pato_coragem.png", 16, 12.0, false]
	_duck = Sprites.make_art_sprite(Sprites.art_frames(anims), PlayerScript.ART_ORIGIN)
	_duck.position = Vector2(DUCK_START, FLOOR_Y)
	_duck.z_index = 5
	_duck.play("run")
	add_child(_duck)
	_overlay = Node2D.new()
	_overlay.z_index = 20
	_overlay.material = PixelFx.material_dither()  # textos desbotam em quadriculado
	_overlay.draw.connect(_draw_overlay)
	add_child(_overlay)


# ------------------------------------------------------------- linha do tempo
func _phase(a: float, b: float) -> float:
	return clampf((t - a) / (b - a), 0.0, 1.0)


func duck_x() -> float:
	var x := lerpf(DUCK_START, DUCK_STOP, _phase(0.3, T_PARA))
	x += 50.0 * _phase(T_VOA + 0.4, T_VOA + 1.6)  # corre atras do gaviao e para
	x -= 46.0 * _phase(T_PEGA_FLOR, T_PEGA_FLOR + 1.0)  # volta ate a flor caida (a flor da tira pick cai no lugar dela)
	x += 300.0 * _phase(T_PARTE, T_PARTE + 2.2)  # parte para a aventura
	return x


func duck_anim() -> String:
	if t < T_PARA or (t > T_VOA + 0.4 and t < T_VOA + 1.6) or t > T_PARTE:
		return "run"
	if t > T_PEGA_FLOR and t < T_PEGA_FLOR + 1.0:
		return "run"
	if t >= T_PEGA_FLOR + 1.0 and t < T_PEGA_FLOR + 1.8:
		return _anim_ou("pick", "look_down")  # olha a flor no chao e pega
	if t > T_SOMBRA + 0.4 and t < T_PEGA_FLOR:
		if t > T_VOA + 0.4 and t < T_VOA + 1.6:
			return "run"
		if t < T_SOMBRA + 1.4:
			return _anim_ou("scared", "look_up")  # o susto com a sombra
		return "look_up"  # o gaviao em cima e a torre la longe
	if t >= T_CORAGEM:
		return "coragem"
	if t >= T_FLOR and t < T_ENTREGA:
		return _anim_ou("offer", "idle")  # mostra a flor (a tira inteira cabe na janela)
	return "idle"


## Janelas das poses sem laco: a tira de 16 quadros toca inteira dentro da janela, nem corta
## no meio nem fica parada no ultimo quadro (speed_scale ajustado no _process).
const JANELA_POSE := {"offer": T_ENTREGA - T_FLOR, "pick": 0.8, "scared": 1.0}


func _velocidade_pose(nome: String) -> float:
	if not JANELA_POSE.has(nome) or not _duck.sprite_frames.has_animation(nome):
		return 1.0
	var sf := _duck.sprite_frames
	var dura := sf.get_frame_count(nome) / maxf(sf.get_animation_speed(nome), 0.001)
	return dura / float(JANELA_POSE[nome])


## A flor ja vem desenhada nas tiras 'offer' e 'pick': a flor solta nao aparece junto.
func _flor_na_tira() -> bool:
	return _duck != null and (_duck.animation == &"offer" or _duck.animation == &"pick")


## Animacao do pato se a tira existir (poses de cutscene do lote do pato); senao a reserva.
func _anim_ou(nome: String, reserva: String) -> String:
	if _duck != null and _duck.sprite_frames.has_animation(nome):
		return nome
	return reserva


func duck_esquerda() -> bool:
	return t > T_PEGA_FLOR and t < T_PEGA_FLOR + 1.0


## A Pata: anda junto ate parar; dai e agarrada (T_AGARRA) e levada pelo gaviao. Depois de
## agarrada, pata_pos() e o ponto de agarre (o alto das costas dela, nas garras).
func pata_pos() -> Vector2:
	if t < T_AGARRA:
		return Vector2(floorf(lerpf(DUCK_START, DUCK_STOP, _phase(0.3, T_PARA)) + PATA_GAP), FLOOR_Y)
	return gaviao_pos() + garras()


func gaviao_esquerda() -> bool:
	return t < T_VOA


func garras() -> Vector2:
	return GARRAS if gaviao_esquerda() else Vector2(-GARRAS.x, GARRAS.y)


func gaviao_pos() -> Vector2:
	# desce ate as garras ficarem nas costas da Pata (ela olha para a esquerda, para o pato)
	var pega := PATA_PIVO_AGARRADA - PATA_PIVO
	pega.x = -pega.x
	var alvo := Vector2(DUCK_STOP + PATA_GAP, FLOOR_Y) + pega - GARRAS
	if t < T_AGARRA:
		var k := _phase(T_MERGULHO, T_AGARRA)
		return GAVIAO_INICIO.lerp(alvo, k * k).floor()  # mergulho acelerando
	if t < T_SOBE:
		return alvo  # agarra (asas abertas, gritando)
	if t < T_VOA:
		var k2 := _phase(T_SOBE, T_PAIRA)
		var p := alvo.lerp(GAVIAO_PAIRA, 1.0 - (1.0 - k2) * (1.0 - k2))
		p.y += sin(t * 5.0) * 2.0 * k2  # paira batendo as asas
		return p.floor()
	var s := _phase(T_VOA, T_VOA + 2.4)
	var q := GAVIAO_PAIRA.lerp(GAVIAO_SAIDA, s)
	q.y -= sin(s * PI) * 24.0  # sobe em arco
	return q.floor()


## A flor: na mao do pato, vai para a Pata, cai quando ela e agarrada e o pato guarda.
## null = nao aparece.
func flor_pos() -> Variant:
	var duck := Vector2(floorf(duck_x()), FLOOR_Y)
	if t < T_FLOR or t > T_PEGA_FLOR + 1.8:
		return null
	if t < T_ENTREGA:
		return duck + Vector2(7, -6 - floorf(3.0 * _phase(T_FLOR, T_FLOR + 0.4)))
	if t < T_ENTREGA + 0.8:
		var de := duck + Vector2(7, -9)
		var para := pata_pos() + Vector2(-7, -7)
		var p := de.lerp(para, _phase(T_ENTREGA, T_ENTREGA + 0.8))
		p.y -= sin(_phase(T_ENTREGA, T_ENTREGA + 0.8) * PI) * 6.0
		return p.floor()
	if t < T_AGARRA:
		return pata_pos() + Vector2(-7, -7)
	# caiu no chao, ao lado de onde a Pata estava
	var chao := Vector2(DUCK_STOP + PATA_GAP - 10.0, FLOOR_Y)
	var k := _phase(T_AGARRA, T_AGARRA + 0.5)
	return chao + Vector2(0, -floorf(14.0 * (1.0 - k * k)))


func _process(delta: float) -> void:
	if _done:
		return
	t += delta
	_duck.position.x = floorf(duck_x())
	_duck.flip_h = duck_esquerda()
	var a := duck_anim()
	if _duck.animation != a:
		_duck.speed_scale = _velocidade_pose(a)
		_duck.play(a)
	_som(T_ENTREGA + 0.8, "life")
	_som(T_SOMBRA, "wind")
	_som(T_MERGULHO, "screech")
	_som(T_AGARRA, "swoop")
	_som(T_PAIRA + 0.4, "screech")
	_som(T_PEGA_FLOR + 1.4, "flower")
	_som(T_CORAGEM, "checkpoint")
	var skip := t > 0.5 and (Input.is_action_just_pressed("confirm")
		or Input.is_action_just_pressed("pause") or Input.is_action_just_pressed("jump"))
	if t >= DURATION or skip:
		_finish()
		return
	queue_redraw()
	_overlay.queue_redraw()


func _som(em: float, nome: String) -> void:
	if t >= em and not _sfx.has(em):
		_sfx[em] = true
		Game.audio.play_sfx(nome)


func _finish() -> void:
	if _done:
		return
	_done = true
	Game.finish_intro()


# ------------------------------------------------------------------- desenho
func _draw() -> void:
	_draw_cenario()
	_draw_bichos()
	_draw_sombra()
	_draw_pata()
	_draw_flor()
	_draw_gaviao()


func _draw_cenario() -> void:
	# celeiro, arvore e cerca da fazenda, atras do casal
	Sprites.draw_art(self, "cenario/celeiro", 8.0, FLOOR_Y - Sprites.art_size("cenario/celeiro").y)
	# tronco e copa sao do mesmo tamanho e vao no mesmo ponto (como decoracao.gd)
	var arv := Sprites.art_size("cenario/arvore_copa")
	Sprites.draw_art(self, "cenario/arvore_tronco", 300.0, FLOOR_Y - arv.y)
	# a copa balanca ao vento (tira de 16 quadros do tamanho do tronco, se existir)
	var copa_n := maxi(1, int(Sprites.art_size("cenario/arvore_copa").x / Sprites.art_size("cenario/arvore_tronco").x))
	Sprites.draw_art(self, "cenario/arvore_copa", 300.0, FLOOR_Y - arv.y,
		int(fposmod(t * 8.0, float(copa_n))), copa_n)
	# cerca continua como a do tutorial (decoracao.gd): um mourao a cada 16 px (largura do
	# quadro da tira), ponta esquerda, meios e ponta direita fechando as tabuas
	var cerca := Sprites.art_size("cenario/cerca", 3)
	for i in CERCA_N:
		var quadro := 1
		if i == 0:
			quadro = 0
		elif i == CERCA_N - 1:
			quadro = 2
		Sprites.draw_art(self, "cenario/cerca", CERCA_X + i * cerca.x, FLOOR_Y - cerca.y, quadro, 3)
	# chao de grama do tileset (topo na linha 1, terra na 3)
	var tiles := Sprites.art("tileset_grama")
	if tiles == null:
		return
	for x in range(0, TelaJanela.TELA.x + 16, 16):
		draw_texture_rect_region(tiles, Rect2(x, FLOOR_Y, 16, 16), Rect2(16, 16, 16, 16))
		for y in range(int(FLOOR_Y) + 16, TelaJanela.TELA.y + 16, 16):
			draw_texture_rect_region(tiles, Rect2(x, y, 16, 16), Rect2(16, 48, 16, 16))


## Bichos da fazenda: pastam tranquilos; com a sombra levam um susto (bloco 'susto' da tira, ou
## um pulinho por codigo na tira antiga) e a galinha foge correndo (bloco 'corre', se houver).
func _draw_bichos() -> void:
	var susto := t > T_SOMBRA + 0.6 and t < T_AGARRA + 1.0
	for b: Array in BICHOS:
		if not Sprites.has_art(b[0]):
			continue
		var arte: String = b[0]
		var fw: float = b[2]
		var n := maxi(1, int(Sprites.art(arte).get_width() / fw))
		var x: float = b[1]
		var esquerda: bool = b[3]
		var y := FLOOR_Y
		var fps := 8.0
		var bloco := 0
		var foge: bool = b[4] and t > T_SOMBRA + 0.6
		# 1o as tiras proprias (<bicho>_corre / <bicho>_susto, 16 quadros do mesmo tamanho);
		# depois os blocos 32-63 da tira principal (reserva); por fim o pulinho por codigo
		if foge and Sprites.has_art(b[0] + "_corre"):
			arte = b[0] + "_corre"
			fps = 20.0
		elif foge and n >= BICHO_CORRE + 16:
			bloco = BICHO_CORRE
			fps = 20.0
		elif susto and Sprites.has_art(b[0] + "_susto"):
			arte = b[0] + "_susto"
			fps = 16.0
		elif susto and n >= BICHO_SUSTO + 16:
			bloco = BICHO_SUSTO
			fps = 16.0
		elif susto:
			y -= floorf(absf(sin((t + x) * 9.0)) * 4.0)
			fps = 20.0
		if arte != b[0]:
			n = maxi(1, int(Sprites.art(arte).get_width() / fw))
		var fh := float(Sprites.art(arte).get_height())
		if foge:
			x -= 90.0 * _phase(T_SOMBRA + 0.6, T_SOMBRA + 2.2)  # a galinha foge correndo
			esquerda = true
		var q := bloco + int(t * fps + x) % 16
		Sprites.draw_bicho(self, arte, q, n, Vector2(floorf(fw * 0.5), fh - 1.0), esquerda,
			Color.WHITE, Vector2(floorf(x), y))


## A sombra do gaviao passando rapido pelo chao: sombra_gaviao.png (16 quadros de 48x8, 193c3e
## em pontilhado, asas batendo); sem ela, faixas chapadas.
func _draw_sombra() -> void:
	if t < T_SOMBRA or t > T_SOMBRA + 1.6:
		return
	var cx := floorf(lerpf(430.0, -110.0, _phase(T_SOMBRA, T_SOMBRA + 1.6)))
	if Sprites.has_art("sombra_gaviao"):
		Sprites.draw_art(self, "sombra_gaviao", cx - 24.0, FLOOR_Y, int(t * 16.0) % 16, 16)
		return
	var cor := Color("#193c3e")
	for linha in [[-1.0, 30.0], [0.0, 52.0], [1.0, 70.0], [2.0, 70.0], [3.0, 50.0], [4.0, 26.0]]:
		draw_rect(Rect2(cx - linha[1] * 0.5, FLOOR_Y + linha[0], linha[1], 1.0), cor)


func _draw_pata() -> void:
	var p := pata_pos()
	var n := int(Sprites.art("pata").get_width() / 16)
	var nova := n >= 96  # tira de revisao_08_cutscene.py (com agarrada e recebe)
	# pata.png: 0..15 parada, 16..31 andando, 32..47 feliz, 48..63 agarrada, 64..79 recebe
	var q := int(t * 8.0) % 16
	var pivo := PATA_PIVO
	var olha_esq := t > T_PARA and t < T_AGARRA  # virada para o pato
	if t < T_PARA:
		q = PATA_ANDANDO + int(t * 20.0) % 16
	elif nova and t > T_ENTREGA + 0.6 and t < T_ENTREGA + 1.8:
		# recebe a flor: abraca (0..15 uma vez) e balanca abracada (8..15)
		var r := int((t - T_ENTREGA - 0.6) * 16.0)
		q = PATA_RECEBE + (r if r < 16 else 8 + (r - 16) % 8)
	elif t > T_ENTREGA + 0.8 and t < T_SOMBRA + 0.6:
		q = PATA_FELIZ + int(t * 16.0) % 16  # feliz com a flor
	elif t >= T_AGARRA:
		if nova:
			q = PATA_AGARRADA + int(t * 20.0) % 16  # pendurada, se debatendo
			pivo = PATA_PIVO_AGARRADA
			olha_esq = gaviao_esquerda()
		else:
			q = PATA_ANDANDO + int(t * 30.0) % 16
	Sprites.draw_bicho(self, "pata", q, n, pivo, olha_esq, Color.WHITE, p)


func _draw_flor() -> void:
	var p: Variant = flor_pos()
	if p == null or not Sprites.has_art("flor_unica") or _flor_na_tira():
		return
	Sprites.draw_bicho(self, "flor_unica", int(t * 12.0) % 16, 16, Vector2(8, 15), false,
		Color.WHITE, p)


func _draw_gaviao() -> void:
	if t < T_MERGULHO or t > T_VOA + 2.5:
		return
	var tex := Sprites.art(GAVIAO)
	if tex == null:
		return
	var fw := GaviaoChefe._quadro_arte().x
	var fh := GaviaoChefe._quadro_arte().y
	var nq := GaviaoChefe._n_quadros()
	var q: int
	if t < T_AGARRA:
		# mergulho: a entrada (asa fechando) toca uma vez e o resto repete o laco, como em
		# gaviao_chefe.gd _quadro_mergulho (entrada de 8 quadros na tira nova, 12 na antiga)
		var k := int(_phase(T_MERGULHO, T_AGARRA) * 12.0)
		var entrada := 8 if nq >= GaviaoChefe.QUADROS else 12
		if k >= entrada:
			k = entrada + (k - entrada) % (16 - entrada)
		q = GaviaoChefe.B_MERGULHO + k
	elif t < T_SOBE or (t > T_PAIRA + 0.4 and t < T_PAIRA + 1.4):
		q = GaviaoChefe.B_GRITO + int(t * 16.0) % 16  # grito
	else:
		q = GaviaoChefe.B_VOO + int(t * 14.0) % 16  # voo
	q = posmod(q, nq)
	# desce vindo da direita e paira olhando o pato (esquerda); sobe indo para a torre (direita)
	var esquerda := t < T_VOA
	var pivo := GaviaoChefe._pivo()
	draw_set_transform(gaviao_pos(), 0.0, Vector2(-1, 1) if esquerda else Vector2.ONE)
	draw_texture_rect_region(tex, Rect2(-pivo, Vector2(fw, fh)), Rect2(q * fw, 0, fw, fh))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func _draw_overlay() -> void:
	# o susto: "!" amarelo sobre o pato (exclamacao.png: surge 0-3, treme 4-11, some 12-15)
	if t > T_SOMBRA + 0.4 and t < T_SOMBRA + 2.4 and Sprites.has_art("exclamacao"):
		var e := t - T_SOMBRA - 0.4
		var qe := 4 + int((e - 0.25) * 16.0) % 8
		if e < 0.25:
			qe = int(e * 16.0)
		elif e >= 1.6:
			qe = mini(15, 12 + int((e - 1.6) * 10.0))
		Sprites.draw_art(_overlay, "exclamacao", floorf(duck_x()) - 8.0, FLOOR_Y - 33.0, qe, 16)
	elif t > T_SOMBRA + 0.4 and t < T_SOMBRA + 2.4:
		var pulo := floorf(absf(sin(t * 10.0)) * 2.0)
		PixelFont.draw_plain(_overlay, duck_x() + 1.0, FLOOR_Y - 26.0 - pulo + 1.0, "!", PixelFont.SHADOW, PixelFont.CENTER, 2.0)
		PixelFont.draw_plain(_overlay, duck_x(), FLOOR_Y - 26.0 - pulo, "!", Color("#fee761"), PixelFont.CENTER, 2.0)
	# coracao do casal quando ela recebe a flor
	if t > T_ENTREGA + 0.9 and t < T_ENTREGA + 2.9 and Sprites.has_art("coracao"):
		var sobe := floorf(8.0 * _phase(T_ENTREGA + 0.9, T_ENTREGA + 2.9))
		var c := Vector2(floorf((duck_x() + pata_pos().x) * 0.5) - 8.0, FLOOR_Y - 34.0 - sobe)
		_overlay.draw_texture_rect_region(Sprites.art("coracao"), Rect2(c, Vector2(16, 16)),
			Rect2(0, 0, 16, 16), Color(1, 1, 1, 1.0 - _phase(T_ENTREGA + 2.3, T_ENTREGA + 2.9)))
	var letras := 0
	for tx: Array in TEXTOS:
		if t > tx[0] and t < tx[1]:
			var a := _phase(tx[0], tx[0] + 0.5) * (1.0 - _phase(tx[1] - 0.5, tx[1]))
			var fala := tx.size() > 3  # fala do Rei Gaviao: amarelo
			var cor := Color("#feae34") if fala else CaixaTexto.COR_TEXTO
			# legenda na caixa de texto do jogo, letra a letra (passa sozinha, pelo tempo)
			letras = CaixaTexto.desenha_legenda(_overlay, Vector2(TelaJanela.TELA.x * 0.5, 40.0), tx[2],
				t - tx[0], CaixaTexto.MADEIRA, cor, a)
	if letras > _letras_legenda and letras / CaixaTexto.BLIP_A_CADA != _letras_legenda / CaixaTexto.BLIP_A_CADA:
		Game.audio.tocar_blip()
	_letras_legenda = letras
	if t > 1.0:
		var dica := "ENTER: PULAR"
		var x := TelaJanela.TELA.x - 4.0
		var w := PixelFont.width(dica)
		_overlay.draw_rect(Rect2(floorf(x - w - 3.0), TelaJanela.TELA.y - 12.0, w + 7.0, 12.0), Color("#181425"))
		PixelFont.draw_plain(_overlay, x, TelaJanela.TELA.y - 6.0, dica, Color.WHITE, PixelFont.RIGHT)


## Texto centralizado numa faixa escura (le contra o ceu), desbotando em quadriculado.
func _texto(at: Vector2, s: String, alpha: float, cor := Color.WHITE) -> void:
	if alpha <= 0.01:
		return
	var w := PixelFont.width(s)
	_overlay.draw_rect(Rect2(floorf(at.x - w * 0.5 - 6.0), at.y - 8.0, w + 12.0, 16.0), Color(Color("#193c3e"), alpha))
	PixelFont.draw_plain(_overlay, at.x + 1.0, at.y + 1.0, s, Color(PixelFont.SHADOW, alpha), PixelFont.CENTER)
	PixelFont.draw_plain(_overlay, at.x, at.y, s, Color(cor, alpha), PixelFont.CENTER)
