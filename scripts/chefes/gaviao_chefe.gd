extends Enemy
## Chefe gaviao (Fase Final). Grande e gordo (48x48 px). Vive numa arena isolada (arena_chefe.gd,
## grade de ferro da torre) delimitada por limite_esq / limite_dir / chao.
##
## A luta comeca quando a arena termina de fechar (comecar_luta). Ciclo (etapa 1 com 5 de vida,
## etapa 2 com mais 5):
## 1. voo: paira no alto, seguindo o pato;
## 2. sequencia de MERGULHOS: grita (aviso), mira onde o pato esta e mergulha em linha reta;
##    ao bater no chao (ou num ressalto) sobe de volta. 3 mergulhos na etapa 1, 5 na etapa 2;
## 3. INVESTIDA: desce ate a parede do lado oposto ao pato, raspa as garras e atravessa a arena
##    rente ao chao (pule por cima ou suba num ressalto)... e bate na parede da torre;
## 4. atordoado: fica no chao com estrelinhas, sem machucar: a hora facil (aguenta 2 pisoes).
##    Depois de 2 pisoes, ou quando o tempo acaba, levanta voo.
## CAIXA ARREMESSADA (caixa.gd -> acerto_de_caixa): nao tira vida, ATORDOA. Vale no voo, aviso,
## mergulho, subida e nos 3 passos da investida (preparar, carga_aviso, investida); nas falas, na
## fuga do duelo, na transicao de etapa, ja atordoado ou caindo, nao. Acertado, ele despenca
## (estado "caindo": sem machucar e sem levar golpe, com um empurraozinho para o lado da caixa)
## ate o chao ou um ressalto e fica atordoado como depois da investida: a hora do pisao. Para nao
## virar laco infinito, so outra caixa o atordoa depois que ele volta a atacar (proximo aviso ou
## carga_aviso: _caixa_pronta).
## O PISAO VALE ate no meio do ataque (pode_levar_golpe: mergulho, queda, preparar, raspar as
## garras, investida): tira 1, ele pisca (sem machucar) e o ataque e interrompido -- recua para o
## alto (_recuar). No maximo 1 golpe por ataque fora do atordoado (_golpe_no_ataque, zerado so no
## proximo aviso/carga_aviso). Pairando no alto (voo, aviso, subida) ele NAO e pisavel: pular
## nele por baixo ou de um ressalto machuca o pato (senao a luta final virava malabarismo: do
## ressalto o pulo duplo alcanca e o quique caia nele de novo a cada ~50 quadros). Tambem nao
## conta nas falas, na fuga do duelo e na transicao de etapa.
## Com 5 de vida perdida passa para a etapa 2 (grita, pisca vermelho, deixa cair um coracao) e
## fica mais rapido. Encostar nele pelos lados/de baixo machuca, menos atordoado.
##
## Sem barra de vida: o dano aparece no proprio gaviao e se acumula. A arte tem 5 linhas (uma a
## cada 2 golpes, a 1a ja no 1o golpe; cada uma soma algo novo: topete arrepiado, tres penas
## faltando na asa, cauda depenada e peito/bico sem brilho; olho roxo e a pena do meio da asa
## arrancada; todas as cores apagadas, peito arrepiado e bico lascado; ponta da asa depenada e
## falha de pele), cada golpe solta um punhado de penas, ferido ele perde penas o tempo todo e
## o voo fica mais baixo e pesado.

const DISPLAY_NAME := "GAVIÃO"
const STAGE_HP := 5
const HITS_PER_STUN := 2
const HURT_TIME := 40
const TRANSITION_TIME := 100
const DUELO_HP := 5
const DUELO_TONTO := 120  # quadros atordoado depois de cada mergulho no duelo
const FALA_SEG := 2.8  # segundos de cada legenda das falas
const ChaveReiScene := preload("res://scenes/chave_rei.tscn")

const VidaScene := preload("res://scenes/vida.tscn")
const Sprites := preload("res://scripts/nucleo/sprites.gd")
const ARTE := "chefe_gaviao"
## chefe_gaviao.png (tools/arte/revisao_05_chefes.py): quadros de 48x48, 16 por bloco, 5 linhas
## de dano. Contorno externo 3e2731 (o das aves menores). Blocos (primeiro quadro):
const B_VOO := 0
const B_GRITO := 16
const B_MERGULHO := 32  # 32..39 entrada (tocada 1 vez) e 40..47 laco
const B_INVESTIDA := 48
const B_ATORDOADO := 64
const B_RASPAR := 80  # raspar garras (carga_aviso)
const B_FURIA := 96  # transicao para a etapa 2: penas erissadas, paleta vermelha pulsando
const B_FUGA := 112  # fuga do duelo segurando a chave dourada
const B_FALA := 128  # falas: bico mexendo
const B_DERROTA := 144  # rodopio com penas (tocado por Derrota depois que o chefe some)
const B_GRITO_CLARAO := 160  # o grito com a paleta trocada (ffffff/fee761): pisca do aviso
const B_VOO_FURIA := 176  # o voo com a paleta vermelha: pulsos da etapa 2
## Quadros da arte nova; a contagem real sai da largura da tira (_n_quadros): com uma tira mais
## curta (arte antiga de 80 quadros) os blocos que faltam caem no bloco antigo equivalente.
const QUADROS := 192
const QUADRO := 48  # lado do quadro em px do jogo (G_LADO em chefes.py)
const LINHAS_DANO := 5  # linhas da tira: 0 = inteiro ... 4 = muito machucado (G_NIVEIS)
const PIVO := Vector2(24, 29)  # centro do corpo no quadro de 48 (G_PIVO em chefes.py)
const PIVO_32 := Vector2(16, 15)  # reserva: arte antiga de 32x32 (1 linha), se for a gravada
## Estados em que ele nao leva golpe: fora da luta (espera), falas, fuga do duelo e a transicao
## de etapa (grito da furia).
const ESTADOS_SEM_GOLPE := ["espera", "fala", "fuga", "transicao"]
## Estados pairando no alto: nao e pisavel (so machuca quem encosta). O pisao vale nos ataques.
const ESTADOS_NO_ALTO := ["voo", "aviso", "subida"]
## Distancia do centro ate a parede quando a investida bate (a cauda e o bico tem ~24 px).
const MARGEM_PAREDE := 26.0
const MARGEM_VOO := 28.0
## Estados em que a caixa arremessada o atordoa (se _caixa_pronta).
const ESTADOS_CAIXA_ATORDOA := ["voo", "aviso", "mergulho", "subida", "preparar", "carga_aviso", "investida"]
## Queda depois da caixa: gravidade, velocidade maxima e o empurrao para o lado da caixa.
const QUEDA_GRAVIDADE := 0.35
const QUEDA_MAX := 6.0
const QUEDA_EMPURRAO := 1.2
const QUEDA_ATRITO := 0.92
const Solids := preload("res://scripts/nucleo/solids.gd")


