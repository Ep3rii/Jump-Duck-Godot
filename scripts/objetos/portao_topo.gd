@tool
extends Node2D
## Portao do topo da torre: o fim da fase 9 (fase8.tscn, "O POCO ALTO") e o comeco da fase 10
## (fase_final.tscn) sao o MESMO portao. Arte: assets/sprites/arte/portao_topo.png
## (tools/arte/revisao_30_portao.py), 16 quadros de 48x64: 0-3 fechado com brilho (laco),
## 4-7 destrancando (a chave na fechadura, gira, o ferrolho corre para dentro da parede),
## 8 fechado e destrancado, 9-15 as folhas abrindo para dentro.
##
## modo SAIDA (fase 9): fechado ele e solido e nao ha rota por fora (a fase fecha a parede ate o
## teto em cima dele). O pato chega na frente com uma chave (Game.partida.keys): ele para (player.caminhada.conduzir),
## a chave sai do bolso, sobe acima da cabeca e voa girando ate a fechadura (desenhada aqui); o
## portao destranca, abre, a musica tensa volta ao normal e o pato atravessa andando sozinho ate o
## meio do vao. Ali o portao conta como a saida da fase (grupo "exit", como a placa de saida.gd):
## o pato entra no estado "saindo", anda para a borda e a fase termina. Sem chave, um aviso curto.
## modo ENTRADA (fase 10): comeca aberto; o pato entra andando pela borda (level.gd
## entrada_andando) e sai de dentro dele; quando passa, o portao fecha atras (quadros 15 -> 8) e
## volta a ser solido. So comeca a fechar depois da chegada (pato "alive") e com o pato fora do
## vao; se ele voltar e encostar nas folhas enquanto fecham, o portao abre de novo (nunca fecha
## com o pato dentro). Depois da chegada, uma trava fina do lado de fora (BARREIRA) impede que o
## pato saia da sala pela borda enquanto o portao nao esta fechado.
## Origem = meio da soleira (o pe do portao, no chao).
##
## PRIMEIRO PLANO (lote 35, tools/arte/revisao_35_portao_frente.py): o portao tem duas camadas.
## O FUNDO (este no, z da Mecanicas) e o portao inteiro com o corredor em perspectiva atras das
## folhas. A FRENTE (no filho "Frente", z absoluto Z_FRENTE, logo na frente do Jogador -500) e
## a ombreira + a folha do lado por onde o pato entra/sai (lado_frente()), uma sombra pontilhada
## na metade de dentro do vao e o MURO de pedra da ombreira ate a borda da sala (muro_frente).
## Cada pixel da frente e copia do fundo: sem o pato nada muda; com ele, a frente o cobre e ele
## some no escuro do portao (saida, fase 9) ou sai de dentro dele (entrada, fase 10).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Chave := preload("res://scripts/objetos/chave.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")

const ARTE := "portao_topo"
## Camada da frente: o lado direito e o esquerdo (mesmos 16 quadros do fundo) e o muro (16x64).
const ARTE_FRENTE := "portao_topo_frente"
const ARTE_FRENTE_ESQ := "portao_topo_frente_esq"
const ARTE_MURO := "portao_topo_muro"
const MURO_W := 16.0
## z absoluto da frente: na frente do Jogador (-500), atras das placas (-450) e particulas (-440).
const Z_FRENTE := -490
## Sem largura da sala (no editor, fora de uma fase) o muro tem este tanto.
const MURO_EDITOR := 32.0
const QUADROS := 16
const LARGURA := 48.0
const ALTURA := 64.0
const Q_DESTRANCA := 4  # primeiro quadro do destrancar
const Q_FECHADO := 8  # fechado e destrancado
const Q_ABRE := 9  # primeiro quadro das folhas abrindo
const FPS_BRILHO := 6.0
## px antes da face do portao em que o pato "usa" a chave (ou ouve o aviso sem ela)
const ALCANCE := 18.0
## Quadros de fisica de cada etapa.
const CHAVE_SOBE := 14  # a chave aparece e sobe acima da cabeca do pato
const CHAVE_VOA := 26  # voa em arco, girando, ate a fechadura
const PASSO_DESTRANCA := 10  # por quadro da arte (4..8)
const PASSO_ABRE := 6  # por quadro da arte (9..15)
const QUADRO_SEM_PAREDE := 12  # daqui em diante as folhas ja nao seguram o pato
## Buraco da fechadura no quadro da arte (pixel (24, 39) de 48x64), relativo a origem.
const FECHADURA := Vector2(0, -25)
const AVISO := "O PORTÃO ESTÁ TRANCADO... PRECISA DA CHAVE!"
## Modo entrada: px da trava invisivel do lado de fora das folhas (contra a borda da sala).
const BARREIRA := 8.0
## Modo entrada: folga (px) entre a mascara do pato e o vao para comecar/terminar de fechar.
const FOLGA := 2.0

