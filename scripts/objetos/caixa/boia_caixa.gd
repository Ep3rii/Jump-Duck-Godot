@tool
class_name BoiaCaixa
extends RefCounted
## A caixa na agua (caixa.gd, agua.gd): qual agua a segura e o balanco do desenho. Boiando, o
## DESENHO sobe e desce 1 px inteiro (seno arredondado); a caixa (colisao) fica parada.

const BOIA_VEL := 0.07  # radianos por quadro de fisica (~1,5 s por balanco)
## A base 4 px abaixo da linha d'agua ja conta como dentro da agua.
const FUNDO_NA_AGUA := 4.0

var boiando: bool = false
var _boia_t: float = 0.0
var _corpo: CorpoCaixa
var _listar_aguas: Callable  # () -> Array: os nos do grupo "agua" (agua.gd)


func _init(corpo: CorpoCaixa, listar_aguas: Callable) -> void:
	_corpo = corpo
	_listar_aguas = listar_aguas


## Agua em que a caixa esta (agua.gd: get_rect e surface_y), ou null.
func agua_aqui() -> Node2D:
	var p := _corpo.posicao + Vector2(0, -FUNDO_NA_AGUA)
	for w in _listar_aguas.call():
		if w.get_rect().has_point(p):
			return w
	return null


## Um quadro parada (idle) com 'agua' (ou null). Devolve se o desenho precisa ser refeito.
func balancar(agua: Node2D) -> bool:
	var boiava := boiando
	boiando = agua != null
	if boiando:
		_boia_t += BOIA_VEL
		return true
	return boiava


## Deslocamento do desenho: 0 ou 1 px, so boiando parada.
func deslocamento_desenho() -> float:
	if boiando and _corpo.state == "idle":
		return roundf(0.5 + 0.5 * sin(_boia_t))
	return 0.0