## Paredes e chao da arena (px). A investida termina batendo numa das paredes.
@export var limite_esq := 208.0
@export var limite_dir := 528.0
@export var chao := 192.0
## Altura do centro no voo: o topo da asa (28 px acima do centro) fica abaixo do teto.
@export var altura_voo := 66.0
## Duelo da Sala do Trono (Fase 6): luta breve so com mergulhos. Depois de cada mergulho ele
## fica atordoado no chao (1 golpe por vez); com DUELO_HP golpes ele nao cai: desafia o pato
## (falas_fim), deixa cair a chave dourada (chave_rei.tscn) e voa para o topo da torre.
@export var duelo := false
## Falas antes da luta (legendas automaticas, Game.legendas.legendar): ele so ataca depois delas.
@export var falas_inicio := PackedStringArray()
## Falas do fim do duelo (so no duelo), enquanto paira antes de fugir.
@export var falas_fim := PackedStringArray()

var state := "espera"  # espera | fala | fuga | voo | aviso | mergulho | queda (so no duelo) | subida | preparar | carga_aviso | investida | caindo (caixa) | atordoado | transicao
var dir := -1
var stage := 1
var dives_left := 3
var hits_in_stun := 0
var _timer := 0
var _anim := 0.0
var _vel := Vector2.ZERO
var _target := Vector2.ZERO
var _pos_inicial := Vector2.ZERO
var _coracao: Node2D = null  ## coracao solto na etapa 2 (reiniciar_luta o tira)
var _chave_solta := false  ## duelo: a chave dourada ja caiu
var _merg_t := 0.0  ## quadros desde o comeco do mergulho (a asa fecha por etapas so uma vez)
## Ja levou 1 golpe neste ataque (fora do atordoado): nao leva outro ate o proximo aviso ou
## carga_aviso. Garante 1 golpe por ataque, mesmo que o pato o alcance de novo.
var _golpe_no_ataque := false
## A caixa arremessada pode atordoa-lo agora? false depois de um atordoamento por caixa, true de
## novo quando ele volta a atacar (aviso / carga_aviso), ao comecar ou reiniciar a luta.
var _caixa_pronta := true
## Quantas vezes a caixa o atordoou (testes e HUD de depuracao).
var atordoado_por_caixa := 0


func sombra_largura() -> float:
	return 38.0


## Clarao em volta do chefe nas fases escuras (luz.gd): o miolo (raio * 0.45 = 24 px) cobre o
## corpo 48x48 inteiro, entao ele fica com a cor da propria arte em qualquer ponto da arena,
## como o pato. Sem o 5o campo: nao conta como luz da parede.
func luzes() -> Array:
	return [[global_position, 54.0, Color(1.0, 1.0, 1.0), 0.85]]


func _enemy_ready() -> void:
	add_to_group("chefe")
	add_to_group("luz")  # luz.gd: como o pato, o chefe nao escurece longe das tochas
	max_hp = DUELO_HP if duelo else STAGE_HP * 2
	hp = max_hp
	hurt_frames = HURT_TIME
	effect_offset = Vector2(0, -6)
	particula_derrota = "pena"
	particulas_qtd = 48
	_pos_inicial = position


# ------------------------------------------------------------- parametros por etapa
func _hover_time() -> int:
	return 80 if stage == 1 else 50


func _dives() -> int:
	if duelo:
		return 9999  # no duelo so mergulha
	return 3 if stage == 1 else 5


func _warn_time() -> int:
	return 30 if stage == 1 else 20


func _dive_speed() -> float:
	return 4.0 if stage == 1 else 5.2


func _charge_warn() -> int:
	return 40 if stage == 1 else 26


func _charge_speed() -> float:
	return 4.5 if stage == 1 else 6.0


func _stun_time() -> int:
	return 170 if stage == 1 else 140


func _fly_speed() -> float:
	return 2.0 if stage == 1 else 2.8


func _charge_y() -> float:
	return chao - 9.0


## Golpes levados (0..9).
func golpes() -> int:
	return clampi(max_hp - hp, 0, max_hp)


## Linha da arte com o dano acumulado: uma a cada 2 golpes (1 golpe ja muda), 0..4.
func nivel_dano() -> int:
	return clampi(floori((golpes() + 1) / 2.0), 0, LINHAS_DANO - 1)


