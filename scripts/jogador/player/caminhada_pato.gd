class_name CaminhadaPato
extends RefCounted
## O pato andando sozinho, sem controle do jogador:
## - "chegando": comeco da fase (level.gd), entra pela borda da tela ate o ponto inicial;
## - "auto": cenas (porta grande, portao, Rei passando) o levam a pe ate um x;
## - "saindo": fim da fase (saida.gd, placa com seta), anda ate sair da tela e a fase termina.

const SAIDA_VEL := 1.25
const SAIDA_ESPERA := 30  # quadros com o pato ja fora da tela antes da tela de fase concluida
const SAIDA_MAX := 300  # seguranca: conclui de qualquer jeito depois de 5 s andando
const SAIDA_FORA := 12.0  # px alem da borda da tela para contar como "saiu"
const SAIDA_MIN := 120  # a saida dura pelo menos 2 s (placa perto da borda: espera mais)
## Distancia (px) do destino em que a caminhada "auto" conta como chegada.
const AUTO_CHEGOU := 0.5

## X que a camera usa no lugar do pato (camera.gd): na entrada andando ela ja fica no
## enquadramento do ponto inicial e o pato entra pela borda. NAN = segue o pato.
var camera_x_fixa: float = NAN

var _chegada_x := 0.0
var _auto_x := 0.0
var _auto_espera := 0
var _saida_dir := 1  # sentido da seta da placa (saida.gd) no estado "saindo"
var _saida_fora := 0  # quadros desde que o pato saiu da tela (estado "saindo")

var _corpo: CorpoPato
var _colisao: ColisaoPato
var _movimento: MovimentoPato
var _arte: ArtePato
var _carga: CargaPato
var _partida: Partida
var _sala: SalaAtual
var _largura_da_vista: float
var _concluir_fase: Callable  # () -> void: Game.finish_level


func _init(corpo: CorpoPato, colisao: ColisaoPato, movimento: MovimentoPato, arte: ArtePato,
		carga: CargaPato) -> void:
	_corpo = corpo
	_colisao = colisao
	_movimento = movimento
	_arte = arte
	_carga = carga


## largura_da_vista: largura (px) que a camera mostra, ja na entrada (antes da camera existir).
func ligar(partida: Partida, sala: SalaAtual, largura_da_vista: float,
		concluir_fase: Callable) -> void:
	_partida = partida
	_sala = sala
	_largura_da_vista = largura_da_vista
	_concluir_fase = concluir_fase


## Comeco da fase: a camera ja fica no enquadramento do ponto inicial e o pato entra andando
## pela borda da tela (lado -1 = esquerda, 1 = direita) ate ele, sem colisao e na altura do
## ponto inicial (o trecho da borda ate ali deve ser chao plano). O relogio so comeca quando
## ele chega; ai volta a obedecer.
func entrar_andando(lado: int) -> void:
	var x := _corpo.posicao.x
	_chegada_x = x
	camera_x_fixa = x
	var vw := _largura_da_vista
	var cam := clampf(x + 2.0 - vw * 0.5, 0.0, maxf(0.0, float(_sala.room_width) - vw))
	var x0 := cam - SAIDA_FORA if lado < 0 else cam + vw + SAIDA_FORA
	if (lado < 0 and x0 >= x) or (lado > 0 and x0 <= x):
		camera_x_fixa = NAN
		return
	_corpo.posicao.x = x0
	_corpo.xscale = -lado  # (fora da sala, sem parede para afastar: nada de virar)
	_corpo.player_state = "chegando"
	_corpo.state_timer = 0
	_corpo.spdh = 0.0
	_corpo.spdv = 0.0


## Onde o pato fica parado no comeco da fase (durante a entrada andando, o ponto inicial para
## onde ele vai; parallax.gd mede dali o comeco da paisagem que muda).
func ponto_inicial() -> Vector2:
	if _corpo.player_state == "chegando":
		return Vector2(_chegada_x, _corpo.posicao.y)
	return _corpo.posicao


## Saiu da entrada andando por fora (testes reposicionam o pato): solta camera e relogio.
func soltar_camera_fora_da_entrada() -> void:
	if _corpo.player_state == "chegando" or is_nan(camera_x_fixa):
		return
	camera_x_fixa = NAN
	if _corpo.player_state != "saindo":
		_partida.saindo = false


