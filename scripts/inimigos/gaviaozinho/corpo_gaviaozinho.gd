class_name CorpoGaviaozinho
extends RefCounted
## Estado do gaviaozinho (gaviaozinho.gd) dividido pelos modulos de scripts/inimigos/gaviaozinho/:
## o estado da maquina, o lado para onde voa, o trecho e a altura da patrulha, os contadores, o
## rastro da investida e a mascara de colisao. As medidas da patrulha vem dos @export do no (as
## fases so as definem na cena) e sao copiadas uma vez quando ele fica pronto.
##
## A posicao e a do proprio no (Enemy): guardar uma copia aqui obrigaria a sincronizar a cada
## mudanca de fora (os testes e a derrota do Enemy mexem nela).
##
## state: voo | preparo | investida | recuperacao | volta

const Solids := preload("res://scripts/nucleo/solids.gd")

var state: String = "voo"
var dir: int = -1
var start_x: float = 0.0
var cruise_y: float = 0.0
var timer: int = 0
var cooldown: int = 30  # quadros sem poder avistar o pato
var anim: float = 0.0
var avistar: float = 0.0  # quadros vendo o pato (cai devagar quando o perde)
## Posicoes ja percorridas (todas livres) desde o comeco da investida: a volta refaz o caminho
## de tras para a frente quando o trajeto direto esta fechado.
var rastro: Array[Vector2] = []
var refaz_rastro: bool = false  # voltando pelo rastro (o caminho direto estava fechado)

## Medidas da patrulha (@export do no): px para cada lado, px por quadro, px acima do chao, px de
## vista para a frente e quadros vendo o pato ate avistar.
var alcance: float
var velocidade: float
var altura_voo: float
var visao: float
var tempo_avistar: int

var posicao: Vector2:
	get:
		return _no.position
	set(valor):
		_no.position = valor
var derrotado: bool:
	get:
		return _no.derrotado

var _no: Enemy


## no: so a posicao e derrotado sao usados.
func _init(no: Enemy, alcance_patrulha: float, velocidade_voo: float, altura: float,
		alcance_visao: float, quadros_avistar: int) -> void:
	_no = no
	alcance = alcance_patrulha
	velocidade = velocidade_voo
	altura_voo = altura
	visao = alcance_visao
	tempo_avistar = quadros_avistar
	start_x = no.position.x
	cruise_y = no.position.y


## Mascara com o meio do corpo em p (a mesma conta de get_mask, para conferir um passo antes).
func mascara_em(p: Vector2) -> Rect2:
	return Rect2(roundf(p.x) - 8.0, roundf(p.y) - 6.0, 16.0, 10.0)


func livre(snap: Array, p: Vector2) -> bool:
	return not Solids.hits(snap, mascara_em(p))


## Guarda a posicao no rastro (so se mudou).
func anotar_rastro() -> void:
	if rastro.is_empty() or rastro.back() != posicao:
		rastro.append(posicao)

