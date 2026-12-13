class_name PatoCutsceneInicial
extends RefCounted
## O pato na cutscene inicial: chega com a Pata, mostra a flor, leva o susto com a sombra, corre
## atras do gaviao, volta para pegar a flor caida, toma coragem e parte. O sprite (com a arte do
## jogador) e um no filho da cena; aqui ficam o caminho e a animacao de cada momento.

const Roteiro := preload("res://scripts/cutscenes/cutscene_inicial/roteiro_inicial.gd")
const ARTE_CORAGEM := "res://assets/sprites/arte/pato_coragem.png"
## Poses sem laco (segundos da janela de cada uma): a tira de 16 quadros toca inteira.
const JANELA_POSE := {"offer": Roteiro.T_ENTREGA - Roteiro.T_FLOR, "pick": 0.8, "scared": 1.0}

var sprite: AnimatedSprite2D
var _relogio: RelogioCutscene


func _init(relogio: RelogioCutscene) -> void:
	_relogio = relogio
	var anims := ArtePato.anims()  # traz as poses de cutscene (scared, offer, pick) se existirem
	if not anims.has("coragem"):
		anims["coragem"] = [ARTE_CORAGEM, 16, 12.0, false]
	sprite = PatoCutscene.criar_sprite(anims, Vector2(Roteiro.DUCK_START, Roteiro.FLOOR_Y))
	sprite.z_index = 5


## Um quadro: posicao, lado e animacao do sprite pelo relogio.
func atualizar() -> void:
	sprite.position.x = floorf(x())
	sprite.flip_h = olha_esquerda()
	var nome := animacao()
	if sprite.animation == nome:
		return
	sprite.speed_scale = PatoCutscene.velocidade_na_janela(sprite.sprite_frames, nome, JANELA_POSE)
	sprite.play(nome)


func x() -> float:
	var relogio := _relogio
	var px := lerpf(Roteiro.DUCK_START, Roteiro.DUCK_STOP, relogio.fase(0.3, Roteiro.T_PARA))
	px += 50.0 * relogio.fase(Roteiro.T_VOA + 0.4, Roteiro.T_VOA + 1.6)  # corre atras do gaviao e para
	# volta ate a flor caida (a flor da tira pick cai no lugar dela)
	px -= 46.0 * relogio.fase(Roteiro.T_PEGA_FLOR, Roteiro.T_PEGA_FLOR + 1.0)
	px += 300.0 * relogio.fase(Roteiro.T_PARTE, Roteiro.T_PARTE + 2.2)  # parte para a aventura
	return px


func animacao() -> String:
	var t := _relogio.t
	if t < Roteiro.T_PARA or (t > Roteiro.T_VOA + 0.4 and t < Roteiro.T_VOA + 1.6) or t > Roteiro.T_PARTE:
		return "run"
	if t > Roteiro.T_PEGA_FLOR and t < Roteiro.T_PEGA_FLOR + 1.0:
		return "run"
	if t >= Roteiro.T_PEGA_FLOR + 1.0 and t < Roteiro.T_PEGA_FLOR + 1.8:
		return _anim_ou("pick", "look_down")  # olha a flor no chao e pega
	if t > Roteiro.T_SOMBRA + 0.4 and t < Roteiro.T_PEGA_FLOR:
		if t < Roteiro.T_SOMBRA + 1.4:
			return _anim_ou("scared", "look_up")  # o susto com a sombra
		return "look_up"  # o gaviao em cima e a torre la longe
	if t >= Roteiro.T_CORAGEM:
		return "coragem"
	if t >= Roteiro.T_FLOR and t < Roteiro.T_ENTREGA:
		return _anim_ou("offer", "idle")  # mostra a flor (a tira inteira cabe na janela)
	return "idle"


func olha_esquerda() -> bool:
	return _relogio.t > Roteiro.T_PEGA_FLOR and _relogio.t < Roteiro.T_PEGA_FLOR + 1.0


## A flor ja vem desenhada nas tiras 'offer' e 'pick': a flor solta nao aparece junto.
func flor_na_tira() -> bool:
	return sprite.animation == &"offer" or sprite.animation == &"pick"


## Animacao do pato se a tira existir (poses de cutscene do lote do pato); senao a reserva.
func _anim_ou(nome: String, reserva: String) -> String:
	if sprite.sprite_frames.has_animation(nome):
		return nome
	return reserva
