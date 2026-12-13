class_name PatoCutsceneFinal
extends RefCounted
## O pato na cutscene final: corre ate parar, estende o buque para a Pata que chega (pose 'give',
## se a tira existir e ele trouxer flores) e fica parado. O sprite (arte do jogador) e um no filho
## da cena; com a tira '<nome>_poente' da animacao atual ele pega a luz do por do sol e e
## desenhado no _draw da cena (o sprite continua contando os quadros, invisivel).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Roteiro := preload("res://scripts/cutscenes/cutscene_final/roteiro_final.gd")
const PASTA_ARTE := "res://assets/sprites/arte/"

var sprite: AnimatedSprite2D
var _anims: Dictionary  # ArtePato.anims() (lido uma vez)
var _arte_poente: String = ""  # arte da animacao atual com versao do poente, ou ""
var _relogio: RelogioCutscene
var _nivel_buque: int


## nivel_buque: Pontuacao.buque_nivel (0 = sem flores: nao ha o que entregar).
func _init(relogio: RelogioCutscene, nivel_buque: int) -> void:
	_relogio = relogio
	_nivel_buque = nivel_buque
	_anims = ArtePato.anims()  # as animacoes do jogador e as poses de cutscene (give) que existirem
	sprite = PatoCutscene.criar_sprite(_anims, Vector2(Roteiro.DUCK_START_X, Roteiro.FLOOR_Y))


## Um quadro: posicao e animacao pelo relogio. No fim o casal_final desenha os dois juntos.
func atualizar(casal_visivel: bool) -> void:
	sprite.position.x = floorf(x())
	var nome := animacao()
	if sprite.animation != nome:
		var janelas := {"give": Roteiro.T_GIVE.y - Roteiro.T_GIVE.x}
		sprite.speed_scale = PatoCutscene.velocidade_na_janela(sprite.sprite_frames, nome, janelas)
		sprite.play(nome)
	_arte_poente = _arte_do_poente()
	sprite.visible = not casal_visivel and _arte_poente == ""


func x() -> float:
	return lerpf(Roteiro.DUCK_START_X, Roteiro.DUCK_STOP_X, _relogio.fase(Roteiro.T_PATO_CORRE, Roteiro.T_PATO_PARA))


func animacao() -> String:
	var t := _relogio.t
	if t > Roteiro.T_PATO_CORRE and t < Roteiro.T_PATO_PARA:
		return "run"
	if _nivel_buque > 0 and t >= Roteiro.T_GIVE.x and t < Roteiro.T_GIVE.y \
			and sprite.sprite_frames.has_animation("give"):
		return "give"
	return "idle"


## O pato pela tira do poente do degrau d (mesmo quadro e pivo do sprite).
func desenhar(ci: CanvasItem, d: int) -> void:
	if _arte_poente == "" or not Sprites.has_art(_arte_poente):
		return
	var n := sprite.sprite_frames.get_frame_count(sprite.animation)
	LuzPoente.desenhar_tira(ci, _arte_poente, sprite.frame, n, ArtePato.ART_ORIGIN, sprite.flip_h,
		sprite.position, d)


## Nome da arte (relativo a assets/sprites/arte) da animacao atual, se ela tiver versao do poente
## com o mesmo numero de quadros; "" = o sprite aparece normal.
func _arte_do_poente() -> String:
	var anim := String(sprite.animation)
	if not _anims.has(anim):
		return ""
	var caminho: String = _anims[anim][0]
	var nome := caminho.trim_prefix(PASTA_ARTE).trim_suffix(".png")
	if not LuzPoente.tem_poente(nome):
		return ""
	if int(Sprites.art(nome).get_width() / 16) != sprite.sprite_frames.get_frame_count(sprite.animation):
		return ""
	return nome
