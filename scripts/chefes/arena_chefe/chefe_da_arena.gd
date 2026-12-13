class_name ChefeDaArena
extends RefCounted
## O chefe ligado a arena (arena_chefe.gd). O contrato e por nome, de proposito: o chefe pode
## ser o gaviao, o jacare ou o chefe de mentira dos testes, sem classe em comum. Usa, se
## existirem: comecar_luta(arena), reiniciar_luta() e a vida em 'hp'. A vitoria tambem vem do
## sinal 'defeated' (ligado pelo no da arena) ou do chefe sumir da arvore.

var _chefe: Node = null
var _tem_chefe: bool = false
var _derrotado: bool = false
## A vitoria so vem de fora (vencer(), ex.: a chave do Rei pega), nunca do chefe sumir ou do hp.
var so_pelo_gatilho: bool = false
## So a identidade da arena: e o argumento de comecar_luta(arena).
var _arena: Node


func _init(arena: Node) -> void:
	_arena = arena


## no: o chefe achado pelo caminho do @export (null = nao achado: a arena nunca e vencida
## sozinha, so por vencer()).
func ligar(no: Node) -> void:
	_chefe = no
	_tem_chefe = no != null


func marcar_derrotado() -> void:
	_derrotado = true


func avisar_comeco() -> void:
	if _chefe != null and is_instance_valid(_chefe) and _chefe.has_method("comecar_luta"):
		_chefe.comecar_luta(_arena)


func avisar_reinicio() -> void:
	if _chefe != null and is_instance_valid(_chefe) and _chefe.has_method("reiniciar_luta"):
		_chefe.reiniciar_luta()


func derrotado() -> bool:
	if _derrotado or so_pelo_gatilho:
		return _derrotado
	if not _tem_chefe:
		return false
	if _chefe == null or not is_instance_valid(_chefe) or _chefe.is_queued_for_deletion():
		return true
	return "hp" in _chefe and _chefe.hp <= 0
