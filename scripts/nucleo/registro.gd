class_name Registro
extends RefCounted
## Registrador estruturado do jogo: cada linha e um evento com campos, nunca texto solto.
## Ex.: Registro.info("fase_concluida", {"fase": id, "tempo": t}).
## Nunca registre dados pessoais nem segredos (nada de caminhos absolutos do usuario, nomes, etc.).


static func info(evento: String, campos: Dictionary = {}) -> void:
	print(formatar("info", evento, campos))


## Problema recuperavel: aparece no depurador do Godot como aviso.
static func aviso(evento: String, campos: Dictionary = {}) -> void:
	push_warning(formatar("aviso", evento, campos))


## Falha real (algo deixou de funcionar): aparece no depurador do Godot como erro.
static func erro(evento: String, campos: Dictionary = {}) -> void:
	push_error(formatar("erro", evento, campos))


## "nivel evento {campos em JSON}": uma linha por evento, facil de filtrar com grep.
static func formatar(nivel: String, evento: String, campos: Dictionary) -> String:
	if campos.is_empty():
		return "[%s] %s" % [nivel, evento]
	return "[%s] %s %s" % [nivel, evento, JSON.stringify(campos)]
