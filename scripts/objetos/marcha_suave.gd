class_name MarchaSuave
extends RefCounted
## Anda num trilho de uma dimensao acelerando na saida e freando na chegada (pedido do dono de 2026-12-24:
## plataformas suaves). Chega EXATAMENTE no alvo: a plataforma so espera e vira, e o balde da bica so
## enche, com o valor igual ao da ponta. Nunca passa das pontas, nem quando muda de ideia no caminho.

const QUASE := 0.001  # px: resto de ponto flutuante, que deixaria a peca na ponta ainda "andando"

var _quadros_de_rampa: float  # de parada ate a velocidade cheia
var _pontas: Vector2  # x = menor valor, y = maior valor
var _velocidade := 0.0


func _init(quadros_de_rampa: int, ponta_a: float, ponta_b: float) -> void:
	_quadros_de_rampa = maxf(quadros_de_rampa, 1.0)
	_pontas = Vector2(minf(ponta_a, ponta_b), maxf(ponta_a, ponta_b))


func parada() -> bool:
	return _velocidade == 0.0


## Algo no caminho: para na hora.
func travar() -> void:
	_velocidade = 0.0


## Um quadro, de 'onde' para 'alvo' (alvo igual a onde = ir freando ate parar). Devolve o novo lugar.
func passo(onde: float, alvo: float, velocidade_max: float) -> float:
	var aceleracao := velocidade_max / _quadros_de_rampa
	var falta := alvo - onde
	# a maior velocidade que ainda freia ate o alvo, contada quadro a quadro: com a formula de tempo continuo
	# (raiz de 2ad) sobrava velocidade e a chegada dava um tranco
	var freio := (sqrt(aceleracao * aceleracao + 8.0 * aceleracao * absf(falta)) - aceleracao) * 0.5
	var pedida := signf(falta) * minf(velocidade_max, freio)
	_velocidade = move_toward(_velocidade, pedida, aceleracao)
	if falta != 0.0 and signf(_velocidade) == signf(falta) and absf(falta) <= absf(_velocidade) + QUASE:
		travar()
		return alvo
	var novo := clampf(onde + _velocidade, _pontas.x, _pontas.y)
	if novo != onde + _velocidade:
		travar()
	return novo
