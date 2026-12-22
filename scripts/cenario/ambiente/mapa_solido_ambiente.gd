class_name MapaSolidoAmbiente
extends RefCounted
## Onde ha terra/pedra solida para o Ambiente: celulas solidas (16 px, coordenadas do mundo) e
## retangulos dos blocos parados -- os bichinhos so voam no ar (nunca na frente da terra) -- e o
## estilo de chao de cada coluna da regiao do brejo (fase de transicao: cada bicho nasce
## conforme o chao embaixo dele).

## Bicho fora da tela (ainda sem lugar no ar).
const FORA := Vector2(-99999, -99999)
## Folga embaixo do ponto de nascer (o bicho nao nasce encostado no chao).
const FOLGA_DO_CHAO := Vector2(0, 4)

var _celulas := {}
var _retangulos: Array[Rect2] = []
## Comodos fechados (toca, tronco oco, casinha): tem ar, mas os bichinhos do ar livre nao entram.
var _fechadas := {}
## Coluna de 16 px (x do mundo / 16) -> Chao, so das colunas com tileset do brejo ou da grama
## umida.
var _chao_coluna := {}


func adicionar_retangulo(r: Rect2) -> void:
	_retangulos.append(r)


## Marca o bloco solido com centro em 'centro' (e a coluna dele, se o chao nao for de fazenda).
func marcar_bloco(centro: Vector2, chao: TipoAmbiente.Chao) -> void:
	_celulas[TipoAmbiente.celula_do_ponto(centro)] = true
	if chao == TipoAmbiente.Chao.GRAMA:
		return
	var col := floori(centro.x / TipoAmbiente.BLOCO)
	_chao_coluna[col] = maxi(int(_chao_coluna.get(col, TipoAmbiente.Chao.GRAMA)), int(chao))


## Fecha para os bichinhos as celulas de 16 px dentro do retangulo.
func fechar(r: Rect2) -> void:
	var de := TipoAmbiente.celula_do_ponto(r.position)
	var ate := TipoAmbiente.celula_do_ponto(r.end - Vector2.ONE)
	for x in range(de.x, ate.x + 1):
		for y in range(de.y, ate.y + 1):
			_fechadas[Vector2i(x, y)] = true


## A fase tem alguma coluna de brejo ou grama umida?
func tem_regiao_de_brejo() -> bool:
	return not _chao_coluna.is_empty()


func chao_da_coluna(col: int) -> int:
	return _chao_coluna.get(col, TipoAmbiente.Chao.GRAMA)


## Ponto dentro de terra/pedra solida?
func solido(p: Vector2) -> bool:
	if _celulas.has(TipoAmbiente.celula_do_ponto(p)):
		return true
	for r in _retangulos:
		if r.has_point(p):
			return true
	return false


## O bichinho nao passa por aqui: terra ou comodo fechado.
func barrado(p: Vector2) -> bool:
	return _fechadas.has(TipoAmbiente.celula_do_ponto(p)) or solido(p)


## Ponto de ar com folga embaixo.
func no_ar(p: Vector2) -> bool:
	return not barrado(p) and not solido(p + FOLGA_DO_CHAO)
