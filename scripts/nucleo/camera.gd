extends Camera2D
## obj_camera: segue o jogador com suavizacao (SeguidorSuave), limitado a sala.
## A altura do enquadramento vem de Level.camera_offset_y (Game.sala.camera_offset_y).
## Limite temporario: Game.sala.camera_limit (Rect2 em pixels do mundo; a arena do chefe,
## arena_chefe.gd, poe ali o retangulo dela) prende a camera nesse retangulo, em X e em Y: a
## posicao seguida e presa todo quadro (nao so o alvo). Quando o limite liga, a camera nao pula:
## desliza ate o enquadramento preso em Game.sala.camera_fechar_quadros quadros (ou FECHAR_QUADROS),
## e a parte de fora do retangulo que aparece so diminui (nunca mostra mais
## do que ja mostrava); depois disso nada fora dele aparece. Se o retangulo for menor que a
## view, ela centraliza em X e encosta embaixo em Y (a arena cobre o que sobrar). Quando o
## limite volta a ficar vazio, a camera tambem nao pula:
## faz uma transicao suave (Game.sala.camera_soltar_quadros quadros, ou SOLTAR_QUADROS) do ultimo
## enquadramento preso ate voltar a seguir o pato normalmente.
## Entrada da fase: com player.caminhada.camera_x_fixa (nao NAN) a camera usa esse X no lugar do pato.
## Mostrar um ponto (mostrar / soltar_mostrar, ex.: a claraboia no fim da fase 9,
## rei_passagem.gd): a camera desliza (smoothstep) ate centrar o ponto (preso na sala e no
## limite), fica ali e, ao soltar, volta deslizando ate seguir o pato. O seguir normal continua
## por baixo; so a exibicao e misturada. Sem soltar, volta sozinha depois de MOSTRAR_MAX quadros.
## A posicao do canto superior esquerdo da view vai para Game.sala.cam_pos e o tamanho da area
## mostrada para Game.sala.view_size (quem desenha a tela).
##
## A tela do jogo tem 384x216 pixels (TelaJanela.TELA), ampliada por fatores inteiros. Pedido
## 2026-12-13: nas fases a camera fica 0,25 mais longe (ZOOM 0,8: mostra 480x270 do mundo). O modo
## de escala e "canvas_items" (desenha na resolucao da janela), entao em 1080p cada pixel do jogo
## continua um quadrado inteiro (5 x 0,8 = 4x); fora de 1080p e 4K, MundoNitido cuida disso. Menus e cutscenes nao usam esta camera. A posicao
## fica em pixels inteiros da TELA (GradeDaTela), e o encaixe do Godot na grade de 384x216 fica desligado
## enquanto ela existe: com o zoom de 0,8 as duas grades nao batem e a rolagem saia aos trancos.

const ZOOM := 0.8
const BASE := Vector2(384, 216)
const OFF_X := 2.0
## Duracao padrao (quadros de fisica) da transicao ao soltar o limite.
const SOLTAR_QUADROS := 45
## Duracao padrao (quadros de fisica) do deslize para dentro do limite quando ele liga.
const FECHAR_QUADROS := 30
## Quadros que um "mostrar" fica parado no ponto, no maximo, se ninguem soltar.
const MOSTRAR_MAX := 900
## Faixa de transicao do SeguidorSuave (pedido do dono de 2026-12-24): px do centro ate a borda, e a
## fracao do caminho por quadro no centro e na borda. Em Y a borda puxa mais: a queda e mais rapida
## que o passo, e o pato nao pode sair da tela.
const FAIXA := Vector2(32, 40)
const RITMO_NO_CENTRO := Vector2(0.05, 0.05)
const RITMO_NA_BORDA := Vector2(0.14, 0.2)
const AMORTECE := Vector2(0.25, 0.25)
## O pato nunca anda tanto num quadro: ele reapareceu ou foi levado para longe, e a camera corta.
const CORTE := 64.0
## Px por quadro com que o pedido de olhar (tudo ou nada, OlharPato) entra no alvo.
const PASSO_DO_OLHAR := 4.0

var _snapped := false
var _nitido := MundoNitido.new(Vector2i(BASE), ZOOM)
var _seguidor := SeguidorSuave.new(RITMO_NO_CENTRO, RITMO_NA_BORDA, FAIXA, AMORTECE)
var _cur := Vector2.ZERO
var _pato_antes := Vector2.ZERO
var _olhar := 0.0  # quanto do olhar para cima ou para baixo ja entrou no alvo
var _tinha_limite := false
var _soltar_de := Vector2.ZERO  # enquadramento no momento em que o limite foi solto
var _ultimo_mostra := Vector2.ZERO  # enquadramento exibido no quadro anterior (antes do encaixe na tela)
var _soltar_t := 0
var _soltar_n := 0
var _fechar_off := Vector2.ZERO  # quanto a view estava fora do limite quando ele ligou
var _fechar_t := 0
var _fechar_n := 0
var _mostra_ponto := Vector2.ZERO  # centro que a camera mostra (mostrar)
var _mostra_fase := ""  # "" | ida | fica | volta
var _mostra_t := 0
var _mostra_n := 0
var _mostra_w := 0.0  # peso atual do ponto mostrado (0 = so o pato, 1 = so o ponto)
var _mostra_ini := 1.0  # peso no momento em que soltou


