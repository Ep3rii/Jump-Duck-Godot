extends Node2D
## Pena dourada secreta (ideias extras de 2026-12-13): uma por fase, escondida atras de uma
## ParedeFalsa. Pegar mostra a faixa com as penas DESTA fase (FaixaPenaUi) e grava no save
## (Game.progresso.penas); com as penas de todas as fases o pato ganha o chapeu (ArtePato desenha
## chapeu_pato.png na cabeca). Ja pega em outra visita: aparece apagada (quadriculado).
## Arte: assets/sprites/arte/pena_dourada.png (16 quadros de 16x16 girando, tools/arte/
## revisao_40_ideias.py). Origem = meio da base (no chao).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")
const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")

const ARTE := "pena_dourada"
const FPS := 12.0
const ALFA_JA_PEGA := 0.4

var _t := 0.0
var _fase := ""


func _ready() -> void:
	add_to_group("item")
	add_to_group("pena_dourada")
	add_to_group("luz")
	var level := get_tree().current_scene
	_fase = String(level.get("level_id")) if level != null and "level_id" in level else ""
	if Game.progresso.tem_pena(_fase):
		material = PixelFx.material_dither()
		modulate.a = ALFA_JA_PEGA


func luzes() -> Array:
	return [[global_position + Vector2(0, -8), 26.0, Color(1.0, 0.95, 0.6), 0.9]]


func get_mask() -> Rect2:
	return Rect2(roundf(position.x) - 6.0, roundf(position.y) - 14.0, 12.0, 14.0)


## Duas contas separadas: a da fase (Partida.penas_pegas, do zero a cada entrada), que a interface
## mostra, e a da aventura (ProgressoSalvo.penas), so para o mapa, o album e o chapeu.
func collect(pato: Player) -> void:
	if not Game.partida.coletas.registrar(self, "pena"):
		return
	Particulas.emit(get_tree(), "brilho", position + Vector2(0, -8), 18)
	Game.audio.play_sfx("key")
	queue_free()
	if _fase.is_empty():
		return  # cena sem level_id (laboratorio, testes): nao ha o que guardar
	var nova := Game.progresso.registrar_pena(_fase)
	Registro.info("pena_encontrada", {"fase": _fase, "nova": nova, "pegas": Game.partida.penas_pegas()})
	Game.partida.pena_encontrada.emit(Game.partida.penas_pegas(), Game.partida.total_penas)
	if nova and Game.progresso.tem_chapeu(Chapeus.EXPLORADOR):
		pato.arte.vestir_chapeu(Chapeus.dados(Game.progresso.chapeu_vestido()))
		Game.legendas.legendar(["TODAS AS PENAS! O PATO GANHOU UM CHAPÉU!"], 2.6, false)


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	if not Sprites.has_art(ARTE):
		return
	var bob := floorf(sin(_t * 3.0) * 1.5)
	Sprites.draw_art(self, ARTE, -8.0, -16.0 + bob, int(_t * FPS) % 16, 16)