@export_enum("Saída (abre com a chave)", "Entrada (fecha atrás do pato)") var modo := 0:
	set(v):
		modo = v
		_redesenha()
## Para onde o pato atravessa (1 = direita, -1 = esquerda).
@export var direcao := 1:
	set(v):
		direcao = v
		_redesenha()
## Muro de pedra na FRENTE do pato, da ombreira (lado_frente) para fora, em px: -1 = ate a borda
## da sala (o pato some atras dele ate sair da tela), 0 = sem muro.
@export var muro_frente := -1.0:
	set(v):
		muro_frente = v
		_redesenha()

var estado := "fechado"  # fechado | chave | destrancando | abrindo | aberto | fechando
var _t := 0
var _time := 0.0
var _aviso_ate := 0
var _chave_de := Vector2.ZERO  # onde a chave aparece (acima da cabeca do pato, global)
var _ja_chegou := false  # modo entrada: o pato ja terminou o 'chegando' (liga a BARREIRA)
var _frente: Node2D = null  # camada na frente do pato (desenhada por _desenha_frente)


func _ready() -> void:
	_cria_frente()
	if Engine.is_editor_hint():
		return
	add_to_group("solid")
	add_to_group("portao_topo")
	add_to_group("luz")
	if modo == 0:
		add_to_group("exit")
	else:
		estado = "aberto"


## O no filho que desenha a camada da frente (nao vai para a cena salva: sem owner).
func _cria_frente() -> void:
	if _frente != null:
		return
	_frente = Node2D.new()
	_frente.name = "Frente"
	_frente.z_as_relative = false
	_frente.z_index = Z_FRENTE
	_frente.draw.connect(_desenha_frente)
	add_child(_frente)


func _redesenha() -> void:
	queue_redraw()
	if _frente != null:
		_frente.queue_redraw()


## Lado (1 direita, -1 esquerda) que fica na frente do pato: o lado "de dentro" do portao, para
## onde ele vai na saida e de onde ele vem na entrada.
func lado_frente() -> int:
	return sentido() if modo == 0 else -sentido()


## Luz quente no brasao fechado; aberto, o corredor clareia um pouco (luz.gd).
func luzes() -> Array:
	if estado == "aberto":
		return [[global_position + Vector2(0, -24), 40.0, Color(1.0, 0.92, 0.78), 0.6]]
	return [[global_position + Vector2(0, -44), 34.0, Color(1.0, 0.9, 0.6), 0.7]]


## Solido (solids.gd) enquanto as folhas fecham o vao.
func get_rect() -> Rect2:
	if _solido():
		return _vao()
	if modo == 1 and _ja_chegou:
		return _barreira()
	return Rect2()


## O retangulo inteiro das folhas (48x64 sobre a soleira).
func _vao() -> Rect2:
	return Rect2(roundf(position.x) - LARGURA * 0.5, roundf(position.y) - ALTURA, LARGURA, ALTURA)


## Modo entrada: a trava fina do lado de fora (o lado oposto ao da 'direcao').
func _barreira() -> Rect2:
	var v := _vao()
	if sentido() > 0:
		return Rect2(v.position.x - BARREIRA, v.position.y, BARREIRA, ALTURA)
	return Rect2(v.end.x, v.position.y, BARREIRA, ALTURA)


## Modo entrada: a mascara do pato (com folga) encosta no vao das folhas?
func _pato_no_vao(p: Node2D) -> bool:
	if p == null or not p.has_method("get_mask"):
		return false
	var m: Rect2 = p.get_mask()
	return m.grow(FOLGA).intersects(_vao())


func _solido() -> bool:
	match estado:
		"aberto":
			return false
		"abrindo":
			if modo == 1:
				return false  # reabrindo atras do pato: nunca segura
			return quadro() < QUADRO_SEM_PAREDE
		"fechando":
			return false  # so volta a segurar quando termina de fechar
	return true


## Quadro da arte para o estado atual.
func quadro() -> int:
	match estado:
		"fechado", "chave":
			if modo == 1:
				return Q_FECHADO  # a fase 10 fechou atras do pato: destrancado, sem brilho
			return int(_time * FPS_BRILHO) % 4
		"destrancando":
			return mini(Q_DESTRANCA + int(float(_t) / PASSO_DESTRANCA), Q_FECHADO)
		"abrindo":
			return mini(Q_ABRE + int(float(_t) / PASSO_ABRE), QUADROS - 1)
		"fechando":
			return maxi(QUADROS - 1 - int(float(_t) / PASSO_ABRE), Q_FECHADO)
	return QUADROS - 1


func aberto() -> bool:
	return estado == "aberto"


