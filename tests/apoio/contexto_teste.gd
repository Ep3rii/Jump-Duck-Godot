class_name ContextoTeste
extends RefCounted
## Agrega os modulos de apoio da bateria; cada secao recebe o contexto no _init e guarda so os
## modulos que usa. O orquestrador (test_runner.gd) mantem o contexto e as secoes vivos durante
## os await (um RefCounted sem referencia seria liberado no meio da espera).

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var percurso: PercursoTeste
var torre: ConferenciaTorreTeste
var espera_chefe: EsperaChefeTeste


func _init(arvore_da_cena: SceneTree) -> void:
	arvore = arvore_da_cena
	verifica = VerificacaoTeste.new()
	comandos = ComandosTeste.new(arvore)
	mundo = MundoTeste.new(arvore, verifica, comandos)
	percurso = PercursoTeste.new(arvore, comandos, mundo)
	torre = ConferenciaTorreTeste.new(arvore, verifica, comandos, mundo)
	espera_chefe = EsperaChefeTeste.new(comandos)