## Voo mais pesado com o dano: paira mais baixo e balanca mais devagar e mais fundo.
func _altura_pairar() -> float:
	return altura_voo + golpes() * 1.5 + sin(_anim * (0.07 - golpes() * 0.003)) * (4.0 + golpes() * 0.4)


# ---------------------------------------------------------------- contrato Enemy
func get_mask() -> Rect2:
	return Rect2(roundf(position.x) - 18.0, roundf(position.y) - 14.0, 36.0, 22.0)


func stomp_line_y() -> float:
	return position.y - 9.0


func harmful() -> bool:
	# piscando depois do golpe nao machuca: o pisao que o faz levantar voo nao fere o pato logo depois
	return hp > 0 and not is_hurt() and not state in ["espera", "fala", "fuga", "caindo", "atordoado", "transicao"]


## Pode levar golpe (pisao) agora? Atordoado sempre; nos ataques (mergulho, queda, preparar,
## carga_aviso, investida) 1 vez por ataque; pairando no alto, nas falas, na transicao e
## despencando depois da caixa (caindo), nunca. A caixa nao tira vida: acerto_de_caixa().
func pode_levar_golpe() -> bool:
	if hp <= 0 or derrotado or state in ESTADOS_SEM_GOLPE or state == "caindo":
		return false
	if state == "atordoado":
		return true
	if state in ESTADOS_NO_ALTO:
		return false
	return not _golpe_no_ataque


func hit(damage: int = 1) -> void:
	if not pode_levar_golpe() or is_hurt():
		return
	var estava := state
	super(damage)
	if hp <= 0:
		return
	Game.partida.boss_hp = hp
	# penas voando a cada golpe (o dano fica no desenho: nivel_dano)
	Particulas.emit(get_tree(), "pena", position + Vector2(0, -8), 6 + golpes())
	if estava != "atordoado":
		# golpe no meio do ataque: o ataque acaba e ele recua (ou muda de etapa)
		if not duelo and hp == STAGE_HP:
			_start_transition()
		else:
			_recuar(estava)
		return
	hits_in_stun += 1
	if duelo:
		_take_off()  # um golpe por mergulho
	elif hp == STAGE_HP:
		_start_transition()
	elif hits_in_stun >= HITS_PER_STUN:
		_take_off()


## Pisado no meio do ataque: o ataque e interrompido e ele sobe de
## volta ao voo (subida), piscando e sem machucar por HURT_TIME. O ciclo segue de onde estava:
## o mergulho interrompido conta como feito; a investida interrompida (ou a preparacao dela)
## fecha o ciclo e os mergulhos recomecam. Ate o proximo aviso/carga_aviso nao leva outro golpe.
func _recuar(estava: String) -> void:
	match estava:
		"mergulho", "queda":
			dives_left = maxi(dives_left - 1, 0)
		"preparar", "carga_aviso", "investida":
			dives_left = _dives()
	_golpe_no_ataque = true
	state = "subida"
	_vel = Vector2.ZERO
	hits_in_stun = 0
	Game.audio.play_sfx("screech")


# ---------------------------------------------------------------- caixa arremessada
## A caixa pode atordoa-lo agora?
func caixa_atordoa() -> bool:
	return hp > 0 and not derrotado and _caixa_pronta and state in ESTADOS_CAIXA_ATORDOA


## Chamado pela caixa arremessada (caixa.gd) quando ela encosta no corpo. NAO tira vida.
## Devolve o que a caixa deve fazer:
## "atordoou" = acertou e ele despenca atordoado (a caixa quica e cai);
## "quicou"   = bateu nele sem efeito (ja atordoado/caindo, ou caixa ainda nao liberada);
## ""         = atravessa (falas, fuga, transicao, espera: ele nao esta na luta).
func acerto_de_caixa(caixa: Node2D) -> String:
	if hp <= 0 or derrotado or state in ESTADOS_SEM_GOLPE:
		return ""
	if not caixa_atordoa():
		return "quicou"
	var lado := 1.0
	if caixa != null:
		var vx: float = caixa.vel.x
		lado = signf(vx) if vx != 0.0 else signf(position.x - caixa.position.x)
		if lado == 0.0:
			lado = 1.0
	_derrubar(lado)
	return "atordoou"


## Acertado pela caixa: despenca (estado caindo) com um empurraozinho para o lado dela. Ao tocar
## o chao (ou um ressalto) fica atordoado (_pousar_caido).
func _derrubar(lado: float) -> void:
	_caixa_pronta = false
	atordoado_por_caixa += 1
	state = "caindo"
	_vel = Vector2(lado * QUEDA_EMPURRAO, 0.0)
	hits_in_stun = 0
	dir = -int(lado)  # a cabeca vira para o lado de onde a caixa veio
	Particulas.emit(get_tree(), "pena", position + Vector2(0, -8), 6 + golpes())
	Particulas.emit(get_tree(), "brilho", position + Vector2(-lado * 12.0, -10.0), 5)
	Game.audio.play_sfx("crack")
	Game.audio.play_sfx("screech")


## Corpo para a queda (base em centro + 8, como no mergulho).
func _rect_queda(p: Vector2) -> Rect2:
	return Rect2(roundf(p.x) - 16.0, roundf(p.y) - 10.0, 32.0, 18.0)


