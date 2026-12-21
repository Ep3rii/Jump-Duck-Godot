extends Enemy
## Chefe gaviao (Rei Gaviao: luta final e duelo da Sala do Trono). Grande e gordo (48x48 px).
## Vive numa arena isolada (arena_chefe.gd, grade de ferro da torre) delimitada por limite_esq /
## limite_dir / chao. Encostar nele pelos lados/de baixo machuca, menos atordoado.
##
## Este no e a borda com o autoload Game e a arvore: monta os modulos de
## scripts/chefes/gaviao_chefe/, injeta em cada um so o que ele usa e chama o ciclo por quadro.
## O ciclo da luta esta em CicloGaviao, o pisao e as etapas em VidaGaviao, a caixa que atordoa
## em QuedaCaixaGaviao, as falas e o duelo em FalasGaviao e a arte em TiraGaviao/DesenhoGaviao.
## Quem esta de fora usa o modulo direto (g.corpo.state, g.ciclo.force_state(...),
## g.vida.nivel_dano()); aqui ficam so os contratos com outros objetos: os do Enemy (get_mask,
## harmful, hit, defeat, luzes, sombra_largura), os da arena (comecar_luta, reiniciar_luta) e
## o da caixa arremessada (acerto_de_caixa).

const Solids := preload("res://scripts/nucleo/solids.gd")
const HURT_TIME := 40
const DUELO_HP := 5
## Tremor da camera (desliga em OPCOES > JOGO) quando ele leva golpe e nas pancadas dele no chao
## ou na parede, que sao os momentos do som "thud".
const TREMOR_PX := 2.0
const TREMOR_QUADROS := 12
const SOM_DE_PANCADA := "thud"
## Estados em que encostar nele nao machuca (fora da luta, falas, fuga, caido ou na transicao).
const ESTADOS_SEM_DANO: Array[String] = ["espera", "entrada", "fala", "fuga", "caindo", "atordoado", "transicao"]
## Estados em que ele segue animado com a fase congelada pela caixa de texto (bate as asas).
const ESTADOS_ANIMADOS_NA_FALA: Array[String] = ["fala", "fuga"]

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

var corpo: CorpoGaviao
var ritmo: RitmoGaviao
var voo: VooGaviao
var mergulho: MergulhoGaviao
var investida: InvestidaGaviao
var vida: VidaGaviao
var queda_caixa: QuedaCaixaGaviao
var falas: FalasGaviao
var ciclo: CicloGaviao
var desenho: DesenhoGaviao


func _enemy_ready() -> void:
	add_to_group("chefe")
	add_to_group("luz")  # luz.gd: como o pato, o chefe nao escurece longe das tochas
	max_hp = DUELO_HP if duelo else VidaGaviao.STAGE_HP * 2
	hp = max_hp
	hurt_frames = HURT_TIME
	effect_offset = Vector2(0, -6)
	particula_derrota = "pena"
	particulas_qtd = 48
	# a caixa de texto congela a arvore; ele continua batendo as asas (_anima_na_fala)
	process_mode = Node.PROCESS_MODE_ALWAYS
	_montar_modulos()
	position = corpo.posicao_de_espera()


func _physics_process(_delta: float) -> void:
	if get_tree().paused:
		_anima_na_fala()
		return
	if Game.estado.game_state != "playing":
		return
	# pisao vale atordoado e nos ataques (1 por ataque), nunca pairando no alto (pode_levar_golpe)
	stompable = vida.pode_levar_golpe()
	ciclo.passo()
	queue_redraw()


func _draw() -> void:
	desenho.desenhar(self, is_hurt())


## Fase congelada: so as falas (Game.estado.dialogo_congelado) mantem as asas batendo; a pausa
## do menu congela tudo, como os outros inimigos.
func _anima_na_fala() -> void:
	if not Game.estado.dialogo_congelado or not corpo.state in ESTADOS_ANIMADOS_NA_FALA:
		return
	corpo.anim += 1.0
	queue_redraw()


func sombra_largura() -> float:
	return 38.0


## Clarao em volta do chefe nas fases escuras (luz.gd): o miolo (raio * 0.45 = 24 px) cobre o
## corpo 48x48 inteiro, entao ele fica com a cor da propria arte em qualquer ponto da arena,
## como o pato. Sem o 5o campo: nao conta como luz da parede.
func luzes() -> Array:
	return [[global_position, 54.0, Color(1.0, 1.0, 1.0), 0.85]]


# ---------------------------------------------------------------- contrato Enemy
func get_mask() -> Rect2:
	return corpo.mascara_em(position)


