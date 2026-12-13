class_name ListaFases
extends RefCounted
## Ordem das fases do jogo. Modulo do autoload Game (Game.fases), usado pelo fluxo, pelos menus
## e pelo progresso salvo.

## Fase de testes com todas as mecanicas (nao conta progresso; so aparece em build de debug).
const LABORATORIO := "laboratorio"
## Ultima fase do jogo: a tela de fase concluida dela leva a cutscene final.
const FASE_FINAL := "fase_final"

## "id" = caminho da cena a partir de res://scenes/ (sem .tscn); "name" = nome nas telas.
## (E "var" so para os testes trocarem pela fase de testes.)
## Para adicionar uma fase: crie a cena (ver README) e acrescente uma linha aqui.
var lista: Array = [
	{"id": "tutorial", "name": "A FAZENDA"},        # tutorial
	{"id": "fase1", "name": "O CAMINHO"},
	{"id": "fase2", "name": "O BREJO"},
	{"id": "fase3", "name": "O JACARÉ GIGANTE"},
	{"id": "fase4", "name": "O CORREDOR DO REI"},
	{"id": "fase5", "name": "A SALA DO TRONO"},
	{"id": "fase6", "name": "A ESCADARIA"},
	{"id": "fase7", "name": "VENTO FORTE"},
	{"id": "fase8", "name": "O POÇO ALTO"},
	{"id": "fase_final", "name": "O TOPO DA TORRE"},
]


## Indice da fase na lista (-1 = fora dela: laboratorio, fase de testes).
func indice(id: String) -> int:
	for i in lista.size():
		if lista[i]["id"] == id:
			return i
	return -1


## Proxima fase depois de 'id' ("" = era a ultima ou esta fora da lista).
func proxima(id: String) -> String:
	var i := indice(id)
	if i >= 0 and i + 1 < lista.size():
		return lista[i + 1]["id"]
	return ""
