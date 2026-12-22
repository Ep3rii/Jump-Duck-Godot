class_name EmboscadaJacare
extends Node2D
## O jacare gigante cacando o pato na travessia (fase 4), antes da luta. Nao e o chefe (jacare_chefe.gd
## nao entra aqui) e nao pode ser pisado: ensina os avisos dele sem texto. Um por lago, com o ciclo
##   ronda     a sombra nada para baixo do pato;
##   aviso     bolhas e o tronco tremendo no ponto marcado, que nao muda mais (AVISO_QUADROS);
##   bote      a boca sai da agua e fecha: 1 coracao de quem ainda estiver ali, e o tronco se parte;
##   descanso  some por 'descanso' quadros.
## A bocada tambem quebra a Estacada que fecha o ultimo lago: e so ela.
## So ataca com o pato dentro do lago: as ilhas e as margens sao seguras.
## Origem = canto de cima/esquerdo do lago (a linha d'agua).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")

const AVISO_QUADROS := 60  # 1 s: o combinado com o dono
const SUBIDA_QUADROS := 18  # no fim do aviso a boca ja sobe, abrindo
const BOTE_QUADROS := 34
const VEL_RONDA := 1.7  # pouco mais que o pato nadando
## A esta distancia do pato ele marca o ponto e dispara ate la, durante o aviso (quem pula sem parar tambem
## ve o tronco de tras se partir).
const MARCA_DE_LONGE := 72.0
const VEL_DISPARO := 4.0
const BOLHA_A_CADA := 5
const ALTURA_DO_PULO := 72.0  # o pato no ar acima do lago ainda conta como dentro dele
## Boca que fecha: meia largura e quanto passa da linha d'agua, para cima e para baixo.
const BOCA := Vector3(20.0, 16.0, 22.0)
## Arte da mordida do chefe (DesenhoJacare): 32 boca fechada .. 47 escancarada.
const Q_MORDIDA := 32
const ABERTA := 15
const MEIO_DA_BOCA := 28.0  # px do pivo ate o meio da boca
const BARRIGA_FORA := 0.0  # no bote a barriga fica na linha d'agua e a boca, no tronco
const BARRIGA_FUNDA := 28.0

@export var largura := 384.0
@export var descanso := 80

var estado := "ronda"  # ronda | aviso | bote | descanso
var _x := 0.0  # no mundo
var _alvo := 0.0  # x em que a boca vai fechar
var _dir := 1
var _quadros := 0  # que faltam no estado
var _tempo := 0.0
var _tronco: TroncoBoiando = null


func _ready() -> void:
	add_to_group("emboscada_jacare")
	z_as_relative = false
	z_index = SombraJacare.Z
	_x = position.x + largura * 0.6


func _physics_process(delta: float) -> void:
	if Game.estado.game_state != "playing":
		return
	var pato := get_tree().get_first_node_in_group("player") as Player
	if pato == null:
		return
	_tempo += delta
	_quadros = maxi(0, _quadros - 1)
	match estado:
		"ronda":
			_rondar(pato)
		"aviso":
			_avisar(pato)
		"bote" when _quadros == 0:
			_mudar("descanso", descanso)
		"descanso" when _quadros == 0:
			_mudar("ronda", 0)
	queue_redraw()


## Onde a boca vai fechar (mundo).
func boca() -> Rect2:
	return Rect2(_alvo - BOCA.x, position.y - BOCA.y, BOCA.x * 2.0, BOCA.y + BOCA.z)


## x da sombra no mundo.
func sombra_em() -> float:
	return _x


func _mudar(novo: String, quadros: int) -> void:
	estado = novo
	_quadros = quadros


func _dentro_do_lago(pato: Player) -> bool:
	var p := pato.position
	return (p.x > position.x and p.x < position.x + largura and p.y > position.y - ALTURA_DO_PULO
		and pato.corpo.player_state != "dead")