# ------------------------------------------------------------- saida (grupo exit)
## Sentido em que o pato sai (CaminhadaPato.comecar_saida).
func sentido() -> int:
	return 1 if direcao >= 0 else -1


## Area que conclui a fase: do meio do vao ate alem da borda da sala, no sentido da saida.
## Fechado o portao e solido, entao ninguem chega nela antes de abrir.
func get_mask() -> Rect2:
	var x := roundf(global_position.x)
	var y := roundf(global_position.y)
	var longe := float(Game.sala.room_width) + 128.0
	if sentido() > 0:
		return Rect2(x - 4.0, y - ALTURA, longe, ALTURA + 8.0)
	return Rect2(x + 4.0 - longe, y - ALTURA, longe, ALTURA + 8.0)


func liberada() -> bool:
	return estado == "aberto"


## Abre na hora (testes) ou pelo caminho completo (gasta a chave, sem o voo da chave).
func abrir(na_hora := false) -> void:
	if estado != "fechado" or modo != 0:
		return
	if na_hora:
		estado = "aberto"
		_t = 0
		Game.audio.musica_tensa(false)
	else:
		_comeca_destrancar()


# --------------------------------------------------------------------- passo
func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	var p := get_tree().get_first_node_in_group("player") as Player
	match estado:
		"fechado":
			if modo == 0:
				_espera_a_chave(p)
		"chave":
			_t += 1
			if _t >= CHAVE_SOBE + CHAVE_VOA:
				Particulas.emit(get_tree(), "brilho", global_position + FECHADURA, 8)
				_comeca_destrancar()
			queue_redraw()
		"destrancando":
			var antes := quadro()
			_t += 1
			var q := quadro()
			if q != antes:
				if q == 5:
					Game.audio.play_sfx("key")  # a chave gira: estalo
				elif q == 6:
					Game.audio.play_sfx("crack")  # o ferrolho corre
				elif q == Q_FECHADO:
					Particulas.emit(get_tree(), "brilho", global_position + Vector2(0, -44), 14)
			if _t >= (Q_FECHADO - Q_DESTRANCA + 1) * PASSO_DESTRANCA:
				estado = "abrindo"
				_t = 0
				Game.audio.play_sfx("door")
				Game.audio.musica_tensa(false)  # o portao vencido: alivio
		"abrindo":
			_t += 1
			if _t >= (QUADROS - Q_ABRE) * PASSO_ABRE:
				estado = "aberto"
				_t = 0
				if modo == 0:
					_atravessa(p)
		"aberto":
			if modo == 1:
				_espera_passar(p)
		"fechando":
			if _pato_no_vao(p):
				_reabre()  # o pato voltou para o vao: nunca fecha com ele dentro
				return
			_t += 1
			if _t >= (QUADROS - 1 - Q_FECHADO) * PASSO_ABRE + PASSO_ABRE:
				estado = "fechado"
				_t = 0
				Game.audio.play_sfx("thud")


## Fechado (fase 9): com chave o pato para e a chave voa ate a fechadura; sem chave, aviso.
func _espera_a_chave(p: Player) -> void:
	if p == null or p.corpo.player_state != "alive":
		return
	var face := position.x - LARGURA * 0.5 if sentido() > 0 else position.x + LARGURA * 0.5
	var dx: float = (face - p.position.x) * sentido()
	var perto: bool = absf(p.position.y - position.y) < 4.0 and dx >= 0.0 and dx <= ALCANCE
	if not perto:
		return
	if Game.partida.keys > 0:
		Game.partida.keys -= 1
		Game.audio.play_sfx("pickup")
		estado = "chave"
		_t = 0
		_chave_de = p.global_position + Vector2(0, -22)
		Particulas.emit(get_tree(), "brilho", _chave_de, 6)
		# o pato fica parado ate o portao abrir (depois anda sozinho para dentro)
		var total := CHAVE_SOBE + CHAVE_VOA + (Q_FECHADO - Q_DESTRANCA + 1) * PASSO_DESTRANCA \
			+ (QUADROS - Q_ABRE) * PASSO_ABRE + 30
		p.caminhada.conduzir(p.position.x, total)
	elif Engine.get_physics_frames() > _aviso_ate:
		_aviso_ate = Engine.get_physics_frames() + 240
		Game.audio.play_sfx("denied")
		Game.legendas.legendar([AVISO], 2.6, false)


func _comeca_destrancar() -> void:
	estado = "destrancando"
	_t = 0
	Game.audio.play_sfx("unlock")


## Aberto (fase 9): o pato anda sozinho ate o meio do vao; ali a saida (get_mask) o leva embora.
func _atravessa(p: Player) -> void:
	if p != null and (p.corpo.player_state == "auto" or p.corpo.player_state == "alive"):
		p.caminhada.conduzir(position.x + 2.0 * sentido())


