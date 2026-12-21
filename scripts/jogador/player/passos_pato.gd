class_name PassosPato
extends RefCounted
## Quando o pato pisa e em que chao: um passo a cada PASSO_PX andados (correndo da um a cada 15
## quadros, junto com a tira de corrida) e um mais forte ao pousar de uma queda. Vale tambem quando
## ele anda sozinho (entrada, saida e cenas).
##
## O chao vem do que esta embaixo do pe: um objeto solido com som_do_chao() (tronco, caixa,
## plataforma) ou, nos blocos, o nome da textura do tileset e a linha do tapete.

const PASSO_PX := 30.0
## Mais que isto num quadro nao e andar: reapareceu ou foi levado para outro lugar.
const SALTO_PX := 8.0
const QUEDA_COM_SOM_PX := 10.0
const LINHA_DO_TAPETE := 11  # linha do tileset de pedra com o piso de tapete
const EMBAIXO_DO_PE: Array[float] = [0.0, -5.0, 5.0]
const CHAO_PADRAO := "grama"

var _corpo: CorpoPato
var _colisao: ColisaoPato
var _passo: Callable  # (chao: String) -> void
var _pouso: Callable  # (chao: String) -> void
var _andado := PASSO_PX * 0.5  # o primeiro passo sai logo
var _x_antes := NAN
var _no_ar_desde := NAN  # y mais alto desde que saiu do chao


func _init(corpo: CorpoPato, colisao: ColisaoPato, passo: Callable, pouso: Callable) -> void:
	_corpo = corpo
	_colisao = colisao
	_passo = passo
	_pouso = pouso


## Um quadro, depois de o pato se mover. andando: ele mexe as pernas (e nao so e levado).
func verificar(andando: bool) -> void:
	var pos := _corpo.posicao
	var andou := 0.0 if is_nan(_x_antes) else absf(pos.x - _x_antes)
	_x_antes = pos.x
	if _corpo.swim != "none":
		_no_ar_desde = NAN
		return
	if not _colisao.no_chao():
		_no_ar_desde = pos.y if is_nan(_no_ar_desde) else minf(_no_ar_desde, pos.y)
		return
	var queda := 0.0 if is_nan(_no_ar_desde) else pos.y - _no_ar_desde
	_no_ar_desde = NAN
	if queda > QUEDA_COM_SOM_PX:
		_andado = 0.0
		_pouso.call(chao_embaixo(_colisao.solidos, pos))
		return
	if not andando or andou > SALTO_PX:
		_andado = PASSO_PX * 0.5
		return
	_andado += andou
	if _andado >= PASSO_PX:
		_andado -= PASSO_PX
		_passo.call(chao_embaixo(_colisao.solidos, pos))


## Nome do chao (SomPassos.CHAOS) embaixo de 'pe'. solidos = Solids.snapshot.
static func chao_embaixo(solidos: Array, pe: Vector2) -> String:
	for dx in EMBAIXO_DO_PE:
		var ponto := pe + Vector2(dx, 2.0)
		var chao := _chao_do_objeto(solidos[0], ponto)
		if chao.is_empty():
			chao = _chao_dos_blocos(solidos[1], ponto)
		if not chao.is_empty():
			return chao
	return CHAO_PADRAO


static func _chao_do_objeto(objetos: Array, ponto: Vector2) -> String:
	for no: Node in objetos:
		if no.has_method("som_do_chao") and (no.get_rect() as Rect2).grow(1.0).has_point(ponto):
			return no.som_do_chao()
	return ""


static func _chao_dos_blocos(camadas: Array, ponto: Vector2) -> String:
	for camada: TileMapLayer in camadas:
		var celula := camada.local_to_map(camada.to_local(ponto))
		if camada.get_cell_source_id(celula) < 0:
			continue
		var textura := TilesetCamada.caminho_textura(camada)
		if textura.contains("pedra"):
			return "tapete" if camada.get_cell_atlas_coords(celula).y == LINHA_DO_TAPETE else "pedra"
		return "lama" if textura.contains("brejo") else CHAO_PADRAO
	return ""
