class_name VoltaGaviaozinho
extends RefCounted
## Volta do gaviaozinho para a patrulha depois do ataque: devagar de volta ao trecho da patrulha e
## a altura do voo, passo a passo (x e depois y, cada um so se o lugar estiver livre). Se nenhum
## dos dois anda (teto, lance ou parede no caminho), refaz o rastro de tras para a frente (todo
## ele ja foi percorrido, entao esta livre) ate o ponto onde a investida comecou, que fica dentro
## da patrulha.

const COOLDOWN := 120  # depois de voltar a patrulha, quadros sem poder avistar de novo

var _corpo: CorpoGaviaozinho
var _solidos: Callable


## solidos: () -> Array (Solids.snapshot da fase).
func _init(corpo: CorpoGaviaozinho, solidos: Callable) -> void:
	_corpo = corpo
	_solidos = solidos


func passo() -> void:
	if _corpo.refaz_rastro:
		_passo_pelo_rastro()
	else:
		_passo_direto()


func _passo_direto() -> void:
	var corpo := _corpo
	var snap: Array = _solidos.call()
	var alvo_x := clampf(corpo.posicao.x, corpo.start_x - corpo.alcance, corpo.start_x + corpo.alcance)
	var antes := corpo.posicao
	var px := Vector2(move_toward(corpo.posicao.x, alvo_x, corpo.velocidade), corpo.posicao.y)
	if corpo.livre(snap, px):
		corpo.posicao = px
	var py := Vector2(corpo.posicao.x, move_toward(corpo.posicao.y, corpo.cruise_y, 0.5))
	if corpo.livre(snap, py):
		corpo.posicao = py
	if corpo.posicao.x != antes.x:
		corpo.dir = 1 if corpo.posicao.x > antes.x else -1
	corpo.anotar_rastro()
	if is_equal_approx(corpo.posicao.x, alvo_x) and absf(corpo.posicao.y - corpo.cruise_y) < 0.5:
		_fim_da_volta()
	elif corpo.posicao == antes:
		corpo.refaz_rastro = true  # preso: volta pelo caminho feito


func _passo_pelo_rastro() -> void:
	var corpo := _corpo
	if corpo.rastro.is_empty():
		_fim_da_volta()
		return
	var alvo: Vector2 = corpo.rastro.back()
	var prox := corpo.posicao.move_toward(alvo, corpo.velocidade)
	if not corpo.livre(_solidos.call(), prox):
		prox = alvo  # quina entre dois pontos do rastro: pula para o ponto (livre, <= 3 px)
	if absf(prox.x - corpo.posicao.x) > 0.01:
		corpo.dir = 1 if prox.x > corpo.posicao.x else -1
	corpo.posicao = prox
	if corpo.posicao.distance_to(alvo) < 0.01:
		corpo.rastro.pop_back()


func _fim_da_volta() -> void:
	_corpo.state = "voo"
	_corpo.refaz_rastro = false
	_corpo.rastro.clear()
	_corpo.cooldown = COOLDOWN
	_corpo.avistar = 0.0
