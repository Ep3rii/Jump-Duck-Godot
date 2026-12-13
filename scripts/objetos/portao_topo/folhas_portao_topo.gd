class_name FolhasPortaoTopo
extends RefCounted
## As folhas do portao do topo (portao_topo.gd): o estado, o quadro da arte e quando elas
## seguram o pato. Arte de 16 quadros de 48x64: 0-3 fechado com brilho (laco), 4-7
## destrancando, 8 fechado e destrancado, 9-15 as folhas abrindo para dentro.
##
## modo SAIDA (fase 9): fechado e solido; com a chave (ChavePortaoTopo) destranca, abre, a
## musica tensa volta ao normal e o pato atravessa andando sozinho ate o meio do vao.
## modo ENTRADA (fase 10): comeca aberto; so fecha (quadros 15 -> 8) depois da chegada (pato
## "alive") e com o pato fora do vao; se ele voltar e encostar nas folhas enquanto fecham, o
## portao abre de novo (nunca fecha com o pato dentro). Depois da chegada, uma trava fina do
## lado de fora (BARREIRA) impede que o pato saia da sala pela borda.
##
## estado: fechado | chave | destrancando | abrindo | aberto | fechando

const MODO_SAIDA := 0
const MODO_ENTRADA := 1
const QUADROS := 16
const LARGURA := 48.0
const ALTURA := 64.0
const Q_DESTRANCA := 4  # primeiro quadro do destrancar
const Q_FECHADO := 8  # fechado e destrancado
const Q_ABRE := 9  # primeiro quadro das folhas abrindo
const FPS_BRILHO := 6.0
const PASSO_DESTRANCA := 10  # quadros de fisica por quadro da arte (4..8)
const PASSO_ABRE := 6  # quadros de fisica por quadro da arte (9..15)
const QUADRO_SEM_PAREDE := 12  # daqui em diante as folhas ja nao seguram o pato
const QUADROS_DESTRANCANDO := (Q_FECHADO - Q_DESTRANCA + 1) * PASSO_DESTRANCA
const QUADROS_ABRINDO := (QUADROS - Q_ABRE) * PASSO_ABRE
const QUADROS_FECHANDO := (QUADROS - 1 - Q_FECHADO) * PASSO_ABRE + PASSO_ABRE
## Modo entrada: px da trava invisivel do lado de fora das folhas (contra a borda da sala).
const BARREIRA := 8.0
## Modo entrada: folga (px) entre a mascara do pato e o vao para comecar/terminar de fechar.
const FOLGA := 2.0
## Quadros a mais que o pato fica parado depois das folhas abrirem.
const SOBRA_PARADO := 30

var estado: String = "fechado"
## Modo entrada: o pato ja terminou o 'chegando' (liga a BARREIRA).
var ja_chegou: bool = false
## Relogio da animacao (o no soma o delta do _process): brilho do laco e giro da chave.
var segundos_animacao: float = 0.0
var _t: int = 0
var _modo: int
var _sentido: int
var _soleira: Vector2  # posicao do portao (meio da soleira) no pai
var _soleira_global: Vector2
var _chave: ChavePortaoTopo
var _audio: AudioJogo
var _emitir_particulas: Callable  # (tipo: String, pos: Vector2, qtd: int) -> void


func _init(modo: int, sentido: int, soleira: Vector2, soleira_global: Vector2,
		chave: ChavePortaoTopo, audio: AudioJogo, emitir_particulas: Callable) -> void:
	_modo = modo
	_sentido = sentido
	_soleira = soleira
	_soleira_global = soleira_global
	_chave = chave
	_audio = audio
	_emitir_particulas = emitir_particulas
	estado = "fechado" if modo == MODO_SAIDA else "aberto"


## Um quadro de fisica (com o jogo rodando).
func passo(p: Player) -> void:
	match estado:
		"fechado":
			_passo_fechado(p)
		"chave":
			_passo_chave()
		"destrancando":
			_passo_destrancando()
		"abrindo":
			_passo_abrindo(p)
		"aberto":
			_passo_aberto(p)
		"fechando":
			_passo_fechando(p)


## Abre na hora (testes) ou pelo caminho completo (gasta a chave, sem o voo da chave).
func abrir(na_hora := false) -> void:
	if estado != "fechado" or _modo != MODO_SAIDA:
		return
	if not na_hora:
		_comeca_destrancar()
		return
	estado = "aberto"
	_t = 0
	_audio.musica_tensa(false)


func aberto() -> bool:
	return estado == "aberto"


## Quadro da arte para o estado atual.
func quadro() -> int:
	match estado:
		"fechado", "chave":
			return _quadro_fechado()
		"destrancando":
			return mini(Q_DESTRANCA + int(float(_t) / PASSO_DESTRANCA), Q_FECHADO)
		"abrindo":
			return mini(Q_ABRE + int(float(_t) / PASSO_ABRE), QUADROS - 1)
		"fechando":
			return maxi(QUADROS - 1 - int(float(_t) / PASSO_ABRE), Q_FECHADO)
	return QUADROS - 1


