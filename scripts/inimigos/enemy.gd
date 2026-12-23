class_name Enemy
extends Node2D
const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")
## Base de todos os inimigos (raposa, jacare, gaviaozinho, cobra, corvo e os chefes).
##
## Contrato com o jogador (player.gd):
## - get_mask(): retangulo que machuca / pode ser atingido (o "hurtbox" do inimigo);
## - encostar caindo de cima, com o pe acima de stomp_line_y() e stompable = true -> pisao (hit);
## - encostar de qualquer outro jeito -> o jogador leva dano (se harmful() for true).
## O pisao e testado ANTES do dano: no mesmo contato, pisar nunca machuca o pato (ele quica mesmo
## se o golpe nao contar, ex.: inimigo ainda piscando). Os chefes (jacare_chefe.gd,
## gaviao_chefe.gd) ligam stompable conforme vida.pode_levar_golpe(): o pisao vale ate no meio do
## ataque (o gaviao so nos ataques e atordoado, nunca pairando no alto; 1 golpe por ataque);
## depois do golpe harmful() fica false enquanto piscam.
## Objetos arremessados (Fase 4) tambem vao chamar hit().
##
## Para um inimigo novo: extends Enemy, sobrescreva get_mask(), _enemy_ready() e
## _physics_process(); ajuste max_hp / stompable no inspetor.

signal defeated

const EfeitoScene := preload("res://scenes/efeito.tscn")
const Particulas := preload("res://scripts/cenario/particulas.gd")
## (nome proprio: as aves ja tem a constante Solids e GDScript nao deixa repetir a do pai)
const SolidosDerrota := preload("res://scripts/nucleo/solids.gd")
const AlvosAcionados := preload("res://scripts/nucleo/alvos_acionados.gd")

## Golpes para derrotar (pisao e arremesso tiram 1 cada).
@export var max_hp := 1
## Pode ser derrotado pulando em cima.
@export var stompable := true
## Onde aparece o brilho de derrota, relativo a origem.
@export var effect_offset := Vector2(0, -16)
## Frames sem levar novo golpe nem causar dano depois de ser atingido (so importa com max_hp > 1).
@export var hurt_frames := 30
## Nos que recebem set_active(true) quando ele e derrotado (ex.: a porta da saida da arena).
@export var alvos_ao_derrotar: Array[NodePath] = []
## Particulas soltas ao ser derrotado (particulas.gd): poeira, pelo, pena, respingo...
var particula_derrota := "poeira"
var particulas_qtd := 10

## Quadros apagado / aceso no pisca de dano.
const PISCA_QUADROS := 5.0
## Animacao de derrota: 16 quadros pintados na tira do inimigo (ver derrota_inicio()).
const DERROTA_QUADROS := 16
const DERROTA_FPS := 24.0

## true depois de defeat() enquanto a animacao de derrota toca (o no ainda existe, mas nao
## machuca, nao pode ser atingido e saiu do grupo "enemy").
var derrotado := false
## Quadro atual da derrota (0..15).
var derrota_quadro := 0
## Queda durante a derrota (px/s^2; 0 = fica no lugar). As aves caem rodopiando, mas param no
## topo do solido de baixo (nunca atravessam o piso).
var derrota_gravidade := 0.0
## Quanto o desenho da derrota desce abaixo da base de get_mask() (px); a queda para quando
## essa linha encosta no piso.
var derrota_fundo := 0.0
var _derrota_y0 := 0.0
var _derrota_y_max := 0.0

var hp := 1
var _hurt_until := -1
var _pisca: Tween


## Largura da sombra no chao em px (0 = sem sombra; quem nada sobrescreve).
func sombra_largura() -> float:
	return 12.0


func _ready() -> void:
	add_to_group("enemy")
	add_to_group("sombra")  # sombras.gd
	hp = max_hp
	# transparencia (submerso, pisca de dano) vira quadriculado de pixels cheios ou vazios
	if material == null:
		material = PixelFx.material_dither()
	_enemy_ready()


## Sobrescreva no lugar de _ready().
func _enemy_ready() -> void:
	pass


## Sobrescreva com a mascara do sprite.
func get_mask() -> Rect2:
	return Rect2(position - Vector2(8, 16), Vector2(16, 16))


## O pisao conta se o pe do jogador, no frame anterior, estava acima desta linha.
func stomp_line_y() -> float:
	return position.y - 6.0


func is_hurt() -> bool:
	return Engine.get_physics_frames() < _hurt_until


