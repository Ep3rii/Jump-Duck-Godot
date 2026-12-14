class_name DesenhoJacare
extends RefCounted
## Desenho do jacare gigante: quadro da tira para o estado, linha do dano acumulado e o corte na
## linha d'agua. A parte submersa fica atras da agua (z das Entidades), onde o veu em
## quadriculado do lago (agua.gd) a cobre sem alfa nem tinta.
##
## Camadas filhas (criar_camadas): no salto o chefe vai para a frente da agua (Z_SALTO) e a parte
## ainda debaixo da linha d'agua e desenhada pela camada Debaixo, no z das Entidades. Preso, a
## camada Frente redesenha a cabeca na frente do tronco (Z_PRESO), para os dentes de cima ficarem
## cravados POR CIMA da madeira; o corpo continua atras dele. O pato (Jogador -500) ja fica atras
## do tronco, entao nao existe z "na frente do tronco e atras do pato": por isso a Frente so
## desenha as linhas da cabeca ENTRE a linha do pe do pato no tronco (o topo do tronco) e a linha
## d'agua (os dentes sobre a madeira). Maxila, olhos e estrelinhas, acima do topo do tronco, ficam
## com o no principal (z das Entidades, atras do pato): o pato parado na ponta do tronco ou que
## pousa na cabeca nunca fica coberto. So um pato nadando colado no focinho pode ter ate 3 linhas
## cobertas pelos dentes (e encostar no preso nao machuca).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const ARTE := "chefe_jacare"
## chefe_jacare.png (tools/arte/revisao_32_jacare.py): quadros de 88x36, 16 por estado:
## 0..15 nado, 16..31 salto (um quadro por fase do arco: 16 saindo da agua .. 31 caindo),
## 32..47 mordida (abertura: 32 fechada, tambem o estalo da mordida que acerta; 47 escancarada),
## 48..63 preso (boca cravada no tronco, se debatendo; laco), 64..79 dano (pisao, tocado 1 vez
## no estado ferido), 80..95 desmaio (tocado 1 vez), 96..111 desmaiado (laco).
const QUADROS := 112
const QUADRO_W := 88.0
const Q_NADO := 0
const Q_SALTO := 16
const Q_MORDIDA := 32
const Q_PRESO := 48
const Q_DANO := 64
const Q_DESMAIO := 80
const Q_DESMAIADO := 96
const DESMAIADO_FPS := 12.0
const PRESO_FPS := 20.0
## Cada linha da tira (36 px de altura) e um estagio de dano: linha 0 inteiro, 1..4 = golpes
## levados. Uma tira de 1 linha so tambem funciona.
const LINHA_H := 36.0
## Ponto da barriga no quadro de 88x36 px (PX e B em revisao_32_jacare.py). O X e recalculado
## pela largura real do quadro (_pivo), entao uma tira de outra largura nao desalinha.
const PIVO := Vector2(44, 30)
## Coluna da arte em que comeca a cabeca (o que a camada Frente redesenha na frente do tronco).
const COLUNA_CABECA := 56.0
## Rabada (tools/arte/revisao_42_jacare_rabada.py): chefe_jacare_rabada.png, 16 quadros de 88x36
## (mesmo pivo e as mesmas 5 linhas de dano); onda_jacare.png, 16 quadros de 32x16 em laco, com a
## base na linha d'agua (pivo no meio da base).
const ARTE_RABADA := "chefe_jacare_rabada"
const QUADROS_RABADA := 16
const ARTE_ONDA := "onda_jacare"
const ONDA_FPS := 16.0
const PIVO_ONDA := Vector2(16, 16)
const Z_SALTO := -470  # absoluto: na frente do Jogador (-500) e da Agua (-480), atras das Dicas
const Z_PRESO := -474

var debaixo: Node2D
var frente: Node2D

var _corpo: CorpoJacare
var _mordida: MordidaJacare
var _rabada: RabadaJacare


func _init(corpo: CorpoJacare, mordida: MordidaJacare, rabada: RabadaJacare) -> void:
	_corpo = corpo
	_mordida = mordida
	_rabada = rabada


## z absoluto de 'no' agora (soma dos z relativos ate o primeiro absoluto).
static func z_absoluto(no: Node) -> int:
	var z := 0
	var n: Node = no
	while n is CanvasItem:
		var ci := n as CanvasItem
		z += ci.z_index
		if not ci.z_as_relative:
			break
		n = n.get_parent()
	return clampi(z, RenderingServer.CANVAS_ITEM_Z_MIN, RenderingServer.CANVAS_ITEM_Z_MAX)


## As camadas Debaixo (z_base: o z absoluto do chefe fora do salto) e Frente, para o chefe pendurar.
func criar_camadas(z_base: int) -> Array[Node2D]:
	debaixo = _nova_camada("Debaixo", z_base, _desenhar_debaixo)
	frente = _nova_camada("Frente", Z_PRESO, _desenhar_frente)
	return [debaixo, frente]


## Liga a camada do estado (Debaixo no salto, Frente preso) e pede o redesenho.
func atualizar_camadas() -> void:
	debaixo.visible = _corpo.state == "salto"
	if debaixo.visible:
		debaixo.queue_redraw()
	# tonto batido num tronco: a mesma pose do preso, com os dentes por cima da madeira
	frente.visible = _corpo.state == "preso" or (_corpo.state == "tonto" and _mordida.tronco != null)
	if frente.visible:
		frente.queue_redraw()


