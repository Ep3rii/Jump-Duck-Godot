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

const Sprites := preload("res://scripts/sprites.gd")
const PixelFont := preload("res://scripts/pixel_font.gd")
const PlayerScript := preload("res://scripts/player.gd")
const PixelFx := preload("res://scripts/pixelfx.gd")
const ParallaxScript := preload("res://scripts/parallax.gd")

const DURATION := 38.0
const FLOOR_Y := 176.0  # topo do chao (px do mundo = px da tela: a camera fica parada em 0,0)
const DUCK_START := -20.0
const DUCK_STOP := 162.0  # para entre o celeiro e a cerca (nao some na porta do celeiro)
const PATA_GAP := 20.0  # a Pata anda ao lado, um pouco a frente
const PATA_PIVO := Vector2(8, 15)
## Rei Gaviao: chefe_gaviao.png, 80 quadros de 48 (voo 0..15, grito 16..31, mergulho 32..47).
const GAVIAO := "chefe_gaviao"
const GAVIAO_QUADROS := 80
const GAVIAO_PIVO := Vector2(24, 29)
const GAVIAO_INICIO := Vector2(430, -40)
const GAVIAO_PAIRA := Vector2(232, 92)  # pairando para provocar o pato
const GAVIAO_SAIDA := Vector2(340, -60)  # para o alto, rumo a torre ao fundo (a direita)
## Pata pendurada nas garras: abaixo do centro do gaviao.
const GARRAS := Vector2(0, 20)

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
## Bichos da fazenda: [arte, x, quadros, olha para a esquerda, foge correndo].
const BICHOS := [
	["galinha", 46.0, 16, false, true],
	["porco", 78.0, 16, false, false],
	["ovelha", 232.0, 16, true, false],
	["vaca", 340.0, 16, true, false],
]

var t := 0.0
var _done := false
var _duck: AnimatedSprite2D
var _overlay: Node2D
var _sfx := {}


func _enter_tree() -> void:
	Game.leave_level()
	Game.room = "cutscene_inicial"
	Game.room_width = Game.TELA.x
	Game.room_height = Game.TELA.y
	Game.cam_pos = Vector2.ZERO
	Game.view_size = Vector2(Game.TELA)


func _ready() -> void:
	if Game.game_state != "cutscene":
		Game.game_state = "cutscene"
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
	var anims := PlayerScript.ART_ANIMS.duplicate()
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
	x -= 50.0 * _phase(T_PEGA_FLOR, T_PEGA_FLOR + 1.0)  # volta ate a flor caida
	x += 300.0 * _phase(T_PARTE, T_PARTE + 2.2)  # parte para a aventura
	return x


func duck_anim() -> String:
	if t < T_PARA or (t > T_VOA + 0.4 and t < T_VOA + 1.6) or t > T_PARTE:
		return "run"
	if t > T_PEGA_FLOR and t < T_PEGA_FLOR + 1.0:
		return "run"
	if t >= T_PEGA_FLOR + 1.0 and t < T_PEGA_FLOR + 1.8:
		return "look_down"  # olha a flor no chao e pega
	if t > T_SOMBRA + 0.4 and t < T_PEGA_FLOR:
		if t > T_VOA + 0.4 and t < T_VOA + 1.6:
			return "run"
		return "look_up"  # a sombra, o gaviao em cima e a torre la longe
	if t >= T_CORAGEM:
		return "coragem"
	return "idle"


func duck_esquerda() -> bool:
	return t > T_PEGA_FLOR and t < T_PEGA_FLOR + 1.0


## A Pata: anda junto ate parar; dai e agarrada (T_AGARRA) e levada pelo gaviao.
func pata_pos() -> Vector2:
	if t < T_AGARRA:
		return Vector2(floorf(lerpf(DUCK_START, DUCK_STOP, _phase(0.3, T_PARA)) + PATA_GAP), FLOOR_Y)
	return gaviao_pos() + GARRAS


