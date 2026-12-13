class_name DanoPato
extends RefCounted
## Dano, invulnerabilidade, pisao nos inimigos, os estados "hurt"/"dead" e a volta ao
## checkpoint (perigos, sair do mapa, afogar).

const HURT_TIME := 30  # frames parado no estado "hurt"
const DEATH_TIME := 60  # frames da animacao de morte ate a tela de fim de jogo
const INVULN_TIME := 120  # frames de invulnerabilidade depois do dano
const HURT_HOP := -2.0  # pulinho ao levar dano
const KNOCKBACK_SPEED := 1.5  # recuo horizontal inicial ao levar dano
## O quique do pisao e esta fracao do pulo (19,5 px; tools/fases/alcance_pulo.py QUIQUE).
const QUIQUE_DO_PISAO := 0.8
## Margens (px) alem da sala que contam como "saiu do mapa" (buraco sem fundo).
const FORA_DO_MAPA_BAIXO := 96
const FORA_DO_MAPA_LADO := 64

## Ponto inicial da fase: onde reaparece sem checkpoint.
var inicio: Vector2 = Vector2.ZERO

var _corpo: CorpoPato
var _colisao: ColisaoPato
var _movimento: MovimentoPato
var _carga: CargaPato
var _arte: ArtePato
var _estado: EstadoJogo
var _partida: Partida
var _sala: SalaAtual
var _tocar_som: Callable  # (nome: String) -> void
var _boiar_machucado: Callable  # () -> bool: na agua, boia ate a superficie
var _mostrar_pato: Callable  # (visivel: bool) -> void: some no fim da morte e volta no checkpoint


func _init(corpo: CorpoPato, colisao: ColisaoPato, movimento: MovimentoPato,
		carga: CargaPato, arte: ArtePato) -> void:
	_corpo = corpo
	_colisao = colisao
	_movimento = movimento
	_carga = carga
	_arte = arte


func ligar(estado: EstadoJogo, partida: Partida, sala: SalaAtual, tocar_som: Callable,
		boiar_machucado: Callable, mostrar_pato: Callable) -> void:
	_estado = estado
	_partida = partida
	_sala = sala
	_tocar_som = tocar_som
	_boiar_machucado = boiar_machucado
	_mostrar_pato = mostrar_pato


## source_x: posicao x de quem causou o dano (para o recuo). NAN = sem recuo (queda etc.).
func tomar_dano(source_x: float = NAN) -> void:
	var c := _corpo
	if _estado.game_state != "playing" or c.player_state != "alive" or c.invulnerability_timer > 0:
		return
	if _partida.debug_invincible:
		return
	_partida.player_lives = maxi(0, _partida.player_lives - 1)
	c.state_timer = 0
	c.player_state = "dead" if _partida.player_lives == 0 else "hurt"
	c.knockback_dir = 0
	if not is_nan(source_x):
		c.knockback_dir = 1 if c.posicao.x >= source_x else -1
	c.spdv = HURT_HOP
	c.jump_buffer = 0
	c.fall_start_y = -1.0
	c.climbing = false
	_carga.soltar()
	if c.player_state == "hurt":
		c.invulnerability_timer = INVULN_TIME
		_partida.invulnerability_remaining = INVULN_TIME
		_tocar_som.call("hurt")
	else:
		_tocar_som.call("death")
	_arte.mostrar_dano()


## Um quadro a menos de invulnerabilidade (guardado na partida: sobrevive a troca de sala).
func contar_invulnerabilidade() -> void:
	if _corpo.invulnerability_timer <= 0:
		return
	_corpo.invulnerability_timer -= 1
	_partida.invulnerability_remaining = _corpo.invulnerability_timer


## Machucado ou morrendo: sem controle, mas com gravidade e recuo (antes congelava no ar, B2).
func passo_machucado() -> void:
	var c := _corpo
	c.state_timer += 1
	c.move = 0
	c.spdh = 0.0
	if c.player_state == "hurt":
		c.spdh = c.knockback_dir * KNOCKBACK_SPEED * maxf(0.0, 1.0 - float(c.state_timer) / HURT_TIME)
	_movimento.move_x()
	if not _boiar_machucado.call() and not _colisao.no_chao():
		c.cair_um_quadro()
	c.fall_start_y = -1.0
	_movimento.move_y()
	if c.player_state == "hurt" and c.state_timer >= HURT_TIME:
		c.player_state = "alive"
		c.state_timer = 0
		_arte.voltar_ao_parado()
	elif c.player_state == "dead" and c.state_timer >= DEATH_TIME:
		_estado.game_state = "gameover"
		_estado.ui_selection = 0
		_mostrar_pato.call(false)  # fica na fase, escondido: TENTAR DE NOVO o traz de volta


## Pisar (caindo, com o pe acima da linha de pisao) atinge o inimigo; encostar de outro jeito machuca.
func no_inimigo(inimigo: Node2D) -> void:
	var c := _corpo
	var bbox_bottom := roundf(c.posicao.y) - 1.0
	if inimigo.stompable and c.spdv > 0.0 and (bbox_bottom - c.spdv) < inimigo.stomp_line_y():
		inimigo.hit(1)
		c.spdv = CorpoPato.SPD_PULO * QUIQUE_DO_PISAO
		c.pulos = 1
		c.fall_start_y = -1.0
	elif inimigo.harmful():
		tomar_dano(inimigo.position.x)


## Rede de seguranca caso o jogador saia do mapa (buraco sem fundo): volta ao checkpoint.
func conferir_fora_do_mapa() -> void:
	if _corpo.player_state == "dead":
		return  # a animacao de morte pode terminar fora da tela; o gameover vem pelo state_timer
	var pos := _corpo.posicao
	if pos.y > _sala.room_height + FORA_DO_MAPA_BAIXO or pos.x < -FORA_DO_MAPA_LADO \
			or pos.x > _sala.room_width + FORA_DO_MAPA_LADO:
		reaparecer(true)


## Fim de jogo -> TENTAR DE NOVO (pedido 2026-12-13): vidas cheias e o pato vivo e visivel no
## ultimo checkpoint (ou no inicio), piscando, sem recarregar a fase (relogio e flores continuam).
func voltar_do_fim_de_jogo() -> void:
	_partida.player_lives = _partida.max_lives
	_estado.abrir("playing")
	_estado.atualizar_pausa()
	_corpo.player_state = "alive"
	_corpo.state_timer = 0
	_corpo.invulnerability_timer = INVULN_TIME
	reaparecer(false)
	_arte.voltar_ao_parado()
	_mostrar_pato.call(true)


## Volta ao ultimo checkpoint (ou ao inicio). Com perde_vida, custa 1 vida (perigos, sair do mapa).
func reaparecer(perde_vida: bool) -> void:
	var c := _corpo
	var destino: Vector2 = _partida.checkpoint_pos if _partida.has_checkpoint else inicio
	_carga.devolver_ao_inicio()
	c.climbing = false
	c.swim = "none"
	c.air = CorpoPato.AIR_MAX
	c.posicao = destino
	c.spdh = 0.0
	c.spdv = 0.0
	c.fall_start_y = -1.0
	c.jump_buffer = 0
	_colisao.esquecer_degraus()
	if perde_vida:
		tomar_dano()
	if c.player_state == "hurt":
		c.spdv = 0.0  # reaparece parado, sem o pulinho do dano
		c.knockback_dir = 0