func _rondar(pato: Player) -> void:
	if not _dentro_do_lago(pato):
		return
	var distancia := pato.position.x - _x
	if absf(distancia) > MARCA_DE_LONGE:
		_dir = 1 if distancia > 0.0 else -1
		_x += _dir * VEL_RONDA
		return
	_marcar(pato)


## Escolhe onde a boca vai fechar e comeca o aviso.
func _marcar(pato: Player) -> void:
	_tronco = _tronco_do_pato()
	if _tronco == null and pato.corpo.swim == "none":
		return  # no ar: espera ele cair em algum lugar
	_alvo = pato.position.x
	if _tronco != null:
		_alvo = _tronco.get_rect().get_center().x
		_tronco.mordido(true)
	_mudar("aviso", AVISO_QUADROS)
	Game.audio.play_sfx("jacare_bolhas")


func _tronco_do_pato() -> TroncoBoiando:
	for tronco: TroncoBoiando in get_tree().get_nodes_in_group("tronco_boiando"):
		if not tronco.esta_partido() and tronco.pato_em_cima():
			return tronco
	return null


func _avisar(pato: Player) -> void:
	_x = move_toward(_x, _alvo, VEL_DISPARO)
	if _quadros % BOLHA_A_CADA == 0:
		Particulas.emit(get_tree(), "bolha", Vector2(_alvo + randf_range(-BOCA.x, BOCA.x), position.y + 4.0), 1)
	if _quadros == 0:
		_fechar_a_boca(pato)


func _fechar_a_boca(pato: Player) -> void:
	_mudar("bote", BOTE_QUADROS)
	Game.audio.play_sfx("jacare_rosnado")
	Particulas.emit(get_tree(), "respingo", Vector2(_alvo, position.y), 16)
	if boca().intersects(pato.get_mask()):
		pato.dano.tomar_dano(_alvo)
	if _tronco != null and is_instance_valid(_tronco):
		_tronco.partir()
		Game.audio.play_sfx("crack")
	_tronco = null
	for estacada: Estacada in get_tree().get_nodes_in_group("estacada"):
		if boca().intersects(estacada.get_rect()):
			estacada.levar_bocada()


func _draw() -> void:
	if estado == "ronda" or estado == "aviso" and _quadros > SUBIDA_QUADROS:
		# (o corpo inteiro dentro do lago, mesmo com o alvo colado na beira)
		var meio := clampf(_x - position.x, SombraJacare.PIVO.x, largura - SombraJacare.PIVO.x)
		SombraJacare.desenhar(self, Vector2(meio, 0.0), _dir, _tempo)
		return
	if estado == "descanso":
		return
	_desenhar_cabeca()


## Sobe abrindo no fim do aviso; no bote fecha depressa e afunda.
func _desenhar_cabeca() -> void:
	var fora := 1.0 - _quadros / float(SUBIDA_QUADROS)
	var aberta := fora
	if estado == "bote":
		var passou := 1.0 - _quadros / float(BOTE_QUADROS)
		aberta = clampf(1.0 - passou * 6.0, 0.0, 1.0)
		fora = clampf(2.0 - passou * 2.0, 0.0, 1.0)
	var barriga := roundf(lerpf(BARRIGA_FUNDA, BARRIGA_FORA, fora))
	var folha := Sprites.art(DesenhoJacare.ARTE)
	var quadro := Q_MORDIDA + int(aberta * ABERTA)
	# so o que esta fora d'agua (a linha d'agua corta o desenho)
	var alto := clampf(DesenhoJacare.PIVO.y - barriga + 2.0, 0.0, DesenhoJacare.LINHA_H)
	if alto <= 0.0:
		return
	var pivo := Vector2(_x - position.x - MEIO_DA_BOCA * _dir, barriga)
	TiraChefe.desenhar_quadro(self, folha, Rect2(-DesenhoJacare.PIVO, Vector2(DesenhoJacare.QUADRO_W, alto)),
		Rect2(quadro * DesenhoJacare.QUADRO_W, 0.0, DesenhoJacare.QUADRO_W, alto), _dir < 0, pivo)
