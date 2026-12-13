extends Node2D
## obj_player do GameMaker. A logica de movimento e colisao foi portada passo a passo
## (60 passos por segundo = _physics_process) para manter exatamente a mesma sensacao:
## gravidade 0.25, pulo duplo, buffer de pulo, dano por queda longa etc. O pulo foi baixado de
## -4 (o pe subia 34 px) para -3,75 (30 px; duplo 60 px) no pedido 2026-11-28d; alcances
## medidos em tools/fases/alcance_pulo.py (porte desta fisica).
##
## Este no e a borda com o autoload Game e a arvore: monta os modulos de
## scripts/jogador/player/, injeta em cada um so o que ele usa e chama um por quadro. O estado
## fisico fica em CorpoPato; os campos lidos de fora (cenas, inimigos, chefes, objetos, camera e
## testes) continuam aqui com os nomes de sempre (spdv, player_state, swim...).

const Solids := preload("res://scripts/nucleo/solids.gd")
const Vento := preload("res://scripts/objetos/vento.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")
const CameraJogo := preload("res://scripts/nucleo/camera.gd")

# Lidas de fora: o menu e as cutscenes montam o pato com estas tiras (PlayerScript.anims()).
const ART_ANIMS := ArtePato.ART_ANIMS
const EXTRA_ANIMS := ArtePato.EXTRA_ANIMS
const DIVE_ANIM := ArtePato.DIVE_ANIM
const APEX_SPEED := ArtePato.APEX_SPEED
const ART_ORIGIN := ArtePato.ART_ORIGIN
const AIR_MAX := CorpoPato.AIR_MAX

var corpo: CorpoPato
var entrada := EntradaPato.new()
var colisao: ColisaoPato
var movimento: MovimentoPato
var arte: ArtePato
var carga: CargaPato
var nado: NadoPato
var cipo: CipoPato
var andar_pular: AndarPularPato
var dano: DanoPato
var caminhada: CaminhadaPato
var olhar: OlharPato
var toques: ToquesPato

# --- campos do corpo com os nomes que cenas, inimigos e testes usam ---------------------------
var player_state: String:  # alive | hurt | dead | saindo (fim da fase) | auto | chegando
	get:
		return corpo.player_state
	set(valor):
		corpo.player_state = valor
var spdh: float:
	get:
		return corpo.spdh
	set(valor):
		corpo.spdh = valor
var spdv: float:
	get:
		return corpo.spdv
	set(valor):
		corpo.spdv = valor
var pulos: int:
	get:
		return corpo.pulos
	set(valor):
		corpo.pulos = valor
var fall_start_y: float:
	get:
		return corpo.fall_start_y
	set(valor):
		corpo.fall_start_y = valor
var invulnerability_timer: int:
	get:
		return corpo.invulnerability_timer
	set(valor):
		corpo.invulnerability_timer = valor
var xscale: int:  # 1 = olhando p/ direita, -1 = esquerda
	get:
		return corpo.xscale
	set(valor):
		corpo.xscale = valor
var carrying: Node2D:  # caixa acima da cabeca
	get:
		return corpo.carrying
	set(valor):
		corpo.carrying = valor
var climbing: bool:
	get:
		return corpo.climbing
	set(valor):
		corpo.climbing = valor
var swim: String:  # none | surface (boiando) | dive (mergulhado)
	get:
		return corpo.swim
	set(valor):
		corpo.swim = valor
var air: int:
	get:
		return corpo.air
	set(valor):
		corpo.air = valor
## X que a camera usa no lugar do pato na entrada andando (camera.gd). NAN = segue o pato.
var camera_x_fixa: float:
	get:
		return caminhada.camera_x_fixa
	set(valor):
		caminhada.camera_x_fixa = valor


func _init() -> void:
	corpo = CorpoPato.new(self)
	colisao = ColisaoPato.new(corpo)
	movimento = MovimentoPato.new(corpo, colisao)
	arte = ArtePato.new(corpo)
	var tocar_som := Game.audio.play_sfx
	carga = CargaPato.new(corpo, colisao, arte, entrada, _listar_grupo, tocar_som, _levantar_caixa)
	nado = NadoPato.new(corpo, colisao, movimento, entrada, carga, Game.partida)
	cipo = CipoPato.new(corpo, colisao, movimento, entrada, _listar_grupo, tocar_som)
	dano = DanoPato.new(corpo, colisao, movimento, carga, arte)
	dano.ligar(Game.estado, Game.partida, Game.sala, tocar_som, nado.boiar_machucado, queue_free)
	nado.ligar(_listar_grupo, tocar_som, _emitir_particulas, dano.reaparecer, dano.tomar_dano)
	andar_pular = AndarPularPato.new(corpo, colisao, movimento, entrada, arte)
	andar_pular.ligar(nado, cipo, carga, _vento_em, tocar_som, _emitir_particulas, dano.tomar_dano)
	caminhada = CaminhadaPato.new(corpo, colisao, movimento, arte, carga)
	caminhada.ligar(Game.partida, Game.sala, CameraJogo.view_size().x, Game.finish_level)
	olhar = OlharPato.new(entrada, Game.sala, _listar_grupo)
	toques = ToquesPato.new(corpo, colisao, dano, caminhada)
	toques.ligar(Game.estado, _listar_grupo, _coletar, Game.finish_level)


