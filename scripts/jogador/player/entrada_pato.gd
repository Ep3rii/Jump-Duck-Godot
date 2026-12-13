class_name EntradaPato
extends RefCounted
## Botoes do jogador lidos uma vez por quadro de fisica (teclado, controle e toque chegam todos
## como acoes do InputMap). Os modulos do pato leem daqui em vez de perguntar ao Input.

## -1 esquerda, 1 direita, 0 parado (ou as duas juntas).
var move: int = 0
var cima: bool = false
var baixo: bool = false
## PULO apertado neste quadro (fora o quadro em que o jogo voltou a "playing").
var pulo_agora: bool = false
## PULO segurado (a pausa no pico so acontece com ele apertado).
var pulo_segurado: bool = false
## PEGAR (X/J) apertado neste quadro.
var pegar_agora: bool = false


## quadro_retomado: Game.estado.resume_frame. O aperto que despausou/confirmou o menu nesse
## mesmo quadro nao conta como pulo (B1).
func ler(quadro_atual: int, quadro_retomado: int) -> void:
	move = int(Input.is_action_pressed("right")) - int(Input.is_action_pressed("left"))
	cima = Input.is_action_pressed("up")
	baixo = Input.is_action_pressed("down")
	pulo_agora = Input.is_action_just_pressed("jump") \
		and quadro_atual != quadro_retomado
	pulo_segurado = Input.is_action_pressed("jump")
	pegar_agora = Input.is_action_just_pressed("grab")
