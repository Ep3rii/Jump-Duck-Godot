class_name Player
extends Node2D
## obj_player do GameMaker. A logica de movimento e colisao foi portada passo a passo
## (60 passos por segundo = _physics_process) para manter exatamente a mesma sensacao:
## gravidade 0.25, pulo duplo, buffer de pulo, dano por queda longa etc. O pulo foi baixado de
## -4 (o pe subia 34 px) para -3,75 (30 px; duplo 60 px) no pedido 2026-11-28d; alcances
## medidos em tools/fases/alcance_pulo.py (porte desta fisica).
##
## Este no e a borda com o autoload Game e a arvore: monta os modulos de
## scripts/jogador/player/, injeta em cada um so o que ele usa e chama um por quadro. O estado
## fisico fica em CorpoPato. Quem esta de fora usa o modulo direto (p.corpo.player_state,
## p.dano.tomar_dano(x), p.caminhada.conduzir(x)); aqui ficam so a interface que o pato divide
## com outros objetos (get_mask, carry_by, luzes, sombra_largura).

const Solids := preload("res://scripts/nucleo/solids.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")
const CameraJogo := preload("res://scripts/nucleo/camera.gd")

var corpo: CorpoPato
var entrada := EntradaPato.new()
var colisao: ColisaoPato
var movimento: MovimentoPato
var arte: ArtePato
var carga: CargaPato
var nado: NadoPato
var andar_pular: AndarPularPato
var dano: DanoPato
var caminhada: CaminhadaPato
var olhar: OlharPato
var toques: ToquesPato
var passos: PassosPato
var desencrave: DesencravePato


func _init() -> void:
	corpo = CorpoPato.new(self)
	colisao = ColisaoPato.new(corpo)
	movimento = MovimentoPato.new(corpo, colisao)
	arte = ArtePato.new(corpo)
	var tocar_som := Game.audio.play_sfx
	carga = CargaPato.new(corpo, colisao, arte, entrada, _listar_grupo, tocar_som, _levantar_caixa)
	nado = NadoPato.new(corpo, colisao, movimento, entrada, carga, Game.partida)
	dano = DanoPato.new(corpo, colisao, movimento, carga, arte)
	dano.ligar(Game.estado, Game.partida, Game.sala, tocar_som, nado.boiar_machucado, set_visible)
	nado.ligar(_listar_grupo, tocar_som, _emitir_particulas, dano.reaparecer, dano.tomar_dano)
	andar_pular = AndarPularPato.new(corpo, colisao, movimento, entrada, arte)
	andar_pular.ligar(nado, carga, _vento_em, _na_lama, tocar_som, _emitir_particulas, dano.tomar_dano)
	caminhada = CaminhadaPato.new(corpo, colisao, movimento, arte, carga)
	caminhada.ligar(Game.partida, Game.sala, CameraJogo.view_size().x, Game.finish_level)
	olhar = OlharPato.new(entrada, Game.sala, _listar_grupo)
	toques = ToquesPato.new(corpo, colisao, dano, caminhada)
	toques.ligar(Game.estado, _listar_grupo, _coletar, Game.finish_level)
	desencrave = DesencravePato.new(corpo, colisao, dano.reaparecer)
	passos = PassosPato.new(corpo, colisao, Game.audio.passos.passo, Game.audio.passos.pouso)


func _ready() -> void:
	add_to_group("player")
	add_to_group("weight")  # pressiona placas
	add_to_group("sombra")  # sombras.gd
	add_to_group("luz")  # luz.gd: o pato nunca some no escuro
	dano.inicio = position
	corpo.invulnerability_timer = Game.partida.invulnerability_remaining
	add_child(arte.sprite)
	arte.sprite.play(arte.anim)
	arte.vestir_chapeu(Chapeus.dados(Game.progresso.chapeu_vestido()))


func _physics_process(_delta: float) -> void:
	if Game.estado.game_state != "playing":
		return
	colisao.solidos = Solids.snapshot(get_tree())
	dano.contar_invulnerabilidade()
	colisao.contar_quadro()
	caminhada.soltar_camera_fora_da_entrada()
	if _passo_andando_sozinho():
		passos.verificar(true)
		return
	if corpo.player_state != "dead":
		desencrave.verificar()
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
	passos.verificar(corpo.player_state == "alive" and corpo.move != 0)
	Game.audio.agua.abafar(corpo.swim == "dive")
	_atualizar_desenho()


## Depois de todos os passos de fisica do quadro: em cima de uma plataforma, o pato e desenhado com a
## mesma fracao de pixel que ela.
func _process(_delta: float) -> void:
	arte.sprite.position = desvio_do_desenho()


## Contrato de PassageirosPlataforma.
func desvio_do_desenho() -> Vector2:
	if corpo.player_state == "dead" or corpo.swim != "none":
		return Vector2.ZERO
	return PassageirosPlataforma.desvio_do_apoio(get_tree(), get_mask())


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
	var pode_olhar := proxima == "idle" and corpo.swim == "none" \
		and corpo.spdv == 0.0 and no_chao
	var direcao := olhar.direcao_pedida(pode_olhar)
	olhar.atualizar(direcao)
	arte.mostrar_vivo(proxima, direcao)


func _listar_grupo(grupo: StringName) -> Array[Node]:
	return get_tree().get_nodes_in_group(grupo)


func _emitir_particulas(tipo: String, onde: Vector2, quantidade: int) -> void:
	Particulas.emit(get_tree(), tipo, onde, quantidade)


func _vento_em(mascara: Rect2) -> Vector2:
	return AreaVento.total(get_tree(), mascara)


func _na_lama(mascara: Rect2) -> bool:
	return LamaFunda.em(get_tree(), mascara)


func _coletar(item: Node) -> void:
	item.collect(self)


func _levantar_caixa(caixa: Caixa) -> void:
	caixa.pick_up(self)