static func view_size() -> Vector2:
	return BASE / ZOOM


func _ready() -> void:
	anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT
	zoom = Vector2(ZOOM, ZOOM)
	Game.sala.view_size = view_size()
	process_physics_priority = 1  # depois do pato e do que o carrega: a posicao deste quadro
	get_viewport().snap_2d_transforms_to_pixel = false
	make_current()
	add_child(_nitido)
	_nitido.conferir()
	_update_camera()


func _exit_tree() -> void:
	get_viewport().snap_2d_transforms_to_pixel = true


func _physics_process(_delta: float) -> void:
	_update_camera()


## Desliza ate centrar 'ponto' (px do mundo) em 'quadros' quadros e fica la ate soltar_mostrar.
func mostrar(ponto: Vector2, quadros := 40) -> void:
	_mostra_ponto = ponto
	_mostra_fase = "ida"
	_mostra_t = 0
	_mostra_n = maxi(1, quadros)
	# comecando de novo no meio de uma volta: parte do peso atual (sem pulo)
	if _mostra_w > 0.0:
		_mostra_t = roundi(_mostra_w * _mostra_n * 0.5)


## Volta a seguir o pato, deslizando em 'quadros' quadros.
func soltar_mostrar(quadros := 40) -> void:
	if _mostra_fase == "" or _mostra_fase == "volta":
		return
	_mostra_fase = "volta"
	_mostra_t = 0
	_mostra_n = maxi(1, quadros)
	_mostra_ini = _mostra_w


## Avanca o mostrar um quadro e devolve o peso (0..1) do ponto mostrado.
func _passo_mostrar() -> float:
	match _mostra_fase:
		"ida":
			_passo_mostrar_ida()
		"fica":
			_passo_mostrar_fica()
		"volta":
			_passo_mostrar_volta()
		_:
			_mostra_w = 0.0
	return _mostra_w


## Desliza ate o ponto (smoothstep) e fica.
func _passo_mostrar_ida() -> void:
	_mostra_t += 1
	var k := clampf(float(_mostra_t) / _mostra_n, 0.0, 1.0)
	_mostra_w = k * k * (3.0 - 2.0 * k)
	if _mostra_t >= _mostra_n:
		_mostra_fase = "fica"
		_mostra_t = 0


## Parado no ponto; sem ninguem soltar, volta sozinho depois de MOSTRAR_MAX quadros.
func _passo_mostrar_fica() -> void:
	_mostra_t += 1
	_mostra_w = 1.0
	if _mostra_t >= MOSTRAR_MAX:
		soltar_mostrar(SOLTAR_QUADROS)


## Volta do peso de quando soltou ate 0 (smoothstep).
func _passo_mostrar_volta() -> void:
	_mostra_t += 1
	var k := clampf(float(_mostra_t) / _mostra_n, 0.0, 1.0)
	_mostra_w = _mostra_ini * (1.0 - k * k * (3.0 - 2.0 * k))
	if _mostra_t >= _mostra_n:
		_mostra_fase = ""
		_mostra_w = 0.0


## Limita a uma faixa [lo, hi] (tamanho da faixa = 'span'); se a view for maior que a faixa,
## centraliza (ou encosta no fim, com align_end).
static func _fit(v: float, lo: float, span: float, view: float, align_end := false) -> float:
	if span <= view:
		return lo + span - view if align_end else lo + (span - view) * 0.5
	return clampf(v, lo, lo + span - view)


## Prende um canto superior esquerdo de view no retangulo 'lim' (regra de _fit nos 2 eixos).
static func preso(pos: Vector2, lim: Rect2, view: Vector2) -> Vector2:
	return Vector2(_fit(pos.x, lim.position.x, lim.size.x, view.x),
		_fit(pos.y, lim.position.y, lim.size.y, view.y, true))


## Enquadramento normal (sem limite temporario): a sala toda.
func _alvo_livre(player: Player, view: Vector2) -> Vector2:
	# entrada andando (CaminhadaPato, estado "chegando"): a camera ja fica no ponto inicial e o pato entra
	# pela borda; no fim da fase ela so segue ate o limite da sala e o pato sai da tela
	# onde ele e desenhado: na plataforma, a posicao inteira (1, 0, 1, 0 px) faria a camera tremer
	var pato := player.position + player.desvio_do_desenho()
	var px: float = pato.x
	var fixa := player.caminhada.camera_x_fixa
	if not is_nan(fixa):
		px = fixa
	var t := Vector2(
		(px + OFF_X) - view.x / 2.0,
		(pato.y + Game.sala.camera_offset_y + _olhar) - view.y / 2.0)
	t.x = _fit(t.x, 0.0, Game.sala.room_width, view.x)
	# sala mais baixa que a view: encosta embaixo (o que sobra aparece acima do teto)
	t.y = _fit(t.y, 0.0, Game.sala.room_height, view.y, true)
	return t


