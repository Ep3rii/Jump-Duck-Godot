extends RefCounted
## Horizonte pintado de cada fase ao ar livre (tools/arte/revisao_43_horizontes.py): a tira continua
## fundo/horizonte_<nome>.png (480x190, emenda dos lados) e o marco da fase, fundo/marco_<nome>.png, no
## mesmo quadro. Quem os poe no nivel e o CenarioFixo. Sem a peca no tema (menu, cutscenes) o ar livre
## continua com as serras e colinas de sempre.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const PREFIXO := "horizonte_"
const PREFIXO_DO_MARCO := "marco_"


## Arte do horizonte entre as pecas do tema ("" = nenhum, ou ainda nao importado).
static func arte_das_pecas(pecas: Array) -> String:
	for peca: String in pecas:
		if peca.begins_with(PREFIXO) and Sprites.has_art("fundo/" + peca):
			return "fundo/" + peca
	return ""


## Marco que acompanha este horizonte ("" = nenhum).
static func arte_do_marco(horizonte: String) -> String:
	var marco := horizonte.replace(PREFIXO, PREFIXO_DO_MARCO)
	return marco if Sprites.has_art(marco) else ""