func gaviao_pos() -> Vector2:
	var alvo := Vector2(DUCK_STOP + PATA_GAP, FLOOR_Y - GARRAS.y)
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
		Game.play_sfx(nome)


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
	Sprites.draw_art(self, "cenario/arvore_copa", 300.0, FLOOR_Y - arv.y)
	var cerca := Sprites.art_size("cenario/cerca")
	for i in 3:
		Sprites.draw_art(self, "cenario/cerca", 200.0 + i * 32.0, FLOOR_Y - cerca.y, i, 3)
	# chao de grama do tileset (topo na linha 1, terra na 3)
	var tiles := Sprites.art("tileset_grama")
	if tiles == null:
		return
	for x in range(0, Game.TELA.x + 16, 16):
		draw_texture_rect_region(tiles, Rect2(x, FLOOR_Y, 16, 16), Rect2(16, 16, 16, 16))
		for y in range(int(FLOOR_Y) + 16, Game.TELA.y + 16, 16):
			draw_texture_rect_region(tiles, Rect2(x, y, 16, 16), Rect2(16, 48, 16, 16))


## Bichos da fazenda: pastam tranquilos; com a sombra pulam de susto e a galinha foge.
func _draw_bichos() -> void:
	var susto := t > T_SOMBRA + 0.6 and t < T_AGARRA + 1.0
	for b: Array in BICHOS:
		if not Sprites.has_art(b[0]):
			continue
		var tex := Sprites.art(b[0])
		var fw := tex.get_width() / float(b[2])
		var fh := float(tex.get_height())
		var x: float = b[1]
		var esquerda: bool = b[3]
		var y := FLOOR_Y
		var fps := 8.0
		if susto:
			y -= floorf(absf(sin((t + x) * 9.0)) * 4.0)
			fps = 20.0
		if b[4] and t > T_SOMBRA + 0.6:
			x -= 90.0 * _phase(T_SOMBRA + 0.6, T_SOMBRA + 2.2)  # a galinha foge correndo
			esquerda = true
		var q := int(t * fps + x) % int(b[2])
		Sprites.draw_bicho(self, b[0], q, b[2], Vector2(floorf(fw * 0.5), fh - 1.0), esquerda,
			Color.WHITE, Vector2(floorf(x), y))


## A sombra do gaviao passando rapido pelo chao (sem alfa: tons escuros da propria grama).
func _draw_sombra() -> void:
	if t < T_SOMBRA or t > T_SOMBRA + 1.6:
		return
	var cx := floorf(lerpf(430.0, -110.0, _phase(T_SOMBRA, T_SOMBRA + 1.6)))
	var cor := Color("#193c3e")
	for linha in [[-1.0, 30.0], [0.0, 52.0], [1.0, 70.0], [2.0, 70.0], [3.0, 50.0], [4.0, 26.0]]:
		draw_rect(Rect2(cx - linha[1] * 0.5, FLOOR_Y + linha[0], linha[1], 1.0), cor)


func _draw_pata() -> void:
	var p := pata_pos()
	# pata.png: 0..15 parada, 16..31 andando, 32..47 feliz
	var q := int(t * 8.0) % 16
	if t < T_PARA:
		q = 16 + int(t * 20.0) % 16
	elif t > T_ENTREGA + 0.8 and t < T_SOMBRA + 0.6:
		q = 32 + int(t * 24.0) % 16  # feliz com a flor
	elif t >= T_AGARRA:
		q = 16 + int(t * 30.0) % 16  # esperneando nas garras
	var olha_esq := t > T_PARA and t < T_AGARRA  # virada para o pato
	Sprites.draw_bicho(self, "pata", q, 48, PATA_PIVO, olha_esq, Color.WHITE, p)


func _draw_flor() -> void:
	var p: Variant = flor_pos()
	if p == null or not Sprites.has_art("flor_unica"):
		return
	Sprites.draw_bicho(self, "flor_unica", int(t * 12.0) % 16, 16, Vector2(8, 15), false,
		Color.WHITE, p)


