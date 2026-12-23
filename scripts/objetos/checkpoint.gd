@tool
extends Node2D
## Checkpoint INVISIVEL (pedido 2026-11-28d): ao passar por aqui, cair num perigo ou sair do
## mapa leva o pato de volta para este ponto (em vez do inicio da fase). Nada aparece no jogo:
## sem bandeira, sem animacao, sem som e sem aviso.
## Cada checkpoint so e pego UMA vez por tentativa: depois de pego, passar de novo por ele
## (inclusive voltando) nao muda nada. O ponto de volta (Game.partida.checkpoint_pos) e sempre o do
## ULTIMO checkpoint pego. Tudo zera ao recomecar a fase (a cena e recarregada e
## Game.begin_level limpa has_checkpoint).
## A origem e o ponto do chao onde o pato reaparece (o pe dele fica exatamente aqui).
## Tambem pode ser alvo de um registro (set_active): quando ele fecha o caminho de volta, o ponto de volta
## muda junto, mesmo que o pato tenha pulado por cima dos checkpoints dali.
## A arte antiga da bandeira (checkpoint.png) continua no projeto, mas nao e mais usada.

## Pego nesta tentativa da fase (nunca volta a false: a cena recarrega ao recomecar).
var pego := false


func _ready() -> void:
	add_to_group("checkpoint")


## Area que o pato precisa tocar (a mesma de quando havia a bandeira: 12x24 acima do ponto).
func get_mask() -> Rect2:
	return Rect2(roundf(position.x) - 6.0, roundf(position.y) - 24.0, 12.0, 24.0)


## Chamado pelo jogador ao encostar. Devolve true so na primeira vez (acabou de ser pego).
func activate() -> bool:
	if pego:
		return false
	pego = true
	Game.partida.set_checkpoint(position)
	return true


## Vale mesmo ja pego: o pato pode ter voltado e pegado um checkpoint do lado que o registro fecha.
func set_active(on: bool) -> void:
	if not on:
		return
	pego = true
	Game.partida.set_checkpoint(position)


## So no editor: um marcador para quem monta as fases ver onde esta o checkpoint.
func _draw() -> void:
	if not Engine.is_editor_hint():
		return
	var cor := Color(0.39, 0.78, 0.30, 0.8)
	draw_rect(Rect2(-6.0, -24.0, 12.0, 24.0), cor, false, 1.0)
	draw_line(Vector2(0, -24), Vector2(0, 0), cor, 1.0)
