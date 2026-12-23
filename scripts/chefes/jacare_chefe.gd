extends Enemy
## Mini-chefe jacare gigante (Fase 3). Vive na agua da arena (agua.tscn), entre os troncos
## boiando (tronco_boiando.gd, grupo "tronco_boiando"). Encostar nele pelos lados/de baixo
## machuca, menos preso e ferido. Derrotado ele NAO some: desmaia e boia como plataforma de mao
## unica (get_rect no grupo "solid" so enquanto o pe do pato esta acima do dorso); a arena
## libera a saida pelo sinal defeated, como antes.
##
## Este no e a borda com o autoload Game e a arvore: monta os modulos de
## scripts/chefes/jacare_chefe/, injeta em cada um so o que ele usa e chama o ciclo por quadro.
## O ciclo esta em CicloJacare, o nado e o salto em NadoJacare, a mordida presa no tronco em
## MordidaJacare, a rabada e a onda em RabadaJacare, o mergulho e a investida em InvestidaJacare,
## o pisao em VidaJacare, o desmaio em DesmaioJacare e a arte em DesenhoJacare e
## BolhasJacare. Quem esta de fora usa o modulo direto (j.corpo.state, j.ciclo.force_state(...),
## j.mordida.tronco); aqui ficam so os contratos com outros objetos: os do Enemy (get_mask,
## harmful, hit, defeat, sombra_largura), o de plataforma (get_rect) e os da arena
## (comecar_luta, reiniciar_luta).

## Tremor da camera (desliga em OPCOES > JOGO) quando ele leva golpe e quando crava a boca ou
## bate num tronco, que sao os momentos do som "stomp" dos modulos.
const TREMOR_PX := 2.0
const TREMOR_QUADROS := 12
const SOM_DE_PANCADA := "stomp"

var corpo: CorpoJacare
var nado: NadoJacare
var mordida: MordidaJacare
var vida: VidaJacare
var desmaio: DesmaioJacare
var rabada: RabadaJacare
var investida: InvestidaJacare
var ciclo: CicloJacare
var desenho: DesenhoJacare
var bolhas: BolhasJacare


func _enemy_ready() -> void:
	add_to_group("chefe")
	max_hp = 5
	hp = max_hp
	hurt_frames = VidaJacare.HURT_TIME
	effect_offset = Vector2(0, -10)
	particula_derrota = "respingo"
	particulas_qtd = 30
	_montar_modulos(_achar_agua())
	bolhas = BolhasJacare.new(corpo)
	add_child(bolhas)
	for camada in desenho.criar_camadas(DesenhoJacare.z_absoluto(self)):
		add_child(camada)
	if corpo.water != null:
		position.y = corpo.surface() + CorpoJacare.DEEP
	corpo.pos0 = position


func _physics_process(_delta: float) -> void:
	if Game.estado.game_state != "playing" or corpo.water == null:
		return
	# pisao vale em qualquer ataque com o corpo fora d'agua (pode_levar_golpe)
	stompable = vida.pode_levar_golpe()
	ciclo.passo()
	# no salto o chefe passa na frente do pato (Jogador -500) e da agua (-480), para o ataque ficar
	# legivel; nos outros estados volta para o z das Entidades (o pato fica na frente e a agua
	# cobre o que esta submerso)
	z_as_relative = corpo.state != "salto"
	z_index = DesenhoJacare.Z_SALTO if corpo.state == "salto" else 0
	bolhas.atualizar()
	desenho.atualizar_camadas()
	if derrotado:
		_atualiza_plataforma()
	queue_redraw()


func _draw() -> void:
	desenho.desenhar_corpo(self)


func sombra_largura() -> float:
	return 0.0


# ---------------------------------------------------------------- contrato Enemy
func get_mask() -> Rect2:
	return corpo.mascara()


func stomp_line_y() -> float:
	return position.y - 11.0


func harmful() -> bool:
	return hp > 0 and not is_hurt() and corpo.carencia <= 0 \
		and not (corpo.state in ["preso", "tonto", "ferido", "espera", "desmaio", "desmaiado"])


