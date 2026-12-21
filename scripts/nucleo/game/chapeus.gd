class_name Chapeus
extends RefCounted
## Chapeus do pato: um premio por conquista (pedido 2026-12-21; o das penas douradas ja existia).
## So regras puras sobre o progresso; quem guarda o escolhido e o ProgressoSalvo, quem desenha e
## o ArtePato, e a escolha e feita no ALBUM DO PATO.

const EXPLORADOR := "explorador"
const CORREDOR := "corredor"
const CAVALEIRO := "cavaleiro"
const FLORES := "flores"

## 'como' = o que falta fazer (dica do album). 'pos' = canto de cima a esquerda em relacao aos
## pes do pato, olhando para a direita.
const LISTA: Array[Dictionary] = [
	{"id": EXPLORADOR, "nome": "CHAPÉU DE EXPLORADOR", "como": "ACHE TODAS AS PENAS DOURADAS",
		"arte": "chapeu_pato", "pos": Vector2(-3, -19)},
	{"id": CORREDOR, "nome": "BONÉ DE CORREDOR", "como": "GANHE TODAS AS MEDALHAS DE TEMPO",
		"arte": "chapeu_corredor", "pos": Vector2(-4, -21)},
	{"id": CAVALEIRO, "nome": "ELMO DE CAVALEIRO", "como": "VENÇA TODAS AS FASES SEM SE MACHUCAR",
		"arte": "chapeu_cavaleiro", "pos": Vector2(-4, -21)},
	{"id": FLORES, "nome": "COROA DE FLORES", "como": "COLHA TODAS AS FLORES",
		"arte": "chapeu_flores", "pos": Vector2(-4, -21)},
]


static func dados(id: String) -> Dictionary:
	for c: Dictionary in LISTA:
		if c["id"] == id:
			return c
	return {}


## Ids dos chapeus ganhos, na ordem da LISTA. fases = lista de fases; penas e recordes por id.
static func ganhos(fases: Array, penas: Dictionary, recordes: Dictionary) -> Array[String]:
	var out: Array[String] = []
	if fases.is_empty():
		return out
	if fases.all(func(f: Dictionary) -> bool: return penas.has(f["id"])):
		out.append(EXPLORADOR)
	if _em_todas(fases, recordes, func(r: Dictionary) -> bool: return bool(r.get("medalha", false))):
		out.append(CORREDOR)
	if _em_todas(fases, recordes, func(r: Dictionary) -> bool: return bool(r.get("ileso", false))):
		out.append(CAVALEIRO)
	if _em_todas(fases, recordes, _todas_as_flores):
		out.append(FLORES)
	return out


static func _em_todas(fases: Array, recordes: Dictionary, regra: Callable) -> bool:
	return fases.all(func(f: Dictionary) -> bool:
		return recordes.has(f["id"]) and regra.call(recordes[f["id"]]))


static func _todas_as_flores(recorde: Dictionary) -> bool:
	return recorde.has("flores_total") and int(recorde.get("flores", 0)) >= int(recorde["flores_total"])
