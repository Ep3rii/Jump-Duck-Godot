extends RefCounted
## Horizonte pintado de cada fase ao ar livre (fundo/horizonte_<nome>.png, 480x190, de
## tools/arte/revisao_43_horizontes.py): um quadro so, com o marco da fase, parado na tela e
## encostado na base dela, no lugar das montanhas e das colinas de longe. Sem a peca no tema
## (menu, cutscenes) o ceu aberto continua com as tiras de sempre.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")

const PREFIXO := "horizonte_"


## Arte do horizonte entre as pecas do tema ("" = nenhum, ou ainda nao importado).
static func arte_das_pecas(pecas: Array) -> String:
	for peca: String in pecas:
		if peca.begins_with(PREFIXO) and Sprites.has_art("fundo/" + peca):
			return "fundo/" + peca
	return ""


## Centrado na tela: numa vista mais estreita que a pintura aparece o meio dela.
static func desenhar(v: Vista, arte: String, cor: Color) -> void:
	var tam := Sprites.art_size(arte)
	Sprites.draw_art(v.canvas, arte, Vista.grade(v.x + (v.largura - tam.x) * 0.5),
		Vista.grade(v.y + v.altura - tam.y), 0, 1, cor)