## Encostar machuca o jogador? (nao enquanto pisca depois de levar golpe)
func harmful() -> bool:
	return hp > 0 and not is_hurt()


func hit(damage: int = 1) -> void:
	if hp <= 0 or derrotado or is_hurt():
		return
	hp -= damage
	if hp <= 0:
		defeat()
		return
	_hurt_until = Engine.get_physics_frames() + hurt_frames
	Game.audio.play_sfx("stomp")
	_piscar()


## Pisca de dano em pixel: some e volta por quadros inteiros (alfa 0 ou 1, nunca meio
## transparente), 5 quadros apagado e 5 aceso, pelo tempo de hurt_frames.
func _piscar() -> void:
	if _pisca != null and _pisca.is_valid():
		_pisca.kill()
	_pisca = create_tween()
	_pisca.set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	for i in maxi(1, int(hurt_frames / 10.0)):
		_pisca.tween_callback(func() -> void: modulate.a = 0.0)
		_pisca.tween_interval(PISCA_QUADROS / 60.0)
		_pisca.tween_callback(func() -> void: modulate.a = 1.0)
		_pisca.tween_interval(PISCA_QUADROS / 60.0)
	_pisca.tween_callback(func() -> void: modulate.a = 1.0)


## Primeiro quadro do bloco de derrota (16 quadros) na tira do inimigo; -1 = sem animacao
## (some na hora, como antes). Os inimigos com a arte nova sobrescrevem.
func derrota_inicio() -> int:
	return -1


func defeat() -> void:
	hp = 0
	Game.audio.play_sfx("stomp")
	AlvosAcionados.avisar_ausentes(self, AlvosAcionados.acionar(self, alvos_ao_derrotar, true), "um no com set_active")
	var fx := EfeitoScene.instantiate()
	fx.position = position + effect_offset
	get_parent().add_child(fx)
	Particulas.emit(get_tree(), particula_derrota, position + effect_offset, particulas_qtd)
	defeated.emit()
	if derrota_inicio() < 0:
		queue_free()
		return
	# derrota pintada: para a fisica do inimigo, sai dos grupos de colisao e toca os 16
	# quadros; so some no fim
	derrotado = true
	stompable = false
	remove_from_group("enemy")
	remove_from_group("sombra")
	set_physics_process(false)
	if _pisca != null and _pisca.is_valid():
		_pisca.kill()
	modulate.a = 1.0
	_derrota_y0 = position.y
	_derrota_y_max = _chao_da_derrota() if derrota_gravidade > 0.0 else position.y
	var tw := create_tween()
	tw.set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	tw.tween_method(_derrota_passo, 0.0, float(DERROTA_QUADROS), DERROTA_QUADROS / DERROTA_FPS)
	tw.tween_callback(queue_free)


func _derrota_passo(v: float) -> void:
	derrota_quadro = clampi(int(v), 0, DERROTA_QUADROS - 1)
	if derrota_gravidade > 0.0:
		var t := v / DERROTA_FPS
		position.y = roundf(minf(_derrota_y0 + 0.5 * derrota_gravidade * t * t, _derrota_y_max))
	queue_redraw()


## Ate onde a queda da derrota pode levar position.y: desce a base da mascara (estreitada ao
## meio, para nao raspar numa parede do lado, e esticada derrota_fundo px para baixo) de 1 em 1
## px ate encostar num solido. Se ja comeca dentro de um,
## sobe ate o desenho sair do piso.
func _chao_da_derrota() -> float:
	var m := get_mask()
	var r := Rect2(m.position.x + m.size.x * 0.25, m.position.y, m.size.x * 0.5, m.size.y + derrota_fundo)
	var snap := SolidosDerrota.snapshot(get_tree())
	var d := 0.0
	while d > -(derrota_fundo + 2.0) and SolidosDerrota.hits(snap, Rect2(r.position + Vector2(0.0, d), r.size)):
		d -= 1.0
	if SolidosDerrota.hits(snap, Rect2(r.position + Vector2(0.0, d), r.size)):
		return position.y  # espremido entre solidos: nao cai
	if d < 0.0:
		return position.y + d
	var tempo := DERROTA_QUADROS / DERROTA_FPS
	var queda := ceilf(0.5 * derrota_gravidade * tempo * tempo)
	while d < queda and not SolidosDerrota.hits(snap, Rect2(r.position + Vector2(0.0, d + 1.0), r.size)):
		d += 1.0
	return position.y + d