## Despencando depois da caixa: cai com gravidade ate o chao da arena ou o topo de um ressalto
## (solido ou degrau fino); as caixas nao seguram (ele cai por cima delas ate o piso). Se a
## caixa o pegou com o corpo dentro de um ressalto (subindo atravessa), so o chao segura ate
## ele sair de dentro.
func _caindo_step() -> void:
	var snap := Solids.snapshot(get_tree())
	var x_min := limite_esq + MARGEM_PAREDE
	var x_max := limite_dir - MARGEM_PAREDE
	# empurrao para o lado, parando nas paredes e nos solidos
	_vel.x *= QUEDA_ATRITO
	if absf(_vel.x) < 0.05:
		_vel.x = 0.0
	if _vel.x != 0.0:
		var nx := clampf(position.x + _vel.x, x_min, x_max)
		var dentro_x := Solids.hits(snap, _rect_queda(position), _boxes())
		if dentro_x or not Solids.hits(snap, _rect_queda(Vector2(nx, position.y)), _boxes()):
			position.x = nx
		else:
			_vel.x = 0.0
	_vel.y = minf(_vel.y + QUEDA_GRAVIDADE, QUEDA_MAX)
	var alvo := chao - 8.0
	var passo := ceili(_vel.y)
	var dy := _vel.y / maxf(1.0, float(passo))
	for _k in passo:
		var dentro := Solids.hits(snap, _rect_queda(position), _boxes())
		var pe := roundf(position.y) + 8.0
		var next := Vector2(position.x, minf(position.y + dy, alvo))
		if not dentro and Solids.hits_pe(snap, _rect_queda(next), pe, _boxes()):
			position.y = roundf(position.y)
			var guarda := 0
			while guarda < 8 and not Solids.hits_pe(snap, _rect_queda(position + Vector2(0, 1)),
					roundf(position.y) + 8.0, _boxes()):
				position.y += 1.0
				guarda += 1
			_pousar_caido()
			return
		position = next
		if position.y >= alvo:
			position.y = alvo
			_pousar_caido()
			return


## Fim da queda da caixa: atordoado (o tempo do atordoado da investida; no duelo, DUELO_TONTO).
func _pousar_caido() -> void:
	_vel = Vector2.ZERO
	state = "atordoado"
	_timer = DUELO_TONTO if duelo else _stun_time()
	hits_in_stun = 0
	Particulas.emit(get_tree(), "pouso", Vector2(position.x - dir * 30.0, position.y + 7.0), 6,
		Vector2(-dir * 1.0, 0.0))
	if golpes() > 0:
		Particulas.emit(get_tree(), "pena", position + Vector2(0, -10), 2 + floori(golpes() / 2.0))
	Game.audio.play_sfx("thud")


func defeat() -> void:
	if duelo:
		_fugir()
		return
	Game.partida.boss_hp = 0
	Game.partida.clear_boss()
	Game.audio.play_sfx("complete")
	_defeat_sem_poof(_soltar_derrota())


## Com a derrota pintada solta, o poof generico do enemy.defeat() (Efeito e particulas no centro)
## cobriria os primeiros quadros dela: some com o Efeito que o super() acabou de criar e nao solta
## particulas. Sem a derrota pintada (arte antiga), o poof fica como era.
func _defeat_sem_poof(d: Node) -> void:
	var pai := get_parent()
	var antes := pai.get_child_count() if pai != null else 0
	if d != null:
		particulas_qtd = 0
	super.defeat()
	if d == null or pai == null:
		return
	for k in range(pai.get_child_count() - 1, antes - 1, -1):
		var n := pai.get_child(k)
		if n != d and n.scene_file_path == EfeitoScene.resource_path:
			n.queue_free()


## Rodopio da derrota (bloco B_DERROTA da linha de dano final) num no proprio: o chefe some na
## hora (a arena e os testes contam com isso) e o rodopio sobe, cai ate o chao e some.
func _soltar_derrota() -> Node:
	if not _tem_bloco(B_DERROTA) or get_parent() == null:
		return null
	var qa := _quadro_arte()
	var d := Derrota.new()
	d.textura = Sprites.art(ARTE)
	d.lado = qa.x
	d.linha = int(qa.z) - 1
	d.pivo = _pivo()  # o mesmo pivo do chefe: o rodopio comeca exatamente onde o sprite estava
	# pouso: a linha opaca mais baixa do rodopio (o maior fundo dos 16 quadros) encosta no chao
	var fundo := -1
	for q in range(B_DERROTA, B_DERROTA + 16):
		fundo = maxi(fundo, _fundo_quadro(q))
	d.fundo = float(fundo) if fundo >= 0 else qa.y - 1.0
	d.chao = chao
	d.espelha = dir < 0
	d.position = position.round()
	d.z_as_relative = z_as_relative
	d.z_index = z_index
	get_parent().add_child(d)
	return d


## Derrota do gaviao: rodopia (16 quadros, uma volta) subindo e caindo ate o chao, e some em
## quadriculado (alfa do material_dither, pixel cheio ou vazio). O quadro e desenhado com o mesmo
## pivo do chefe (PIVO), para nao pular na troca.
class Derrota extends Node2D:
	const FxDither := preload("res://scripts/nucleo/pixelfx.gd")
	const QUADRO_FPS := 2.0  # quadros de fisica por quadro da arte (uma volta em ~0,5 s)
	const GRAVIDADE := 0.18
	const SUMIR := 40.0
	const BLOCO := 144  # B_DERROTA
	var textura: Texture2D
	var lado := 48.0
	var linha := 0
	var pivo := Vector2(24, 29)  # PIVO do chefe (passado em _soltar_derrota)
	var fundo := 47.0  # linha opaca mais baixa dos quadros do rodopio
	var chao := 192.0
	var espelha := false
	var _t := 0.0
	var _vy := -3.2
	var _y := 0.0
	var _no_chao := -1.0

	func _ready() -> void:
		material = FxDither.material_dither()
		_y = position.y

	func _physics_process(_delta: float) -> void:
		if Game.estado.game_state != "playing":
			return
		_t += 1.0
		if _no_chao < 0.0:
			_vy += GRAVIDADE
			_y += _vy
			# a linha 'fundo' do quadro ocupa [y - pivo.y + fundo, +1): termina no chao
			var pouso := chao - fundo - 1.0 + pivo.y
			if _vy > 0.0 and _y > pouso:
				_y = pouso
				_no_chao = _t
		else:
			modulate.a = clampf(1.0 - (_t - _no_chao) / SUMIR, 0.0, 1.0)
			if _t - _no_chao > SUMIR:
				queue_free()
		position.y = roundf(_y)
		queue_redraw()

	func _draw() -> void:
		if textura == null:
			return
		var q := BLOCO + int(_t / QUADRO_FPS) % 16
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(-1, 1) if espelha else Vector2.ONE)
		draw_texture_rect_region(textura, Rect2(-pivo, Vector2(lado, lado)),
			Rect2(q * lado, linha * lado, lado, lado))
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## Usado pelos testes para pular direto para um estado.
func force_state(s: String, frames := 999) -> void:
	state = s
	_timer = frames
	_golpe_no_ataque = false
	_caixa_pronta = true
	if s == "atordoado":
		position.y = chao - 8.0
		hits_in_stun = 0