func _ready() -> void:
	add_to_group("player")
	add_to_group("weight")  # pressiona placas
	add_to_group("sombra")  # sombras.gd
	add_to_group("luz")  # luz.gd: o pato nunca some no escuro
	dano.inicio = position
	corpo.invulnerability_timer = Game.partida.invulnerability_remaining
	add_child(arte.sprite)
	arte.sprite.play(arte.anim)


func _physics_process(_delta: float) -> void:
	if Game.estado.game_state != "playing":
		return
	colisao.solidos = Solids.snapshot(get_tree())
	dano.contar_invulnerabilidade()
	colisao.contar_quadro()
	caminhada.soltar_camera_fora_da_entrada()
	if _passo_andando_sozinho():
		return
	entrada.ler(Engine.get_physics_frames(), Game.estado.resume_frame)
	if corpo.player_state == "alive":
		andar_pular.passo()
	else:
		dano.passo_machucado()
	if is_queued_for_deletion():
		return
	nado.respirar()
	dano.conferir_fora_do_mapa()
	toques.verificar()
	_atualizar_desenho()


## ART_ANIMS mais as tiras novas que ja existem (menu e cenas montam o pato com isto).
static func anims() -> Dictionary:
	return ArtePato.anims()


## Sombra no chao (some quando o pato esta dentro d'agua).
func sombra_largura() -> float:
	return 0.0 if corpo.swim != "none" else 13.0


## Um clarao suave em volta do pato nas fases escuras (luz.gd).
func luzes() -> Array:
	return [[global_position + Vector2(0, -8), 28.0, Color(1.0, 1.0, 1.0), 0.85]]


## Mascara na posicao atual (placas, plataformas, caixas e inimigos usam).
func get_mask() -> Rect2:
	return colisao.mascara_atual()


## Levado por uma plataforma movel (plataforma.gd chama depois de se mover).
func carry_by(d: Vector2, platform: Node) -> void:
	movimento.levar_por(d, platform, Solids.snapshot(get_tree()))


## source_x: posicao x de quem causou o dano (para o recuo). NAN = sem recuo (queda etc.).
func take_damage(source_x: float = NAN) -> void:
	dano.tomar_dano(source_x)


## Volta ao ultimo checkpoint (ou ao inicio). Com lose_life, custa 1 vida (perigos, sair do mapa).
func respawn(lose_life: bool) -> void:
	dano.reaparecer(lose_life)


## Tira o controle e leva o pato a pe ate x (a porta grande do topo, a entrada da fase).
func conduzir(x: float, espera: int = 0) -> void:
	caminhada.conduzir(x, espera)


## Comeco da fase: entra andando pela borda da tela (lado -1/1) ate o ponto inicial (level.gd).
func entrar_andando(lado: int) -> void:
	caminhada.entrar_andando(lado)


## Onde o pato fica parado no comeco da fase (parallax.gd mede dali a paisagem que muda).
func ponto_inicial() -> Vector2:
	return caminhada.ponto_inicial()


## Fim da fase, entrada andando e cenas: o pato anda sozinho. Devolve se tratou o quadro.
func _passo_andando_sozinho() -> bool:
	match corpo.player_state:
		"saindo":
			caminhada.passo_saindo()
		"auto":
			caminhada.passo_auto()
			toques.verificar()
		"chegando":
			caminhada.passo_chegando()
		_:
			return false
	return true


func _atualizar_desenho() -> void:
	arte.virar_sprite()
	if corpo.player_state != "alive":
		olhar.zerar()
		arte.mostrar_machucado()
		return
	var no_chao := colisao.no_chao()
	var proxima := arte.escolher_animacao(no_chao)
	# parado no chao segurando CIMA ou BAIXO: olha (e, segurando um pouco, a camera vai junto)
	var pode_olhar := proxima == "idle" and corpo.swim == "none" and not corpo.climbing \
		and corpo.spdv == 0.0 and no_chao
	var direcao := olhar.direcao_pedida(pode_olhar)
	olhar.atualizar(direcao)
	arte.mostrar_vivo(proxima, direcao)


func _listar_grupo(grupo: StringName) -> Array[Node]:
	return get_tree().get_nodes_in_group(grupo)


func _emitir_particulas(tipo: String, onde: Vector2, quantidade: int) -> void:
	Particulas.emit(get_tree(), tipo, onde, quantidade)


func _vento_em(mascara: Rect2) -> Vector2:
	return Vento.total(get_tree(), mascara)


func _coletar(item: Node) -> void:
	item.collect(self)


func _levantar_caixa(caixa: Node2D) -> void:
	caixa.pick_up(self)
