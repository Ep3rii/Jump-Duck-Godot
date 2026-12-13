class_name SecaoFloresNoChao
extends RefCounted
## Flores sempre no chao (nenhuma flutuando), em todas as fases.

const Solids := preload("res://scripts/nucleo/solids.gd")

var arvore: SceneTree
var verifica: VerificacaoTeste
var mundo: MundoTeste


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	mundo = contexto.mundo


func rodar() -> void:
	await _flores_plantadas()


func _flores_plantadas() -> void:
	print("-- flores sempre no chao (nenhuma flutuando)")
	var no_ar := []
	for lv in ["tutorial", "fase1", "fase2", "fase3", "fase4", "fase5", "fase6", "fase7", "fase8",
			"fase_final", ListaFases.LABORATORIO]:
		Game.estado.game_state = "playing"
		Game.room_goto(lv)
		await mundo.wait_level()
		verifica.check(Game.estado.current_level_name == lv, "flores: %s carregada" % lv)
		no_ar.append_array(_flores_fora_do_chao(lv))
	verifica.check(no_ar.is_empty(), "todas as flores plantadas no chao %s" % [no_ar])


## Flores da fase aberta que nao estao plantadas no chao ou que balancam.
func _flores_fora_do_chao(lv: String) -> Array:
	var soltas := []
	var snap = Solids.snapshot(arvore)
	for fl in arvore.get_nodes_in_group("flor"):
		var p: Vector2 = fl.position
		# (hits_pe: conta tambem os degraus e patamares finos, de mao unica)
		if not Solids.hits_pe(snap, Rect2(p.x - 2.0, p.y, 4.0, 1.0), p.y):
			soltas.append("%s/%s" % [lv, fl.name])
		if fl.sprite.position.y != 0.0:
			soltas.append("%s/%s balanca" % [lv, fl.name])
	return soltas
