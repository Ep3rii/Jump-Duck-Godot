class_name VerificacaoTeste
extends RefCounted
## Contadores da bateria: cada check() imprime uma linha "ok" ou "FALHA" e soma num dos dois.
## O codigo de saida do Godot e o numero de falhas (ver test_runner.gd).

var passes: int = 0
var falhas: int = 0


func check(cond: bool, msg: String) -> void:
	if cond:
		passes += 1
		print("  ok    ", msg)
		return
	falhas += 1
	print("  FALHA ", msg)


func total() -> int:
	return passes + falhas