func _draw_gaviao() -> void:
	if t < T_MERGULHO or t > T_VOA + 2.5:
		return
	var tex := Sprites.art(GAVIAO)
	if tex == null:
		return
	var fw := tex.get_width() / float(GAVIAO_QUADROS)
	var fh := fw
	var q: int
	if t < T_AGARRA:
		q = 32 + mini(11, int(_phase(T_MERGULHO, T_AGARRA) * 12.0))  # mergulho: a asa fecha
	elif t < T_SOBE or (t > T_PAIRA + 0.4 and t < T_PAIRA + 1.4):
		q = 16 + int(t * 16.0) % 16  # grito
	else:
		q = int(t * 14.0) % 16  # voo
	# desce vindo da direita e paira olhando o pato (esquerda); sobe indo para a torre (direita)
	var esquerda := t < T_VOA
	var pivo := GAVIAO_PIVO * (fw / 48.0)
	draw_set_transform(gaviao_pos(), 0.0, Vector2(-1, 1) if esquerda else Vector2.ONE)
	draw_texture_rect_region(tex, Rect2(-pivo, Vector2(fw, fh)), Rect2(q * fw, 0, fw, fh))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func _draw_overlay() -> void:
	# o susto: "!" amarelo sobre o pato
	if t > T_SOMBRA + 0.4 and t < T_SOMBRA + 2.4:
		var pulo := floorf(absf(sin(t * 10.0)) * 2.0)
		PixelFont.draw_plain(_overlay, duck_x() + 1.0, FLOOR_Y - 26.0 - pulo + 1.0, "!", PixelFont.SHADOW, PixelFont.CENTER, 2.0)
		PixelFont.draw_plain(_overlay, duck_x(), FLOOR_Y - 26.0 - pulo, "!", Color("#fee761"), PixelFont.CENTER, 2.0)
	# coracao do casal quando ela recebe a flor
	if t > T_ENTREGA + 0.9 and t < T_ENTREGA + 2.9 and Sprites.has_art("coracao"):
		var sobe := floorf(8.0 * _phase(T_ENTREGA + 0.9, T_ENTREGA + 2.9))
		var c := Vector2(floorf((duck_x() + pata_pos().x) * 0.5) - 8.0, FLOOR_Y - 34.0 - sobe)
		_overlay.draw_texture_rect_region(Sprites.art("coracao"), Rect2(c, Vector2(16, 16)),
			Rect2(0, 0, 16, 16), Color(1, 1, 1, 1.0 - _phase(T_ENTREGA + 2.3, T_ENTREGA + 2.9)))
	for tx: Array in TEXTOS:
		if t > tx[0] and t < tx[1]:
			var a := _phase(tx[0], tx[0] + 0.5) * (1.0 - _phase(tx[1] - 0.5, tx[1]))
			var fala := tx.size() > 3  # fala do Rei Gaviao: amarelo
			_texto(Vector2(Game.TELA.x * 0.5, 40.0), tx[2], a, Color("#feae34") if fala else Color.WHITE)
	if t > 1.0:
		var dica := "ENTER: PULAR"
		var x := Game.TELA.x - 4.0
		var w := PixelFont.width(dica)
		_overlay.draw_rect(Rect2(floorf(x - w - 3.0), Game.TELA.y - 12.0, w + 7.0, 12.0), Color("#181425"))
		PixelFont.draw_plain(_overlay, x, Game.TELA.y - 6.0, dica, Color.WHITE, PixelFont.RIGHT)


## Texto centralizado numa faixa escura (le contra o ceu), desbotando em quadriculado.
func _texto(at: Vector2, s: String, alpha: float, cor := Color.WHITE) -> void:
	if alpha <= 0.01:
		return
	var w := PixelFont.width(s)
	_overlay.draw_rect(Rect2(floorf(at.x - w * 0.5 - 6.0), at.y - 8.0, w + 12.0, 16.0), Color(Color("#193c3e"), alpha))
	PixelFont.draw_plain(_overlay, at.x + 1.0, at.y + 1.0, s, Color(PixelFont.SHADOW, alpha), PixelFont.CENTER)
	PixelFont.draw_plain(_overlay, at.x, at.y, s, Color(cor, alpha), PixelFont.CENTER)
