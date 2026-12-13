class_name DeteccaoPatoArena
extends RefCounted
## Onde o pato esta em relacao a arena (arena_chefe.gd): inteiro dentro, reaparecido fora ou do
## lado de fora da entrada.
##
## "Reapareceu fora" = o pato esta fora do retangulo E (teleportou neste quadro, o que so o
## respawn faz, OU esta alem das bordas laterais, por onde so passaria atravessando um portao
## fechado). Assim um checkpoint colado na arena nao atrapalha, e pular acima do topo nao conta.

## Distancia (px) que conta como teleporte num quadro: o pato nunca anda tanto sozinho.
const TELEPORTE := 40.0
## Folga do retangulo: os pes podem estar na borda de baixo.
const FOLGA_BORDA := 2.0

## O pato deu um salto grande do quadro anterior para este (respawn).
var teleportou: bool = false
var _pos_antes: Vector2 = Vector2.INF  # posicao do pato no quadro anterior
var _retangulo: Rect2
var _portoes: PortoesArena


func _init(retangulo: Rect2, portoes: PortoesArena) -> void:
	_retangulo = retangulo
	_portoes = portoes


## Guarda a posicao do pato a cada quadro: um salto grande de um quadro para o outro e respawn.
func rastrear(p: Player) -> void:
	if p == null:
		teleportou = false
		_pos_antes = Vector2.INF
		return
	var pos := p.global_position
	teleportou = _pos_antes != Vector2.INF and pos.distance_to(_pos_antes) > TELEPORTE
	_pos_antes = pos


## Pato vivo inteiro dentro do retangulo e fora dos portoes.
func dentro(p: Player) -> bool:
	if p == null or p.corpo.player_state == "dead":
		return false
	var m: Rect2 = p.get_mask()
	if not _retangulo.encloses(m):
		return false
	return not _portoes.algum_encosta(m)


## O pato reapareceu fora da arena (checkpoint) com ela fechada: esta fora do retangulo e
## teleportou neste quadro (respawn) ou esta alem das bordas laterais (atras de um portao).
func fora(p: Player) -> bool:
	if p == null or p.corpo.player_state == "dead":
		return false
	var pos := p.global_position
	if _retangulo.grow(FOLGA_BORDA).has_point(pos):
		return false
	return teleportou or pos.x < _retangulo.position.x or pos.x > _retangulo.end.x


## Pato do lado de fora da entrada (do lado em que ficam os portoes de entrada).
func do_lado_da_entrada(p: Player) -> bool:
	if p == null or _portoes.entrada.is_empty() or _retangulo.grow(FOLGA_BORDA).has_point(p.global_position):
		return false
	var gx := _portoes.meio_x_da_entrada()
	var x := p.global_position.x
	if gx < _retangulo.get_center().x:
		return x < _retangulo.position.x or (teleportou and x < gx)
	return x > _retangulo.end.x or (teleportou and x > gx)