## Aberto (fase 10): fecha so depois da chegada (pato "alive", com o controle) e com o pato ja
## fora do vao, do lado da sala.
func _espera_passar(p: Player) -> void:
	if p == null or p.corpo.player_state != "alive":
		return
	_ja_chegou = true
	var alem: float = (p.position.x - position.x) * sentido()
	if alem > LARGURA * 0.5 + 10.0 and not _pato_no_vao(p):
		estado = "fechando"
		_t = 0
		Game.audio.play_sfx("door")


## Fechando (fase 10) e o pato encostou: as folhas voltam a abrir do quadro em que estavam.
func _reabre() -> void:
	var q := quadro()
	estado = "abrindo"
	_t = maxi(q - Q_ABRE, 0) * PASSO_ABRE
	if q < QUADROS - 2:
		Game.audio.play_sfx("door")  # so se ja tinha fechado um pouco (nao repete o som no vai e vem)


# ------------------------------------------------------------------- desenho
func _process(delta: float) -> void:
	_time += delta
	_redesenha()


## Onde a chave esta (global) no voo ate a fechadura.
func _pos_chave() -> Vector2:
	var alto := _chave_de + Vector2(0, -12)
	if _t < CHAVE_SOBE:
		var k := float(_t) / CHAVE_SOBE
		return _chave_de.lerp(alto, 1.0 - (1.0 - k) * (1.0 - k))
	var k2 := clampf(float(_t - CHAVE_SOBE) / CHAVE_VOA, 0.0, 1.0)
	var alvo := global_position + FECHADURA
	var meio := alto.lerp(alvo, 0.5) + Vector2(0, -14)  # arco por cima
	var a := alto.lerp(meio, k2)
	var b := meio.lerp(alvo, k2)
	return a.lerp(b, k2).round()


func _quadro_desenho() -> int:
	if Engine.is_editor_hint():
		return 0 if modo == 0 else QUADROS - 1
	return quadro()


## FUNDO (atras do pato): o portao inteiro, com o corredor em perspectiva atras das folhas.
func _draw() -> void:
	if not Sprites.has_art(ARTE):
		draw_rect(Rect2(-LARGURA * 0.5, -ALTURA, LARGURA, ALTURA), Color("#3e2731"))
		return
	Sprites.draw_art(self, ARTE, -LARGURA * 0.5, -ALTURA, _quadro_desenho(), QUADROS)


## FRENTE (na frente do pato): ombreira + folha do lado de dentro, a sombra do vao e o muro; e a
## chave voando (por cima de tudo do portao, ate entrar na fechadura).
func _desenha_frente() -> void:
	var lado := lado_frente()
	var arte := ARTE_FRENTE if lado > 0 else ARTE_FRENTE_ESQ
	if Sprites.has_art(arte):
		Sprites.draw_art(_frente, arte, -LARGURA * 0.5, -ALTURA, _quadro_desenho(), QUADROS)
	var w := _muro_largura()
	if w > 0.0 and Sprites.has_art(ARTE_MURO):
		var t := Sprites.art(ARTE_MURO)
		var feito := 0.0
		while feito < w:
			var pedaco := minf(MURO_W, w - feito)
			if lado > 0:
				_frente.draw_texture_rect_region(t, Rect2(LARGURA * 0.5 + feito, -ALTURA, pedaco,
					ALTURA), Rect2(0.0, 0.0, pedaco, ALTURA))
			else:
				# para a esquerda: o pedaco cortado fica na ponta de fora (a emenda com a ombreira
				# e sempre a do lado direito do bloco)
				_frente.draw_texture_rect_region(t, Rect2(-LARGURA * 0.5 - feito - pedaco,
					-ALTURA, pedaco, ALTURA), Rect2(MURO_W - pedaco, 0.0, pedaco, ALTURA))
			feito += pedaco
	if estado == "chave" and not Engine.is_editor_hint():
		# a chave de prata girando no caminho (o quadro 4 da arte ja a mostra na fechadura)
		Chave.draw_key(_frente, to_local(_pos_chave()), int(_time * 18.0))


## Largura (px) do muro da frente: muro_frente, ou (-1) ate a borda da sala no lado_frente.
func _muro_largura() -> float:
	if muro_frente >= 0.0:
		return muro_frente
	var sala := _largura_sala()
	if sala <= 0.0:
		return MURO_EDITOR
	var x := roundf(global_position.x)
	var w := sala - (x + LARGURA * 0.5) if lado_frente() > 0 else x - LARGURA * 0.5
	return clampf(w, 0.0, 512.0)


func _largura_sala() -> float:
	if not Engine.is_editor_hint():
		return float(Game.sala.room_width)
	var n: Node = get_parent()
	while n != null:
		if "room_size" in n:
			return float(n.room_size.x)
		n = n.get_parent()
	return 0.0
