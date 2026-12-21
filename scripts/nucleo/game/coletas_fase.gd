class_name ColetasFase
extends RefCounted
## O que ja foi coletado nesta tentativa da fase (Game.partida.coletas): cada item conta uma vez so.
## Um segundo aviso do mesmo item e recusado e, nas compilacoes de debug, registrado: e o sinal de
## sinal ligado duas vezes ou de um item que nao saiu da arvore.

## tipo ("flor", "pena") -> quantas nesta tentativa.
var _por_tipo: Dictionary[String, int] = {}
var _itens: Dictionary[int, String] = {}


## Comeco de fase (nova, recomecada ou a seguinte).
func zerar() -> void:
	_por_tipo.clear()
	_itens.clear()


## Conta o item; devolve false se ele ja tinha sido contado.
func registrar(item: Node, tipo: String) -> bool:
	var id := item.get_instance_id()
	if _itens.has(id):
		if OS.is_debug_build():
			Registro.aviso("coleta_duplicada", {"tipo": tipo, "item": item.name, "ja_contadas": quantas(tipo)})
		return false
	_itens[id] = tipo
	_por_tipo[tipo] = quantas(tipo) + 1
	return true


func quantas(tipo: String) -> int:
	return _por_tipo.get(tipo, 0)