func stomp_line_y() -> float:
	return position.y - 9.0


func harmful() -> bool:
	# piscando depois do golpe nao machuca: o pisao que o faz levantar voo nao fere o pato logo depois
	return hp > 0 and not is_hurt() and not corpo.state in ESTADOS_SEM_DANO


func hit(damage: int = 1) -> void:
	if not vida.pode_levar_golpe() or is_hurt():
		return
	var estava := corpo.state
	super(damage)
	Game.sala.tremor.comecar(TREMOR_PX, TREMOR_QUADROS)
	if hp <= 0:
		return
	vida.apos_golpe(estava)


func defeat() -> void:
	if duelo:
		falas.fugir()
		_hurt_until = -1
		return
	Game.partida.boss_hp = 0
	Game.partida.clear_boss()
	Game.audio.play_sfx("complete")
	_defeat_sem_poof(_soltar_derrota())


# ------------------------------------------------- contratos da arena e da caixa
## A arena terminou de fechar (grade da entrada e da saida descidas): comeca a luta.
func comecar_luta(_arena: Node = null) -> void:
	ciclo.comecar_luta()


## O pato reapareceu fora da arena: tudo volta ao comeco (vida cheia, etapa 1, no lugar).
func reiniciar_luta() -> void:
	_hurt_until = -1
	ciclo.reiniciar()
	queue_redraw()


## Chamado pela caixa arremessada (caixa.gd) quando ela encosta no corpo: "atordoou", "quicou"
## ou "" (atravessa). Ver QuedaCaixaGaviao.
func acerto_de_caixa(caixa: Caixa) -> String:
	return queda_caixa.acerto_de_caixa(caixa)


# ------------------------------------------------------------------- montagem
func _montar_modulos() -> void:
	var tocar_som := _tocar_som_e_tremer
	corpo = CorpoGaviao.new(self, limite_esq, limite_dir, chao, altura_voo, duelo)
	ritmo = RitmoGaviao.new(corpo)
	voo = VooGaviao.new(corpo, ritmo)
	mergulho = MergulhoGaviao.new(corpo, ritmo, _solidos, _caixas, tocar_som, _emitir_particulas)
	investida = InvestidaGaviao.new(corpo, ritmo, _solidos, tocar_som, _emitir_particulas)
	vida = VidaGaviao.new(corpo, ritmo, Game.partida, tocar_som, _emitir_particulas, _adicionar_ao_pai)
	queda_caixa = QuedaCaixaGaviao.new(corpo, ritmo, _solidos, _caixas, tocar_som, _emitir_particulas)
	falas = FalasGaviao.new(corpo, falas_inicio, falas_fim, Game.legendas, Game.partida, Game.sala)
	falas.ligar(tocar_som, _emitir_particulas, _adicionar_ao_pai, queue_free)
	ciclo = CicloGaviao.new(corpo, ritmo, voo, mergulho, investida, vida)
	ciclo.ligar(queda_caixa, falas, Game.partida, tocar_som, _emitir_particulas, _achar_pato, _tem_arena)
	desenho = DesenhoGaviao.new(corpo, vida, mergulho, falas)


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


## Rodopio da derrota num no proprio (RodopioDerrotaGaviao), na camada do chefe.
func _soltar_derrota() -> Node:
	if get_parent() == null:
		return null
	var d := RodopioDerrotaGaviao.criar(Game.estado, chao, corpo.dir, position)
	if d == null:
		return null
	d.z_as_relative = z_as_relative
	d.z_index = z_index
	get_parent().add_child(d)
	return d


func _tocar_som_e_tremer(nome: String) -> void:
	Game.audio.play_sfx(nome)
	if nome == SOM_DE_PANCADA:
		Game.sala.tremor.comecar(TREMOR_PX, TREMOR_QUADROS)


func _achar_pato() -> Player:
	return get_tree().get_first_node_in_group("player") as Player


func _tem_arena() -> bool:
	return get_tree().get_first_node_in_group("arena_chefe") != null


func _solidos() -> Array:
	return Solids.snapshot(get_tree())


## As caixas nao interrompem o mergulho (passa por cima delas).
func _caixas() -> Array:
	return get_tree().get_nodes_in_group("caixa")


func _emitir_particulas(tipo: String, pos: Vector2, qtd: int, direcao: Vector2) -> void:
	Particulas.emit(get_tree(), tipo, pos, qtd, direcao)


func _adicionar_ao_pai(no: Node) -> void:
	get_parent().add_child(no)
