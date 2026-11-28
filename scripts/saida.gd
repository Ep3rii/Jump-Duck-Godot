@tool
extends Node2D
## Saida da fase (decisao D4): encostar aqui conclui a fase. As flores viram pontuacao.
## E um PORTAL com a arte do proximo cenario (assets/sprites/arte/cenario/portal_*.png, 16
## quadros de 64x64; ex.: o fim do Lago mostra a entrada do pantano do jacare). Ao encostar na
## area da saida o pato perde o controle, caminha sozinho ate a entrada do portal, some nela
## e a fase termina (~3 s no total, ver player.gd "saindo").
## Sem 'portal' (fase de testes) desenha a bandeira antiga (assets/sprites/arte/saida.png).
## A origem e o pe da entrada, no chao.

const Sprites := preload("res://scripts/sprites.gd")

## Arte do proximo cenario (nome em cenario/, sem .png). Vazio = bandeira.
## Opcoes: portal_caminho, portal_lago, portal_pantano, portal_torre, portal_trono,
## portal_escadaria, portal_vento, portal_poco, portal_topo.
@export var portal := "":
	set(v):
		portal = v
		queue_redraw()
## So enfeite (o portal por onde o pato chega no comeco da fase, level.gd): nao conclui nada.
@export var enfeite := false
## Sala do Trono: a saida so leva adiante com a chave dourada do Rei (Game.chave_rei) na mao.
@export var exige_chave_rei := false
## Distancia (px) antes da entrada em que o pato para de obedecer e segue sozinho.
@export var alcance := 72.0

var _time := 0.0
var brilho := 0.0  # 0..1: a luz do portal cresce quando o pato entra (luz.gd)


func _ready() -> void:
	if not enfeite:
		add_to_group("exit")
	add_to_group("luz")


## A saida fica clara no escuro (luz.gd).
func luzes() -> Array:
	return [[global_position + Vector2(0, -24), 34.0 + 20.0 * brilho, Color(1.0, 1.0, 0.92), 0.8]]


## Area que conclui a fase: da entrada ate 'alcance' px para os lados (so com o pe perto do chao).
func get_mask() -> Rect2:
	if portal.is_empty():
		return Rect2(roundf(position.x) - 6.0, roundf(position.y) - 40.0, 12.0, 40.0)
	return Rect2(roundf(position.x) - alcance, roundf(position.y) - 40.0, alcance * 2.0, 40.0)


## Pode entrar? (Sem a chave dourada, quando ela e exigida, uma legenda avisa.)
func liberada() -> bool:
	if exige_chave_rei and not Game.chave_rei:
		if Engine.get_physics_frames() > _aviso_ate:
			_aviso_ate = Engine.get_physics_frames() + 240
			Game.legendar(["PRIMEIRO PEGUE A CHAVE DOURADA DO REI!"], 2.6, false)
		return false
	return true


var _aviso_ate := 0


## Onde o pato para e some (o pe da entrada).
func entrada() -> Vector2:
	return global_position


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


func _draw() -> void:
	if portal.is_empty():
		# bandeira de saida (assets/sprites/arte/saida.png); pe do mastro na origem
		Sprites.draw_bicho(self, "saida", int(_time * 24.0) % 16, 16, Vector2(5, 48))
		return
	var arte := "cenario/" + portal
	if not Sprites.has_art(arte):
		return
	var tam := Sprites.art_size(arte, 16)
	Sprites.draw_art(self, arte, -floorf(tam.x * 0.5), -tam.y, int(_time * 12.0) % 16, 16)