func _player() -> Node2D:
	return get_tree().get_first_node_in_group("player")


# ---------------------------------------------------------------- arena (arena_chefe.gd)
## A arena terminou de fechar (grade da entrada e da saida descidas): comeca a luta.
func comecar_luta(_arena: Node = null) -> void:
	if state != "espera":
		return
	if not falas_inicio.is_empty():
		state = "fala"
		_timer = roundi(Game.legendas.legendar(Array(falas_inicio), FALA_SEG) * 60.0)
		return
	_start_fight()


## O pato reapareceu fora da arena: tudo volta ao comeco (vida cheia, etapa 1, no lugar).
func reiniciar_luta() -> void:
	state = "espera"
	stage = 1
	hp = max_hp
	_hurt_until = -1
	hits_in_stun = 0
	_golpe_no_ataque = false
	_caixa_pronta = true
	dives_left = _dives()
	_timer = 0
	_vel = Vector2.ZERO
	position = _pos_inicial
	# o coracao da etapa 2 que ficou no chao some: a luta recomeca do zero (e soltara outro)
	if _coracao_no_chao():
		_coracao.queue_free()
	_coracao = null
	Game.partida.clear_boss()
	queue_redraw()


func _tem_arena() -> bool:
	return get_tree().get_first_node_in_group("arena_chefe") != null


# ------------------------------------------------------------------- logica
func _physics_process(_delta: float) -> void:
	if Game.estado.game_state != "playing":
		return
	_anim += 1.0
	# pisao vale atordoado e nos ataques (1 por ataque), nunca pairando no alto (pode_levar_golpe)
	stompable = pode_levar_golpe()
	var p := _player()
	if state != "espera":
		_timer -= 1
		# ferido, perde penas o tempo todo (mais vezes quanto mais machucado)
		var g := golpes()
		if g >= 3 and int(_anim) % maxi(24, 110 - g * 9) == 0:
			Particulas.emit(get_tree(), "pena", position + Vector2(-dir * 10.0, -4.0), 1)
	match state:
		"fala":
			if p != null:
				dir = 1 if p.position.x >= position.x else -1
			if _timer <= 0:
				_start_fight()
		"fuga":
			_fuga_step()
		"espera":
			# sem arena (cena de teste antiga): comeca quando o pato entra entre as paredes
			if not _tem_arena() and p != null and p.position.x > limite_esq + 24.0 and p.position.x < limite_dir:
				_start_fight()
		"voo":
			var tx := clampf(p.position.x if p != null else position.x, limite_esq + MARGEM_VOO, limite_dir - MARGEM_VOO)
			var target := Vector2(tx, _altura_pairar())
			dir = 1 if target.x > position.x else -1
			position = position.move_toward(target, _fly_speed())
			if _timer <= 0:
				if dives_left > 0:
					state = "aviso"
					_timer = _warn_time()
					_golpe_no_ataque = false  # ataque novo: aceita 1 golpe de novo
					_caixa_pronta = true  # e a caixa volta a atordoar
					Game.audio.play_sfx("screech")
				else:
					state = "preparar"
					var side := -1.0 if (p != null and p.position.x > (limite_esq + limite_dir) * 0.5) else 1.0
					_target = Vector2(limite_esq + MARGEM_PAREDE + 8.0 if side < 0 else limite_dir - MARGEM_PAREDE - 8.0, _charge_y())
		"aviso":
			if p != null:
				dir = 1 if p.position.x >= position.x else -1
			if _timer <= 0:
				_start_dive(p)
		"mergulho":
			_dive_step()
		"queda":
			_queda_step()
		"subida":
			var target := Vector2(clampf(position.x, limite_esq + MARGEM_VOO, limite_dir - MARGEM_VOO), altura_voo + golpes() * 1.5)
			position = position.move_toward(target, 2.5)
			if position.distance_to(target) < 1.0:
				state = "voo"
				_timer = floori(_hover_time() / 2.0)
		"preparar":
			dir = 1 if _target.x > position.x else -1
			position = position.move_toward(_target, 3.0)
			if position.distance_to(_target) < 1.0:
				state = "carga_aviso"
				_timer = _charge_warn()
				_golpe_no_ataque = false  # ataque novo: aceita 1 golpe de novo
				_caixa_pronta = true  # e a caixa volta a atordoar
				dir = 1 if position.x < (limite_esq + limite_dir) * 0.5 else -1
				Game.audio.play_sfx("screech")
		"carga_aviso":
			if _timer <= 0:
				state = "investida"
				_vel = Vector2(dir * _charge_speed(), 0)
				Game.audio.play_sfx("swoop")
		"investida":
			_charge_step()
		"caindo":
			_caindo_step()
		"atordoado":
			if _timer <= 0:
				_take_off()
		"transicao":
			var target := Vector2((limite_esq + limite_dir) * 0.5, altura_voo + golpes() * 1.5)
			position = position.move_toward(target, 2.0)
			if _timer <= 0:
				state = "voo"
				_timer = _hover_time()
				dives_left = _dives()
	queue_redraw()