## Retangulo solido (solids.gd): o vao enquanto as folhas o fecham; no modo entrada, depois da
## chegada, a trava fina do lado de fora; senao nada.
func retangulo_solido() -> Rect2:
	if _solido():
		return vao()
	if _modo == MODO_ENTRADA and ja_chegou:
		return _barreira()
	return Rect2()


## O retangulo inteiro das folhas (48x64 sobre a soleira).
func vao() -> Rect2:
	return Rect2(roundf(_soleira.x) - LARGURA * 0.5, roundf(_soleira.y) - ALTURA, LARGURA, ALTURA)


func _solido() -> bool:
	match estado:
		"aberto":
			return false
		"abrindo":
			# reabrindo atras do pato (modo entrada) nunca segura
			return _modo == MODO_SAIDA and quadro() < QUADRO_SEM_PAREDE
		"fechando":
			return false  # so volta a segurar quando termina de fechar
	return true


func _quadro_fechado() -> int:
	if _modo == MODO_ENTRADA:
		return Q_FECHADO  # a fase 10 fechou atras do pato: destrancado, sem brilho
	return int(segundos_animacao * FPS_BRILHO) % 4


## Modo entrada: a trava fina do lado de fora (o lado oposto ao da 'direcao').
func _barreira() -> Rect2:
	var v := vao()
	if _sentido > 0:
		return Rect2(v.position.x - BARREIRA, v.position.y, BARREIRA, ALTURA)
	return Rect2(v.end.x, v.position.y, BARREIRA, ALTURA)


## Modo entrada: a mascara do pato (com folga) encosta no vao das folhas?
func _pato_no_vao(p: Player) -> bool:
	if p == null:
		return false
	return p.get_mask().grow(FOLGA).intersects(vao())


## Do pato chegar com a chave ate as folhas abrirem, e mais um pouco.
func _quadros_parado_com_chave() -> int:
	return ChavePortaoTopo.CHAVE_SOBE + ChavePortaoTopo.CHAVE_VOA + QUADROS_DESTRANCANDO \
		+ QUADROS_ABRINDO + SOBRA_PARADO


## Fechado (fase 9): com chave o pato para e a chave voa ate a fechadura; sem chave, aviso.
func _passo_fechado(p: Player) -> void:
	if _modo == MODO_SAIDA and _chave.tentar_usar(p, _quadros_parado_com_chave()):
		estado = "chave"
		_t = 0


func _passo_chave() -> void:
	if _chave.avancar_voo():
		_comeca_destrancar()


func _passo_aberto(p: Player) -> void:
	if _modo == MODO_ENTRADA:
		_espera_passar(p)


func _comeca_destrancar() -> void:
	estado = "destrancando"
	_t = 0
	_audio.play_sfx("unlock")


func _passo_destrancando() -> void:
	var antes := quadro()
	_t += 1
	var q := quadro()
	if q != antes:
		_marca_do_destrancar(q)
	if _t < QUADROS_DESTRANCANDO:
		return
	estado = "abrindo"
	_t = 0
	_audio.play_sfx("door")
	_audio.musica_tensa(false)  # o portao vencido: alivio


## Som ou brilho de cada quadro novo do destrancar.
func _marca_do_destrancar(q: int) -> void:
	if q == 5:
		_audio.play_sfx("key")  # a chave gira: estalo
	elif q == 6:
		_audio.play_sfx("crack")  # o ferrolho corre
	elif q == Q_FECHADO:
		_emitir_particulas.call("brilho", _soleira_global + Vector2(0, -44), 14)


func _passo_abrindo(p: Player) -> void:
	_t += 1
	if _t < QUADROS_ABRINDO:
		return
	estado = "aberto"
	_t = 0
	if _modo == MODO_SAIDA:
		_atravessa(p)


func _passo_fechando(p: Player) -> void:
	if _pato_no_vao(p):
		_reabre()  # o pato voltou para o vao: nunca fecha com ele dentro
		return
	_t += 1
	if _t < QUADROS_FECHANDO:
		return
	estado = "fechado"
	_t = 0
	_audio.play_sfx("thud")


## Aberto (fase 9): o pato anda sozinho ate o meio do vao; ali a saida (get_mask) o leva embora.
func _atravessa(p: Player) -> void:
	if p != null and (p.corpo.player_state == "auto" or p.corpo.player_state == "alive"):
		p.caminhada.conduzir(_soleira.x + 2.0 * _sentido)


## Aberto (fase 10): fecha so depois da chegada (pato "alive", com o controle) e com o pato ja
## fora do vao, do lado da sala.
func _espera_passar(p: Player) -> void:
	if p == null or p.corpo.player_state != "alive":
		return
	ja_chegou = true
	var alem: float = (p.position.x - _soleira.x) * _sentido
	if alem > LARGURA * 0.5 + 10.0 and not _pato_no_vao(p):
		estado = "fechando"
		_t = 0
		_audio.play_sfx("door")


## Fechando (fase 10) e o pato encostou: as folhas voltam a abrir do quadro em que estavam.
func _reabre() -> void:
	var q := quadro()
	estado = "abrindo"
	_t = maxi(q - Q_ABRE, 0) * PASSO_ABRE
	if q < QUADROS - 2:
		_audio.play_sfx("door")  # so se ja tinha fechado um pouco (nao repete o som no vai e vem)
