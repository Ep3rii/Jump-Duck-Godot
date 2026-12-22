class_name ListaFases
extends RefCounted
## Ordem das fases do jogo. Modulo do autoload Game (Game.fases), usado pelo fluxo, pelos menus
## e pelo progresso salvo.

## Fase de testes com todas as mecanicas (nao conta progresso; so aparece em build de debug).
const LABORATORIO := "laboratorio"
## Ultima fase do jogo: a tela de fase concluida dela leva a cutscene final.
const FASE_FINAL := "fase_final"
## A porta grande que a chave dourada do Rei abre fica no fim desta fase (o HUD mostra a chave).
const FASE_DA_CHAVE_DOURADA := "fase5"

## Musica de cada fase (assets/audio/musica/<nome>.wav, tools/audio/musica.py): uma por
## ambiente (pedido 2026-12-13). Fora da lista (laboratorio, fase de testes): a da fazenda.
const MUSICAS := {"tutorial": "fazenda", "fase1": "caminho", "fase2": "brejo", "fase3": "brejo",
	"fase4": "torre_calma", "fase5": "torre", "fase6": "torre_tensa", "fase7": "torre_tensa",
	"fase8": "poco", "fase_final": "poco"}
const MUSICA_FORA_DA_LISTA := "fazenda"
## Som ambiente de cada fase (assets/audio/ambiente/<nome>.wav, tools/audio/ambiente.py). Fora
## da lista: nenhum.
const AMBIENTES := {"tutorial": "fazenda", "fase1": "fazenda", "fase2": "brejo", "fase3": "brejo",
	"fase4": "torre", "fase5": "torre", "fase6": "torre", "fase7": "vento", "fase8": "torre",
	"fase_final": "vento"}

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


static func musica_da_fase(id: String) -> String:
	return MUSICAS.get(id, MUSICA_FORA_DA_LISTA)


## Clima de cada fase (ClimaAmbiente): chuvinha no brejo, folhas ao vento no alto da torre.
const CLIMAS := {"fase2": "chuva", "fase3": "temporal", "fase5": "chuva", "fase7": "folhas", "fase_final": "folhas"}


static func clima_da_fase(id: String) -> String:
	return CLIMAS.get(id, "")


static func ambiente_da_fase(id: String) -> String:
	return AMBIENTES.get(id, "")


## Indice da fase na lista (-1 = fora dela: laboratorio, fase de testes).
func indice(id: String) -> int:
	for i in lista.size():
		if lista[i]["id"] == id:
			return i
	return -1


## Titulo da fase na troca de cena ("2. O CAMINHO"); "" fora da lista (menu, laboratorio).
func titulo(id: String) -> String:
	var i := indice(id)
	return "" if i < 0 else "%d. %s" % [i + 1, lista[i]["name"]]


## Proxima fase depois de 'id' ("" = era a ultima ou esta fora da lista).
func proxima(id: String) -> String:
	var i := indice(id)
	if i >= 0 and i + 1 < lista.size():
		return lista[i + 1]["id"]
	return ""