func hit(damage: int = 1) -> void:
	if not vida.pode_levar_golpe() or is_hurt():
		return
	var estava := corpo.state
	super(damage)
	Game.sala.tremor.comecar(TREMOR_PX, TREMOR_QUADROS)
	if hp > 0:
		vida.ferir(estava)


## Derrotado: nao some (nem chama o enemy.defeat(), que tiraria o no da arvore). Desmaia no
## lugar e fica boiando como plataforma; a arena recebe o sinal defeated e libera a saida.
func defeat() -> void:
	desmaio.desmaiar()
	derrotado = true
	stompable = false
	remove_from_group("enemy")  # o pato nao se machuca nem pisa mais nele
	remove_from_group("sombra")
	if _pisca != null and _pisca.is_valid():
		_pisca.kill()
	modulate.a = 1.0
	AlvosAcionados.avisar_ausentes(self, AlvosAcionados.acionar(self, alvos_ao_derrotar, true), "um no com set_active")
	Particulas.emit(get_tree(), particula_derrota, position + effect_offset, 12)
	defeated.emit()


## Som do passo do pato em cima dele desmaiado (contrato de PassosPato).
func som_do_chao() -> String:
	return "lama"


## Dorso do jacare desmaiado (plataforma de mao unica, ver _atualiza_plataforma).
func get_rect() -> Rect2:
	return desmaio.plataforma()


# ------------------------------------------------------------- contratos da arena
## Chamado pela arena quando os portoes terminam de fechar.
func comecar_luta(_arena: Node = null) -> void:
	ciclo.comecar_luta()


## Chamado pela arena quando o pato reaparece fora dela (checkpoint): tudo como no inicio.
func reiniciar_luta() -> void:
	if derrotado:
		return  # desmaiado fica boiando ate o fim da fase
	ciclo.reiniciar()
	_hurt_until = -1
	modulate.a = 1.0
	queue_redraw()


# ------------------------------------------------------------------- montagem
func _montar_modulos(agua: AguaFase) -> void:
	var tocar_som := _tocar_som_e_tremer
	corpo = CorpoJacare.new(self, agua)
	nado = NadoJacare.new(corpo, tocar_som)
	mordida = MordidaJacare.new(corpo, tocar_som, _emitir_particulas, _listar_troncos)
	vida = VidaJacare.new(corpo, mordida, Game.partida, tocar_som)
	desmaio = DesmaioJacare.new(corpo, mordida, Game.partida, tocar_som, _emitir_particulas)
	rabada = RabadaJacare.new(corpo, tocar_som, _emitir_particulas)
	investida = InvestidaJacare.new(corpo, mordida, tocar_som, _emitir_particulas)
	ciclo = CicloJacare.new(corpo, nado, mordida, vida, desmaio, rabada, investida)
	ciclo.ligar(Game.partida, tocar_som, _achar_pato)
	desenho = DesenhoJacare.new(corpo, mordida, rabada)


## O lago em que ele comeca (o no do grupo "agua" que contem a origem); null = sem lago.
func _achar_agua() -> AguaFase:
	for w: AguaFase in get_tree().get_nodes_in_group("agua"):
		if w.get_rect().has_point(position + Vector2(0, -2)):
			return w
	return null


## Mao unica: so e solido enquanto o pe do pato esta no dorso ou acima dele (DesmaioJacare).
func _atualiza_plataforma() -> void:
	var por_cima := desmaio.pato_por_cima(_achar_pato())
	if por_cima and not is_in_group("solid"):
		add_to_group("solid")
	elif not por_cima and is_in_group("solid"):
		remove_from_group("solid")


func _tocar_som_e_tremer(nome: String) -> void:
	Game.audio.play_sfx(nome)
	if nome == SOM_DE_PANCADA:
		Game.sala.tremor.comecar(TREMOR_PX, TREMOR_QUADROS)


func _achar_pato() -> Player:
	return get_tree().get_first_node_in_group("player") as Player


func _listar_troncos() -> Array:
	return get_tree().get_nodes_in_group("tronco_boiando")


func _emitir_particulas(tipo: String, pos: Vector2, qtd: int, direcao := Vector2.ZERO) -> void:
	Particulas.emit(get_tree(), tipo, pos, qtd, direcao)
