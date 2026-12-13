class_name PercursoTeste
extends RefCounted
## "Robos" de percurso: andar ate uma condicao, correr pulando os buracos, pulo duplo mirando
## um ponto e BAIXO + PULO nos degraus finos.

const Solids := preload("res://scripts/nucleo/solids.gd")

var _arvore: SceneTree
var _comandos: ComandosTeste
var _mundo: MundoTeste


func _init(arvore: SceneTree, comandos: ComandosTeste, mundo: MundoTeste) -> void:
	_arvore = arvore
	_comandos = comandos
	_mundo = mundo


func grounded() -> bool:
	var p := _mundo.player()
	return Solids.hits(Solids.snapshot(_arvore), Rect2(p.position.x - 7.0, p.position.y, 15.0, 1.0))


## Corre para um lado e pula sempre que o chao acaba 'antecipa' px a frente. Para ao passar de
## stop_x (se dado) e espera pousar.
func run_and_hop(key: Key, n: int, stop_x: float = NAN, antecipa: float = 12.0) -> void:
	var d := 1.0 if key == KEY_RIGHT else -1.0
	_comandos.key_event(key, true)
	for i in n:
		var p := _mundo.player()
		if not is_nan(stop_x) and (p.position.x - stop_x) * d >= 0.0:
			break
		var ahead := Solids.hits(Solids.snapshot(_arvore),
			Rect2(p.position.x + d * antecipa, p.position.y, 2.0, 1.0))
		if grounded() and not ahead:
			_comandos.key_event(KEY_SPACE, true)
			await _comandos.frames(1)
			_comandos.key_event(KEY_SPACE, false)
		else:
			await _comandos.frames(1)
	_comandos.key_event(key, false)
	for i in 60:
		await _comandos.frames(1)
		if grounded():
			break
	await _arvore.process_frame  # a soltura (ja enviada) chega no quadro de processo
	await _comandos.frames(2)


## Pulo duplo mirando o ponto (tx, topo ty): anda para o alvo e para em cima dele.
func hop_to(tx: float, ty: float, n: int = 60) -> void:
	var held := 0
	for i in n:
		if i == 1 or i == 15:
			_comandos.key_event(KEY_SPACE, true)
		var dx := tx - _mundo.player().position.x
		var want := 0
		if absf(dx) > 2.0:
			want = 1 if dx > 0.0 else -1
		if want != held:
			_troca_direcao(held, want)
			held = want
		await _comandos.frames(1)
		if i == 1 or i == 15:
			_comandos.key_event(KEY_SPACE, false)
		if i > 20 and grounded() and absf(_mundo.player().position.y - ty) < 0.5 and want == 0:
			break
	if held != 0:
		_comandos.key_event(KEY_RIGHT if held > 0 else KEY_LEFT, false)
	await _comandos.frames(2)


## Segura uma tecla ate cond() ou n quadros. Devolve um resumo do caminho: quadros "no_ar" (sem
## chao embaixo), as camadas de lance pisadas e se ficou na frente da escada em algum momento.
func andar_ate(key: Key, cond: Callable, n: int) -> Dictionary:
	var p := _mundo.player()
	var r := {"no_ar": 0, "camadas": {}, "frente": false, "min_y": p.position.y}
	_comandos.key_event(key, true)
	for i in n:
		await _comandos.frames(1)
		if not p.colisao.place_meeting(p.position.x, p.position.y + 1.0):
			r["no_ar"] += 1
		if p.colisao.fino_camada != null:
			r["camadas"][String(p.colisao.fino_camada.name)] = true
		r["frente"] = r["frente"] or p.colisao.na_frente
		r["min_y"] = minf(r["min_y"], p.position.y)
		if cond.call():
			break
	_comandos.key_event(key, false)
	await _arvore.process_frame
	await _comandos.frames(2)
	return r


## BAIXO + PULO (segura BAIXO, toca PULO) e espera n quadros. Devolve colisao.fino_ignora logo depois.
func baixo_pulo(n: int) -> int:
	_comandos.key_event(KEY_DOWN, true)
	await _comandos.press_key(KEY_SPACE)
	var ignora: int = _mundo.player().colisao.fino_ignora
	await _comandos.frames(n)
	_comandos.key_event(KEY_DOWN, false)
	await _arvore.process_frame
	await _comandos.frames(2)
	return ignora


## Solta a direcao segurada (held) e aperta a nova (want); 0 = nenhuma.
func _troca_direcao(held: int, want: int) -> void:
	if held != 0:
		_comandos.key_event(KEY_RIGHT if held > 0 else KEY_LEFT, false)
	if want != 0:
		_comandos.key_event(KEY_RIGHT if want > 0 else KEY_LEFT, true)