func _start_fight() -> void:
	state = "voo"
	_golpe_no_ataque = false
	_caixa_pronta = true
	_timer = _hover_time()
	dives_left = _dives()
	Game.partida.set_boss(DISPLAY_NAME, hp, max_hp)  # so os valores: o HUD nao desenha barra de chefe
	Game.audio.play_sfx("screech")


func _start_dive(p: Node2D) -> void:
	_target = (p.position + Vector2(0, -8)) if p != null else Vector2(position.x, chao)
	var d := _target - position
	if d.length() < 1.0:
		d = Vector2(0, 1)
	_vel = d.normalized() * _dive_speed()
	_merg_t = 0.0
	state = "mergulho"
	Game.audio.play_sfx("swoop")


func _dive_step() -> void:
	var snap := Solids.snapshot(get_tree())
	var next := position + _vel
	var r := Rect2(roundf(next.x) - 16.0, roundf(next.y) - 10.0, 32.0, 18.0)
	var no_chao := next.y > chao - 8.0
	var out := next.x < limite_esq + 22.0 or next.x > limite_dir - 22.0 or no_chao
	if out or Solids.hits(snap, r, _boxes()) or _bico_bate(snap, next):
		if duelo:
			# no duelo o mergulho termina com ele tonto no chao: a hora do pisao. Se parou no ar
			# (limite da arena ou parede antes do chao), termina a descida na vertical primeiro,
			# em vez de teleportar para o chao
			if not no_chao and position.y < chao - 8.0:
				position.x = clampf(position.x, limite_esq + 22.0, limite_dir - 22.0)
				_vel = Vector2(0.0, maxf(_dive_speed(), 1.0))
				state = "queda"
				return
			_ficar_tonto_duelo()
			return
		dives_left -= 1
		state = "subida"
		Game.audio.play_sfx("thud")
		return
	position = next
	_merg_t += 1.0


## Duelo: o mergulho parou no ar (limite da arena ou parede). Cai na vertical ate o chao e so
## entao fica atordoado. Um ressalto no caminho tambem serve de chao (fica tonto em cima dele).
func _queda_step() -> void:
	var alvo := chao - 8.0
	var next := Vector2(position.x, minf(position.y + _vel.y, alvo))
	var r := Rect2(roundf(next.x) - 16.0, roundf(next.y) - 10.0, 32.0, 18.0)
	if Solids.hits(Solids.snapshot(get_tree()), r, _boxes()):
		_ficar_tonto_duelo(false)
		return
	position = next
	_merg_t += 1.0
	if position.y >= alvo:
		_ficar_tonto_duelo()


## Fim do mergulho no duelo: tonto (DUELO_TONTO quadros), com poeira e pancada.
## no_piso: encosta o centro em chao - 8 (o normal); false fica onde esta (em cima de um ressalto).
func _ficar_tonto_duelo(no_piso := true) -> void:
	if no_piso:
		position.y = chao - 8.0
	state = "atordoado"
	_timer = DUELO_TONTO
	hits_in_stun = 0
	Particulas.emit(get_tree(), "pouso", Vector2(position.x, position.y + 7.0), 6)
	Game.audio.play_sfx("thud")


## A pose de mergulho desce abaixo da caixa de colisao (o bico vai ate ~centro + 9 na arte
## nova, + 15 na antiga): sem isto o bico entrava ~7 px num ressalto antes da caixa bater.
## O chao fica de fora (la quem acerta e o ajuste do desenho em _draw).
func _bico_bate(snap: Array, next: Vector2) -> bool:
	var ponta := _ponta_quadro(_quadro_mergulho())
	if not ponta.has_area():
		return false
	var x0 := roundf(next.x) + (ponta.position.x if dir > 0 else -ponta.end.x)
	var y0 := roundf(next.y) + ponta.position.y
	var y1 := minf(y0 + ponta.size.y, chao)
	if y1 <= y0:
		return false
	return Solids.hits(snap, Rect2(x0, y0, ponta.size.x, y1 - y0), _boxes())


## Quadro da arte no mergulho. Descida rasa: o corpo da investida combina mais com a direcao.
## Senao a entrada (0..7: a asa fecha e o corpo inclina) toca uma vez e o laco (8..15: asa
## colada tremendo, linhas de vento) repete. Arte antiga (80 quadros): 0..11 e laco de 12..15.
func _quadro_mergulho() -> int:
	if absf(_vel.y) < absf(_vel.x) * 0.45:
		return B_INVESTIDA + int(_anim / 1.5) % 16
	var k := int(_merg_t / 1.5)
	var entrada := 8 if _n_quadros() >= QUADROS else 12
	if k >= entrada:
		k = entrada + (k - entrada) % (16 - entrada)
	return B_MERGULHO + k


