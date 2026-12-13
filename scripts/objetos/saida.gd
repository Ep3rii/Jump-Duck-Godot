@tool
extends Node2D
## Saida da fase (decisao D4): a PLACA COM SETA (assets/sprites/arte/seta.png, 16 quadros de
## 20x24 balancando de leve, tools/arte/revisao_16_placa.py). As flores viram pontuacao.
## Ao passar pela placa o pato perde o controle e anda sozinho para a frente (no sentido da
## seta) ate sair da tela: a camera para no limite da sala, o relogio da fase para e, ~2-3 s
## depois, a fase termina (ver player.gd, estado "saindo"). Pato machucado ou morto nao conta.
## A origem e o pe do poste, no chao.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const ARTE := "seta"
const QUADROS := 16
const FPS := 8.0
const PE := Vector2(10, 24)  # pe do poste dentro do quadro
## Altura (px acima do pe) da area que conclui: pulando por cima da placa tambem conta.
const ALTURA := 96.0

## Para onde a seta aponta e o pato anda: 0 = automatico (para a borda da sala mais perto da
## placa), 1 = direita, 2 = esquerda.
@export_enum("Automático", "Direita", "Esquerda") var direcao := 0:
	set(v):
		direcao = v
		queue_redraw()
## Sala do Trono: a saida so leva adiante com a chave dourada do Rei (Game.progresso.chave_rei) na mao.
@export var exige_chave_rei := false
## Placa escondida: a saida continua valendo (grupo "exit", mesma area e mesmo fim de fase), so
## nao aparece nem acende luz. Para quando outra peca ja mostra a saida (o portao do topo da
## fase8.tscn). No editor ela aparece apagada, para achar o no.
@export var invisivel := false:
	set(v):
		invisivel = v
		queue_redraw()

## Legado (portal antigo): ignorado. Fica guardado (sem aparecer no inspetor) para o editor
## nao apagar o campo das cenas antigas que ainda gravam "portal = ..." ao salvar.
@export_storage var portal := ""

var _time := 0.0
var _aviso_ate := 0


func _ready() -> void:
	if not Engine.is_editor_hint():
		add_to_group("exit")
		if not invisivel:
			add_to_group("luz")


## Uma luz pequena e quente na tabua (luz.gd): nas fases escuras da torre a placa aparece de
## longe, como o portal antigo (luz.gd so acende luzes quando Parallax.usa_luzes()).
func luzes() -> Array:
	return [[global_position + Vector2(0, -16), 34.0, Color(1.0, 0.92, 0.75), 0.8]]


## Sentido em que o pato sai (1 direita, -1 esquerda).
func sentido() -> int:
	if direcao == 1:
		return 1
	if direcao == 2:
		return -1
	var largura := float(Game.sala.room_width) if not Engine.is_editor_hint() else 0.0
	if largura > 0.0 and global_position.x < largura * 0.5:
		return -1
	return 1


## Area que conclui a fase: da placa ate alem da borda da sala, no sentido da seta (passar
## pela placa, mesmo pulando, conta; voltar para tras dela nao).
func get_mask() -> Rect2:
	var x := roundf(global_position.x)
	var y := roundf(global_position.y)
	var longe := float(Game.sala.room_width) + 128.0
	if sentido() > 0:
		return Rect2(x, y - ALTURA, longe, ALTURA + 8.0)
	return Rect2(x - longe, y - ALTURA, longe, ALTURA + 8.0)


## Pode passar? (Sem a chave dourada, quando ela e exigida, uma legenda avisa.)
func liberada() -> bool:
	if exige_chave_rei and not Game.progresso.chave_rei:
		if Engine.get_physics_frames() > _aviso_ate:
			_aviso_ate = Engine.get_physics_frames() + 240
			Game.legendas.legendar(["PRIMEIRO PEGUE A CHAVE DOURADA DO REI!"], 2.6, false)
		return false
	return true


func _process(delta: float) -> void:
	if invisivel and not Engine.is_editor_hint():
		return
	_time += delta
	queue_redraw()


func _draw() -> void:
	if not Sprites.has_art(ARTE):
		return
	if invisivel and not Engine.is_editor_hint():
		return
	var q := int(_time * FPS + global_position.x * 0.13) % QUADROS
	var cor := Color(1, 1, 1, 0.35) if invisivel else Color.WHITE
	Sprites.draw_bicho(self, ARTE, q, QUADROS, PE, sentido() < 0, cor)