func _update_camera() -> void:
	var player := get_tree().get_first_node_in_group("player") as Player
	if player == null or player.is_queued_for_deletion():
		return
	var view := view_size()
	var lim: Rect2 = Game.sala.camera_limit
	var com_limite := lim.has_area()
	if _tinha_limite and not com_limite:
		_ao_soltar_limite()
	elif com_limite and not _tinha_limite:
		_ao_ligar_limite(lim, view)
	_tinha_limite = com_limite
	_seguir(player, view, lim, com_limite)
	var mostra := _passo_transicao_do_limite()
	var w := _passo_mostrar()
	if w > 0.0:
		mostra = mostra.lerp(_alvo_mostrado(view, lim, com_limite), w)
	_ultimo_mostra = mostra
	var minimo := lim.position if com_limite else Vector2.ZERO
	var encaixada := GradeDaTela.encaixar(mostra, _nitido.px_por_mundo(), minimo)
	position = _com_tremor(encaixada, view)
	Game.sala.cam_pos = position
	_nitido.enquadrar(position, position + mostra - encaixada)


## Soma o tremor das pancadas, sem nunca mostrar o que ha fora da sala.
func _com_tremor(pos: Vector2, view: Vector2) -> Vector2:
	if not Game.sala.tremor.tremendo():
		return pos
	var sala := Rect2(0.0, 0.0, Game.sala.room_width, Game.sala.room_height)
	return preso(pos + Game.sala.tremor.passo(), sala, view)


## O limite acabou de ser solto: transicao suave a partir do que a tela mostrava (se o deslize
## de fechar ainda estava no meio, parte dali e nao do seguir preso: sem pulo).
func _ao_soltar_limite() -> void:
	_soltar_de = _ultimo_mostra
	_soltar_t = 0
	_soltar_n = Game.sala.camera_soltar_quadros if Game.sala.camera_soltar_quadros > 0 else SOLTAR_QUADROS
	Game.sala.camera_soltar_quadros = 0
	_fechar_n = 0


## O limite acabou de ligar: em vez de pular, desliza a partir do que a tela mostra agora.
func _ao_ligar_limite(lim: Rect2, view: Vector2) -> void:
	_soltar_n = 0
	_fechar_n = Game.sala.camera_fechar_quadros if Game.sala.camera_fechar_quadros > 0 else FECHAR_QUADROS
	Game.sala.camera_fechar_quadros = 0
	_fechar_t = 0
	_fechar_off = position - preso(position, lim, view) if _snapped else Vector2.ZERO
	if _fechar_off == Vector2.ZERO:
		_fechar_n = 0


## Seguir normal (_cur): suave ate o alvo (preso no limite, se houver); no primeiro quadro e quando o
## pato muda de lugar de uma vez, corta.
func _seguir(player: Player, view: Vector2, lim: Rect2, com_limite: bool) -> void:
	_olhar = move_toward(_olhar, Game.sala.camera_olhar, PASSO_DO_OLHAR)
	var target := _alvo_livre(player, view)
	if com_limite:
		target = preso(target, lim, view)
	if not _snapped or player.position.distance_to(_pato_antes) > CORTE:
		_snapped = true
		_seguidor.pular_para(target)
	_pato_antes = player.position
	_seguidor.seguir(target)
	if com_limite:  # nunca mostra nada fora do retangulo
		_seguidor.prender(func(pos: Vector2) -> Vector2: return preso(pos, lim, view))
	_cur = _seguidor.posicao()


## Enquadramento exibido durante o deslize de fechar ou de soltar o limite (senao, _cur). O
## seguir (_cur) continua por baixo; so a exibicao e misturada.
func _passo_transicao_do_limite() -> Vector2:
	if _fechar_n > 0:
		# o que sobrava fora do limite encolhe ate zero (smoothstep): a parte de fora so diminui
		_fechar_t += 1
		var kf := clampf(float(_fechar_t) / _fechar_n, 0.0, 1.0)
		var off := _fechar_off * (1.0 - kf * kf * (3.0 - 2.0 * kf))
		if _fechar_t >= _fechar_n:
			_fechar_n = 0
		return _cur + off
	if _soltar_n > 0:
		# do enquadramento preso ate o normal, com aceleracao e freio (smoothstep)
		_soltar_t += 1
		var k := clampf(float(_soltar_t) / _soltar_n, 0.0, 1.0)
		if _soltar_t >= _soltar_n:
			_soltar_n = 0
		return _soltar_de.lerp(_cur, k * k * (3.0 - 2.0 * k))
	return _cur


## O ponto mostrado (mostrar), centrado e preso na sala (e no limite, se houver).
func _alvo_mostrado(view: Vector2, lim: Rect2, com_limite: bool) -> Vector2:
	var alvo := _mostra_ponto - view * 0.5
	alvo.x = _fit(alvo.x, 0.0, Game.sala.room_width, view.x)
	alvo.y = _fit(alvo.y, 0.0, Game.sala.room_height, view.y, true)
	if com_limite:
		alvo = preso(alvo, lim, view)
	return alvo