func _charge_step() -> void:
	var snap := Solids.snapshot(get_tree())
	var next := position + _vel
	var r := Rect2(roundf(next.x) - 18.0, roundf(next.y) - 14.0, 36.0, 22.0)
	var na_parede := next.x < limite_esq + MARGEM_PAREDE or next.x > limite_dir - MARGEM_PAREDE
	if na_parede or Solids.hits(snap, r):
		# bateu na parede da torre (ou numa caixa no caminho): atordoado no chao
		if na_parede:
			position.x = limite_esq + MARGEM_PAREDE if _vel.x < 0.0 else limite_dir - MARGEM_PAREDE
		position.y = chao - 8.0
		state = "atordoado"
		_timer = _stun_time()
		hits_in_stun = 0
		# pedrinhas da parede e poeira no chao. O no Particulas (z_index -440) desenha NA FRENTE
		# das Entidades e dos portoes, entao a poeira so sai atras do corpo caido, a 34 px do
		# centro (a cauda vai ate ~24 px) e empurrada para longe dele
		Particulas.emit(get_tree(), "pedrinha", Vector2(position.x + dir * 24.0, chao - 2.0), 12,
			Vector2(dir * 1.6, 0.0))
		Particulas.emit(get_tree(), "pouso", Vector2(position.x - dir * 34.0, chao - 1.0), 4,
			Vector2(-dir * 1.0, 0.0))
		if golpes() > 0:  # ferido, a pancada arranca mais penas
			Particulas.emit(get_tree(), "pena", position + Vector2(0, -10), 2 + floori(golpes() / 2.0))
		Game.audio.play_sfx("thud")
		Game.audio.play_sfx("crack")
		return
	position = next


## Duelo vencido: ele sobe, desafia o pato, deixa cair a chave dourada e voa para o topo.
func _fugir() -> void:
	hp = 0
	Game.partida.boss_hp = 0
	Game.partida.clear_boss()
	Game.audio.play_sfx("screech")
	Particulas.emit(get_tree(), "pena", position + Vector2(0, -8), 14)
	state = "fuga"
	_timer = roundi(Game.legendas.legendar(Array(falas_fim), FALA_SEG) * 60.0)
	_hurt_until = -1


func _fuga_step() -> void:
	var meio := Vector2((limite_esq + limite_dir) * 0.5, altura_voo)
	if _timer > 0:
		position = position.move_toward(meio, 2.0)
		var p := _player()
		if p != null:
			dir = 1 if p.position.x >= position.x else -1
		return
	if not _chave_solta:
		_chave_solta = true
		var chave := ChaveReiScene.instantiate()
		chave.position = position + Vector2(0, 12)
		chave.chao = chao
		get_parent().add_child(chave)
		Game.audio.play_sfx("swoop")
	# voa para o alto (rumo ao topo da torre) e some
	dir = 1
	position += Vector2(1.2, -3.5)
	if position.y < -80.0 or position.y < Game.sala.cam_pos.y - 80.0:
		queue_free()


func _take_off() -> void:
	state = "subida"
	dives_left = _dives()
	hits_in_stun = 0


func _start_transition() -> void:
	stage = 2
	state = "transicao"
	_timer = TRANSITION_TIME
	hits_in_stun = 0
	Game.audio.play_sfx("screech")
	# deixa cair um coracao no meio da arena (um so: se o de antes ainda esta la, nao solta outro)
	if _coracao_no_chao():
		return
	var heart := VidaScene.instantiate()
	heart.position = Vector2((limite_esq + limite_dir) * 0.5, chao)
	get_parent().add_child(heart)
	_coracao = heart


func _coracao_no_chao() -> bool:
	return is_instance_valid(_coracao) and not _coracao.is_queued_for_deletion()


## As caixas nao interrompem o mergulho (passa por cima delas).
func _boxes() -> Array:
	return get_tree().get_nodes_in_group("caixa")


# ------------------------------------------------------------------- desenho
## Tamanho do quadro (quadrado) e numero de linhas da tira gravada: 5 linhas de 48 na arte
## nova; a reserva de 32x32 tinha 1 linha so.
static func _quadro_arte() -> Vector3:
	var t := Sprites.art(ARTE)
	if t == null:
		return Vector3(QUADRO, QUADRO, 1)
	var h := t.get_height()
	var linhas := LINHAS_DANO if h % LINHAS_DANO == 0 and h / LINHAS_DANO >= QUADRO else 1
	var lado := h / float(linhas)
	return Vector3(lado, lado, linhas)


## Quadros por linha da tira gravada.
static func _n_quadros() -> int:
	var t := Sprites.art(ARTE)
	if t == null:
		return QUADROS
	return maxi(1, roundi(t.get_width() / _quadro_arte().x))


## O bloco de 16 quadros que comeca em 'b' existe na tira gravada.
static func _tem_bloco(b: int) -> bool:
	return b + 16 <= _n_quadros()


static func _pivo() -> Vector2:
	return PIVO if _quadro_arte().x >= QUADRO else PIVO_32


