class_name LayoutToque
extends RefCounted
## Onde ficam os controles de toque na tela de 384x216 e que acao cada ponto aperta: o
## direcional (canto inferior esquerdo, 8 direcoes), o pulo (A) e o pegar/arremessar (B) no canto
## inferior direito e a pausa em cima, no meio.

const DPAD_C := Vector2(42, 172)  # centro do direcional
const DPAD_BRACO := 13  # do centro ate o fim de cada braco
const DPAD_LARG := 9  # meia largura do braco
const DPAD_ZONA := Rect2(0, 96, 128, 120)  # onde um toque novo pega o direcional
const DPAD_MORTO := 4.0  # zona morta no centro (px)

const PULO_C := Vector2(354, 182)
const PULO_R := 15
const PEGA_C := Vector2(318, 194)
const PEGA_R := 11
const BOTOES_ZONA := Rect2(272, 132, 112, 84)  # toque novo aqui vai para o botao mais perto
const PAUSA := Rect2(185, 3, 14, 14)
const FOLGA := 8.0  # escorregar ate essa distancia para fora ainda segura o botao

## Acoes dos bracos do direcional.
const DIRECOES: Array[String] = ["left", "right", "up", "down"]


## Onde um toque novo cai: "dpad", "pulo", "pega", "pausa" ou "" (fora dos controles).
static func zona_em(p: Vector2) -> String:
	if PAUSA.grow(4).has_point(p):
		return "pausa"
	if DPAD_ZONA.has_point(p):
		return "dpad"
	if BOTOES_ZONA.has_point(p) or p.distance_to(PULO_C) <= PULO_R + 4 \
			or p.distance_to(PEGA_C) <= PEGA_R + 4:
		var dp := p.distance_to(PULO_C) - PULO_R
		var dg := p.distance_to(PEGA_C) - PEGA_R
		return "pulo" if dp <= dg else "pega"
	return ""


## Marca em 'acoes' o que um dedo da zona 'zona', agora em 'p', quer apertado.
static func marca_acoes_do_dedo(zona: String, p: Vector2, acoes: Dictionary) -> void:
	match zona:
		"dpad":
			_marca_direcoes(p - DPAD_C, acoes)
		"pulo":
			_marca_se(p.distance_to(PULO_C) <= PULO_R + FOLGA, "jump", acoes)
		"pega":
			_marca_se(p.distance_to(PEGA_C) <= PEGA_R + FOLGA, "grab", acoes)
		"pausa":
			_marca_se(PAUSA.grow(FOLGA).has_point(p), "pause", acoes)


## O dedo ainda segura o botao (dentro dele ou escorregado ate FOLGA px para fora)?
static func _marca_se(segura: bool, acao: String, acoes: Dictionary) -> void:
	if segura:
		acoes[acao] = true


## 8 direcoes: setores de 45 graus centrados nos eixos e nas diagonais ('v' = dedo - centro).
static func _marca_direcoes(v: Vector2, acoes: Dictionary) -> void:
	if v.length() < DPAD_MORTO:
		return
	var setor := posmod(roundi(v.angle() / (PI / 4.0)), 8)
	if setor in [7, 0, 1]:
		acoes["right"] = true
	if setor in [3, 4, 5]:
		acoes["left"] = true
	if setor in [1, 2, 3]:
		acoes["down"] = true
	if setor in [5, 6, 7]:
		acoes["up"] = true
