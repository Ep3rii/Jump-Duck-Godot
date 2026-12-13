class_name BuqueCutsceneFinal
extends RefCounted
## O que o pato traz para a Pata na cutscene final, pelas flores colhidas na aventura
## (Pontuacao.buque_nivel): 0 nada, 1 uma flor, 2 buque pequeno, 3 buque grande. Vai na frente do
## pato ate ele entregar, depois com a Pata (segurado pela asa).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Roteiro := preload("res://scripts/cutscenes/cutscene_final/roteiro_final.gd")
const ARTE := ["", "flor_unica", "buque_pequeno", "buque_grande"]
const PIVO := Vector2(8, 15)
const ALTURA := 2.0  # pivo (pe do cabo) acima do piso
const FRENTE := 7.0  # px a frente de quem segura

var nivel: int
var _relogio: RelogioCutscene
var _pato: PatoCutsceneFinal
var _pata: PataCutsceneFinal
var _casal: CasalCutsceneFinal


func _init(nivel_buque: int, relogio: RelogioCutscene, pato: PatoCutsceneFinal,
		pata: PataCutsceneFinal, casal: CasalCutsceneFinal) -> void:
	nivel = nivel_buque
	_relogio = relogio
	_pato = pato
	_pata = pata
	_casal = casal


## Pivo do buque: na frente do pato ate ele entregar (T_ENTREGA a T_ENTREGA_FIM), depois na
## frente da Pata (olhando para o pato ate T_OLHAM_O_SOL, depois para o sol).
func posicao() -> Vector2:
	var com_pato := Vector2(floorf(_pato.x()) + FRENTE, Roteiro.FLOOR_Y - ALTURA)
	var frente := -FRENTE if _relogio.t < Roteiro.T_OLHAM_O_SOL else FRENTE
	var com_pata := Vector2(floorf(_pata.x()) + frente, Roteiro.FLOOR_Y - ALTURA)
	return com_pato.lerp(com_pata, _relogio.fase(Roteiro.T_ENTREGA, Roteiro.T_ENTREGA_FIM)).floor()


func desenhar(ci: CanvasItem, d: int) -> void:
	var t := _relogio.t
	# na tira 'give' o pato ja segura o buque
	if nivel <= 0 or t < Roteiro.T_PATO_CORRE or _pato.animacao() == "give":
		return
	var arte: String = ARTE[nivel]
	if not Sprites.has_art(arte):
		return
	var q := int(t * 12.0) % 16
	var olha_esq := t >= Roteiro.T_ENTREGA_FIM and t < Roteiro.T_OLHAM_O_SOL  # com a Pata, virado para ela
	var pos := posicao()
	if _casal.visivel():
		pos = Vector2(floorf(Roteiro.PATA_STOP_X) + FRENTE, Roteiro.FLOOR_Y - ALTURA)
	LuzPoente.desenhar_tira(ci, arte, q, 16, PIVO, olha_esq, pos, d)