## Quadro da arte para o estado atual. Nada de tinta (modulate): o clarao do grito e a furia
## da etapa 2 sao blocos pintados com a paleta trocada (B_GRITO_CLARAO, B_FURIA, B_VOO_FURIA).
func _quadro() -> int:
	var voo := int(_anim / (1.5 + golpes() * 0.08)) % 16  # ferido bate as asas mais devagar
	match state:
		"mergulho", "queda":
			return _quadro_mergulho()
		"investida":
			return B_INVESTIDA + int(_anim / 1.5) % 16
		"atordoado", "caindo":
			return B_ATORDOADO + int(_anim / 2.0) % 16
		"aviso":
			# grito; pisca claro a cada 3 quadros (o mesmo quadro do grito com a paleta do clarao)
			var g := B_GRITO + int(_anim) % 16
			if int(_anim / 3.0) % 2 == 0 and _tem_bloco(B_GRITO_CLARAO):
				g += B_GRITO_CLARAO - B_GRITO
			return g
		"carga_aviso":
			# pairando baixo e raspando as garras no chao (arte antiga: o bloco do grito)
			return (B_RASPAR if _tem_bloco(B_RASPAR) else B_GRITO) + int(_anim) % 16
		"transicao":
			return (B_FURIA if _tem_bloco(B_FURIA) else B_GRITO) + int(_anim / 1.5) % 16
		"fala":
			return (B_FALA if _tem_bloco(B_FALA) else B_VOO) + int(_anim / 2.0) % 16
		"fuga":
			# com a chave nas garras enquanto fala; depois de solta-la, so o voo
			if not _chave_solta and _tem_bloco(B_FUGA):
				return B_FUGA + int(_anim / 1.5) % 16
			return B_VOO + int(_anim / 1.5) % 16
	# voo, subida, preparar, espera: na etapa 2 pulsa vermelho (1 de cada 4 janelas de 6 quadros)
	if stage == 2 and int(_anim / 6.0) % 4 == 0 and _tem_bloco(B_VOO_FURIA):
		return B_VOO_FURIA + voo
	return B_VOO + voo


func _draw() -> void:
	# piscando depois do golpe (some 2 de cada 4 quadros: nada de cor fora da paleta)
	if is_hurt() and int(_anim / 2.0) % 2 == 0:
		return
	var f := float(dir)
	var q := _quadro()
	var pivo := _pivo()
	var tremor := position.round() - position  # desenho preso a grade de pixels
	if state == "carga_aviso":
		tremor.x += 1.0 if int(_anim / 2.0) % 2 == 0 else -1.0
	elif state == "atordoado" or state == "caindo":
		tremor.y += _ajuste_atordoado()  # caido: a ultima linha da arte encosta no chao
	elif state == "mergulho" or state == "queda":
		# o mergulho para com o centro em chao - 8 (a colisao nao muda), mas a pose em diagonal
		# desce ate o bico bem abaixo disso: perto do chao so o desenho sobe, para o bico
		# encostar no piso sem atravessar
		tremor.y += minf(0.0, chao - (roundf(position.y) - pivo.y + _fundo_quadro(q) + 1.0))
	var t := Sprites.art(ARTE)
	if t == null:
		return
	var qa := _quadro_arte()
	var linha := mini(nivel_dano(), int(qa.z) - 1)
	draw_set_transform(tremor, 0.0, Vector2(-1, 1) if f < 0.0 else Vector2.ONE)
	draw_texture_rect_region(t, Rect2(-pivo, Vector2(qa.x, qa.y)),
		Rect2(posmod(q, _n_quadros()) * qa.x, linha * qa.y, qa.x, qa.y))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## Linha opaca mais baixa de cada quadro da 1a linha do chefe_gaviao.png (-1 = quadro vazio).
## Lida uma vez da propria arte (vale mesmo se o PNG for refeito).
static var _fundos := PackedInt32Array()


static func _fundo_quadro(q: int) -> int:
	if _fundos.is_empty():
		_fundos.resize(_n_quadros())
		_fundos.fill(-1)
		var t := Sprites.art(ARTE)
		var img := t.get_image() if t != null else null
		if img != null:
			if img.is_compressed():
				img.decompress()
			var qa := _quadro_arte()
			var fw := int(qa.x)
			for k in _n_quadros():
				for y in range(int(qa.y) - 1, -1, -1):
					var achou := false
					for x in fw:
						if img.get_pixel(k * fw + x, y).a > 0.5:
							achou = true
							break
					if achou:
						_fundos[k] = y
						break
	return _fundos[posmod(q, _fundos.size())]


## Retangulo (relativo ao centro, sem espelhar) da parte opaca de cada quadro da 1a linha que
## fica abaixo da caixa de colisao do mergulho (centro + 8): o bico da pose em diagonal.
## Rect2() = nada passa da caixa. Lido uma vez da propria arte.
static var _pontas := {}


static func _ponta_quadro(q: int) -> Rect2:
	q = posmod(q, _n_quadros())
	if _pontas.has(q):
		return _pontas[q]
	var r := Rect2()
	var t := Sprites.art(ARTE)
	var img := t.get_image() if t != null else null
	if img != null:
		if img.is_compressed():
			img.decompress()
		var qa := _quadro_arte()
		var pv := _pivo()
		var fw := int(qa.x)
		var y0 := int(pv.y) + 8
		var x_min := fw
		var x_max := -1
		var y_max := -1
		for y in range(maxi(y0, 0), int(qa.y)):
			for x in fw:
				if img.get_pixel(q * fw + x, y).a > 0.5:
					x_min = mini(x_min, x)
					x_max = maxi(x_max, x)
					y_max = y
		if y_max >= 0:
			r = Rect2(x_min - pv.x, y0 - pv.y, x_max + 1 - x_min, y_max + 1 - y0)
	_pontas[q] = r
	return r


## Atordoado o corpo fica em chao - 8 (a colisao nao muda). Desloca so o desenho para que a
## linha opaca mais baixa dos quadros de atordoado (64..79) termine exatamente no chao, em vez
## de entrar no piso.
static var _ajuste_chao := INF


static func _ajuste_atordoado() -> float:
	if _ajuste_chao == INF:
		_ajuste_chao = 0.0
		var fundo := -1
		for q in range(B_ATORDOADO, B_ATORDOADO + 16):
			fundo = maxi(fundo, _fundo_quadro(q))
		if fundo >= 0:
			# linha y do quadro ocupa [chao - 8 - pivo.y + y, +1): termina no chao com
			# y = pivo.y + 7
			_ajuste_chao = _pivo().y + 7.0 - fundo
	return _ajuste_chao
