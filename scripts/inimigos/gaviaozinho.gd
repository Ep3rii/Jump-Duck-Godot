extends Enemy
## Gaviaozinho (fase4, fase5, fase6, fase7, fase8 e fase_final.tscn): ave de rapina pequena.
## Patrulha BAIXO e DEVAGAR (altura_voo px acima do chao/patamar embaixo dele, de um lado para o
## outro dentro do alcance). Tem a vista CURTA e so para a frente: o pato tem de ficar no campo
## de visao por tempo_avistar quadros (um "!" vai surgindo em cima dele). Avistou: da a INVESTIDA
## na hora, com a animacao inteira, e depois volta devagar para a patrulha. Pisao ou caixa
## arremessada derrota (1 golpe), em qualquer estado. Origem = meio do corpo.
##
## Este no e a borda com o autoload Game e a arvore: monta os modulos de
## scripts/inimigos/gaviaozinho/ (CorpoGaviaozinho, AlturaPatrulhaGaviaozinho,
## PatrulhaGaviaozinho, AtaqueGaviaozinho, VoltaGaviaozinho, DesenhoGaviaozinho), injeta em cada
## um so o que ele usa e chama o estado atual por quadro. Quem esta de fora usa o modulo direto
## (gv.corpo.state, gv.corpo.cruise_y...); aqui ficam os @export e os contratos do Enemy.

const Solids := preload("res://scripts/nucleo/solids.gd")

## Quanto voa para cada lado da posicao inicial (px).
@export var alcance := 64.0:
	set(v):
		alcance = v
		queue_redraw()
## Velocidade da patrulha e da volta (px por quadro).
@export var velocidade := 0.45
## Altura do voo acima do chao embaixo do ponto da cena (px, medida ate o meio do corpo).
## 20 = a barriga passa 1 px acima da cabeca do pato andando e o pulo simples alcanca o pisao.
## 0 = voa na altura em que foi posto na cena. So desce se o chao for NIVELADO em todo o trecho
## (start_x +- alcance) e a faixa nova nao cruzar corrente de ar para cima; senao fica na
## altura da cena (escadaria, lances diagonais, saida de poco).
@export var altura_voo := 20.0
## Alcance da vista para a frente (px).
@export var visao := 80.0
## Quadros vendo o pato ate avistar (36 = 0,6 s).
@export var tempo_avistar := 36

var corpo: CorpoGaviaozinho
var altura_patrulha: AlturaPatrulhaGaviaozinho
var patrulha: PatrulhaGaviaozinho
var ataque: AtaqueGaviaozinho
var volta: VoltaGaviaozinho
var desenho: DesenhoGaviaozinho


func _enemy_ready() -> void:
	add_to_group("ave")
	effect_offset = Vector2.ZERO
	particula_derrota = "pena"
	derrota_gravidade = 420.0  # cai rodopiando (e para no piso)
	derrota_fundo = 4.0  # o rodopio desce ate ~8 px abaixo da origem
	_montar_modulos()
	_assentar_patrulha.call_deferred()  # os TileMapLayer e os ventos da fase ja estao prontos


func _physics_process(_delta: float) -> void:
	if Game.estado.game_state != "playing":
		return
	corpo.anim += 1.0
	corpo.cooldown -= 1
	var p := get_tree().get_first_node_in_group("player") as Player
	match corpo.state:
		"voo":
			patrulha.passo(p)
		"preparo":
			ataque.passo_preparo(p)
		"investida":
			ataque.passo_investida()
		"recuperacao":
			ataque.passo_recuperacao()
		"volta":
			volta.passo()
	queue_redraw()


func _draw() -> void:
	desenho.desenhar(self, derrota_quadro)


# ---------------------------------------------------------------- contrato Enemy
func get_mask() -> Rect2:
	return corpo.mascara_em(position)


func stomp_line_y() -> float:
	return position.y - 2.0


func derrota_inicio() -> int:
	return DesenhoGaviaozinho.derrota_inicio()


# ------------------------------------------------------------------- montagem
func _montar_modulos() -> void:
	var tocar_som := Game.audio.play_sfx
	corpo = CorpoGaviaozinho.new(self, alcance, velocidade, altura_voo, visao, tempo_avistar)
	altura_patrulha = AlturaPatrulhaGaviaozinho.new(corpo)
	patrulha = PatrulhaGaviaozinho.new(corpo, _solidos, tocar_som)
	ataque = AtaqueGaviaozinho.new(corpo, _solidos, tocar_som)
	volta = VoltaGaviaozinho.new(corpo, _solidos)
	desenho = DesenhoGaviaozinho.new(corpo, ataque)


func _assentar_patrulha() -> void:
	if not is_inside_tree():
		return
	altura_patrulha.assentar(_solidos(), get_tree().get_nodes_in_group("vento"))


func _solidos() -> Array:
	return Solids.snapshot(get_tree())