func passo_chegando() -> void:
	_partida.saindo = true  # relogio parado (Game.begin_level zera a flag depois do _ready da fase)
	_mostrar_andando()
	var dx := _chegada_x - _corpo.posicao.x
	if absf(dx) <= SAIDA_VEL:
		_corpo.posicao.x = _chegada_x
		_corpo.player_state = "alive"
		camera_x_fixa = NAN
		_partida.saindo = false
		_arte.set_anim("idle")
		return
	_corpo.posicao.x += signf(dx) * SAIDA_VEL
	_arte.set_anim(_arte.anim_andando())


## Tira o controle e leva o pato a pe ate x (a porta grande do topo, a entrada da fase).
## Chegando, volta a obedecer. Chamar de novo troca o destino.
func conduzir(x: float, espera: int = 0) -> void:
	if _corpo.player_state != "alive" and _corpo.player_state != "auto":
		return
	_corpo.player_state = "auto"
	_auto_x = x
	_auto_espera = espera
	_corpo.spdh = 0.0
	_corpo.climbing = false
	_sala.camera_olhar = 0.0
	_carga.soltar()


func passo_auto() -> void:
	_arte.mostrar_inteiro()
	_assentar_ou_cair()
	_movimento.move_y()
	if _auto_espera > 0:
		_auto_espera -= 1
		_arte.set_anim("idle")
		return
	var dx: float = _auto_x - _corpo.posicao.x
	if absf(dx) <= AUTO_CHEGOU:
		_arte.set_anim("idle")
		_corpo.player_state = "alive"
		return
	_corpo.spdh = signf(dx) * minf(SAIDA_VEL, absf(dx))
	_virar_andando(int(signf(dx)))
	_andar_pelo_chao()
	if _corpo.spdh == 0.0:
		_auto_x = _corpo.posicao.x  # bateu em algo: para ali
	_arte.set_anim("run" if _corpo.spdv == 0.0 else "fall")


## Encostou na placa de saida: comeca a andar sozinho no sentido da seta.
func comecar_saida(sentido: int) -> void:
	_saida_dir = sentido
	_saida_fora = 0
	_corpo.player_state = "saindo"
	_corpo.state_timer = 0
	_partida.saindo = true
	_sala.camera_olhar = 0.0
	_corpo.climbing = false
	_corpo.spdh = 0.0
	_carga.soltar()


## Anda sozinho no sentido da seta ate sair da tela (a camera fica no limite da sala) e
## conclui a fase. Degrau pequeno sobe andando; parede (a borda da sala) ele atravessa; fora
## da sala nao cai mais.
func passo_saindo() -> void:
	_arte.limpar_efeitos()
	_arte.mostrar_inteiro()
	_corpo.state_timer += 1
	var x := _corpo.posicao.x
	var dentro := x > 0.0 and x < float(_sala.room_width)
	if dentro:
		_assentar_ou_cair()
		_movimento.move_y()
	else:
		_corpo.spdv = 0.0
	_virar_andando(_saida_dir)
	_corpo.spdh = _saida_dir * SAIDA_VEL
	_andar_para_fora(dentro)
	_arte.set_anim(_arte.anim_andando() if _corpo.spdv == 0.0 else "fall")
	if _fora_da_tela():
		_saida_fora += 1
	var timer := _corpo.state_timer
	if (_saida_fora >= SAIDA_ESPERA and timer >= SAIDA_MIN) or timer >= SAIDA_MAX:
		_concluir_fase.call()


func _mostrar_andando() -> void:
	_arte.limpar_efeitos()
	_arte.mostrar_inteiro()
	_arte.virar_sprite()


func _assentar_ou_cair() -> void:
	if not _colisao.no_chao():
		_corpo.cair_um_quadro()
	elif _corpo.spdv > 0.0:
		_corpo.spdv = 0.0


func _virar_andando(sentido: int) -> void:
	_colisao.virar(sentido)
	_arte.virar_sprite()


func _andar_pelo_chao() -> void:
	_movimento.move_x()
	_movimento.desce_degrau(true)
	_colisao.atualiza_camada_fino()


## Na sala anda com colisao (parede da borda: atravessa); fora dela so segue em frente.
func _andar_para_fora(dentro: bool) -> void:
	var passo_x := _saida_dir * SAIDA_VEL
	if not dentro:
		_corpo.posicao.x += passo_x
		return
	var x0 := _corpo.posicao.x
	_andar_pelo_chao()
	if _corpo.posicao.x == x0:
		_corpo.posicao.x += passo_x  # bateu (parede da borda): atravessa


func _fora_da_tela() -> bool:
	var cam: Vector2 = _sala.cam_pos
	var vw: float = _sala.view_size.x
	var x := _corpo.posicao.x
	if _saida_dir > 0:
		return x > cam.x + vw + SAIDA_FORA
	return x < cam.x - SAIDA_FORA