## Quadro da tira para o estado atual.
func quadro() -> int:
	var a := _corpo.anim
	var q := Q_NADO + int(a * 16.0 / (36.0 + 6.0 * _corpo.dano())) % 16  # nado (cansado: com mais calma)
	match _corpo.state:
		"salto":
			# um quadro por fase do arco: saindo da agua (16) .. apice (~23) .. caindo (31)
			var v0 := maxf(_corpo.vy0, 0.01)
			q = Q_SALTO + clampi(int(remap(_corpo.vy, -v0, v0, 0.0, 15.0)), 0, 15)
		"mordida_aviso", "mordida":
			q = Q_MORDIDA + clampi(int(_corpo.mouth * 15.0), 0, 15)
		"investida":
			q = Q_MORDIDA + 15  # dispara de bocarra escancarada
		"rabada":
			q = _rabada.quadro()  # (quadro da tira da rabada, ARTE_RABADA)
		"preso", "tonto":  # tonto: se debate no vazio, com as estrelinhas do preso
			q = Q_PRESO + int(a * PRESO_FPS / 60.0) % 16
		"ferido":
			# pisao: amassado com o POW, grita de olhos apertados, sacode a cabeca e volta (1 vez)
			q = Q_DANO + clampi(int((VidaJacare.HURT_TIME - _corpo.timer) * 16.0 / VidaJacare.HURT_TIME), 0, 15)
		"desmaio":
			var passado := DesmaioJacare.DESMAIO_TIME - _corpo.timer
			q = Q_DESMAIO + clampi(int(passado * 16.0 / DesmaioJacare.DESMAIO_TIME), 0, 15)
		"desmaiado":
			q = Q_DESMAIADO + int(a * DESMAIADO_FPS / 60.0) % 16
	return q


## O corpo no proprio no do chefe: no salto (na frente da agua) so as linhas acima da linha
## d'agua; fora dele o quadro inteiro (a parte submersa recebe o veu do lago).
func desenhar_corpo(ci: CanvasItem) -> void:
	if not Sprites.has_art(ARTE):
		return
	if _corpo.state == "rabada" and Sprites.has_art(ARTE_RABADA):
		desenhar_cortado(ci, quadro(), true, true, 0.0, -INF, ARTE_RABADA, QUADROS_RABADA)
	else:
		desenhar_cortado(ci, quadro(), true, _corpo.state != "salto")
	_desenhar_onda(ci)


## Desenha em 'ci' o quadro q (na linha do dano acumulado) dividido na linha d'agua: as linhas
## de cima se 'cima', as de baixo se 'baixo'. 'col0' pula as colunas da arte antes dela e
## 'y_min' (y do mundo) pula as linhas acima dele (a Frente do preso so redesenha os dentes da
## cabeca, entre o topo do tronco e a agua).
func desenhar_cortado(ci: CanvasItem, q: int, cima: bool, baixo: bool, col0 := 0.0, y_min := -INF,
		arte := ARTE, quadros := QUADROS) -> void:
	var t := Sprites.art(arte)
	if t == null or _corpo.water == null:
		return
	var n := TiraChefe.quadros_na_tira(t, QUADRO_W, quadros)
	var fw := t.get_width() / float(n)
	var linhas := maxi(1, int(t.get_height() / LINHA_H))
	var fh := float(t.get_height()) / linhas
	var sy := fh * mini(_corpo.dano(), linhas - 1)
	var esc := Sprites.ART_SCALE
	var pv := _pivo(fw)
	col0 = clampf(col0, 0.0, fw - 1.0)
	var w := fw - col0
	var y_chefe := _corpo.posicao_global.y
	# linha do quadro (em px da textura) que fica na linha d'agua
	var corte := clampf(roundf((_corpo.water.surface_y() - y_chefe + pv.y) / esc), 0.0, fh)
	var r0 := 0.0
	if y_min > -INF:
		r0 = clampf(roundf((y_min - y_chefe + pv.y) / esc), 0.0, fh)
	var sx := posmod(q, n) * fw + col0
	var espelha := _corpo.dir < 0
	if cima and corte > r0:
		TiraChefe.desenhar_quadro(ci, t, Rect2(Vector2(-pv.x + col0 * esc, -pv.y + r0 * esc),
			Vector2(w, corte - r0) * esc), Rect2(sx, sy + r0, w, corte - r0), espelha)
	if baixo and corte < fh:
		TiraChefe.desenhar_quadro(ci, t, Rect2(Vector2(-pv.x + col0 * esc, -pv.y + corte * esc),
			Vector2(w, fh - corte) * esc), Rect2(sx, sy + corte, w, fh - corte), espelha)


## A onda da rabada (no mundo; desenhada pelo no do chefe, em coordenadas locais dele).
func _desenhar_onda(ci: CanvasItem) -> void:
	if not _rabada.onda_ativa or not Sprites.has_art(ARTE_ONDA):
		return
	var base := Vector2(_rabada.onda_x, _corpo.water.surface_y()) - _corpo.posicao_global
	var q := int(_corpo.anim * ONDA_FPS / 60.0) % QUADROS_RABADA
	Sprites.draw_bicho(ci, ARTE_ONDA, q, QUADROS_RABADA, PIVO_ONDA, _rabada.onda_dir < 0, Color.WHITE,
		base.round())


## Pivo do quadro pela largura real da tira (centro em X, barriga em Y), em px inteiros.
func _pivo(fw: float) -> Vector2:
	return Vector2(floorf(fw * Sprites.ART_SCALE * 0.5), PIVO.y)


func _nova_camada(nome: String, z: int, desenhar: Callable) -> Node2D:
	var camada := Node2D.new()
	camada.name = nome
	camada.z_as_relative = false
	camada.z_index = z
	camada.visible = false
	camada.draw.connect(desenhar)
	return camada


func _desenhar_debaixo() -> void:
	desenhar_cortado(debaixo, quadro(), false, true)


func _desenhar_frente() -> void:
	desenhar_cortado(frente, quadro(), true, false, COLUNA_CABECA, _mordida.y_pe_tronco())
