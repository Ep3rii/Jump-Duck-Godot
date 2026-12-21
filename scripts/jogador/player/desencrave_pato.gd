class_name DesencravePato
extends RefCounted
## Rede de seguranca da colisao: se um solido (caixa que caiu, plataforma, portao) ocupa o lugar do
## pato, move_x/move_y nunca o soltam, porque toda posicao vizinha tambem "bate". Aqui ele sai para o
## lugar livre mais perto; sem lugar, a resposta e sempre a mesma: a caixa volta para onde comecou
## ou, se nao for caixa, ele perde uma vida e reaparece. Nunca fica preso.

const Solids := preload("res://scripts/nucleo/solids.gd")

## Alcance da busca (px): uma caixa tem 16 e o pato 15, entao 24 passa de qualquer uma sozinha.
const ALCANCE := 24
## Ordem de desempate na mesma distancia: para os lados, para cima e so entao para baixo.
const DIRECOES: Array[Vector2] = [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]

enum Resultado { LIVRE, MOVEU, DEVOLVEU_CAIXA, PERDEU_VIDA }

var _corpo: CorpoPato
var _colisao: ColisaoPato
var _reaparecer: Callable  # (perde_vida: bool) -> void


func _init(corpo: CorpoPato, colisao: ColisaoPato, reaparecer: Callable) -> void:
	_corpo = corpo
	_colisao = colisao
	_reaparecer = reaparecer


## Um quadro, antes de o pato andar.
func verificar() -> Resultado:
	if not _bate(Vector2.ZERO):
		return Resultado.LIVRE
	var desvio := _menor_desvio()
	if desvio != Vector2.INF:
		_corpo.posicao = _corpo.posicao.round() + desvio
		_corpo.spdv = 0.0
		Registro.info("pato_desencravado", {"desvio": [desvio.x, desvio.y], "onde": _onde()})
		return Resultado.MOVEU
	return _abrir_espaco()


func _bate(desvio: Vector2) -> bool:
	return Solids.hits(_colisao.solidos, _mascara(desvio))


func _mascara(desvio: Vector2) -> Rect2:
	var pos := _corpo.posicao + desvio
	return _colisao.mascara(pos.x, pos.y)


## O menor passo (px) que deixa o pato livre, ou INF.
func _menor_desvio() -> Vector2:
	for passo in range(1, ALCANCE + 1):
		for direcao in DIRECOES:
			if not _bate(direcao * passo):
				return direcao * passo
	return Vector2.INF


## Sem lugar em volta: tira a caixa que esta em cima dele ou, sem caixa, volta ao checkpoint.
func _abrir_espaco() -> Resultado:
	for solido: Node in _colisao.solidos[0]:
		var caixa := solido as Caixa
		if caixa != null and _mascara(Vector2.ZERO).intersects(caixa.get_rect()):
			Registro.aviso("caixa_devolvida_do_pato_preso", {"caixa": caixa.name, "onde": _onde()})
			caixa.reset_to_start()
			return Resultado.DEVOLVEU_CAIXA
	Registro.aviso("pato_preso_sem_saida", {"onde": _onde()})
	_reaparecer.call(true)
	return Resultado.PERDEU_VIDA


func _onde() -> Array[float]:
	return [_corpo.posicao.x, _corpo.posicao.y]
