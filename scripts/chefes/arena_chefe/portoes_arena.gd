@tool
class_name PortoesArena
extends RefCounted
## Os portoes de entrada e de saida de uma arena de chefe (arena_chefe.gd): cria cada um
## (PortaoArena) e responde por todos juntos. Quem os poe na arvore e o no da arena.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

## Sem altura_invisivel, a parede invisivel sobe ate este tanto acima do topo do retangulo.
const SOBRA_INVISIVEL := 64.0

var entrada: Array[PortaoArena] = []
var saida: Array[PortaoArena] = []


## cantos_*: canto inferior esquerdo (mundo) de cada portao de 16x48. invisiveis: parede
## invisivel alta no lugar do barranco/grade (arena do jacare no brejo).
func _init(tipo: String, cantos_entrada: PackedVector2Array, cantos_saida: PackedVector2Array,
		invisiveis: bool, altura_invisivel: float, retangulo: Rect2) -> void:
	for canto in cantos_entrada:
		entrada.append(_novo_portao(tipo, canto, invisiveis, altura_invisivel, retangulo))
	for canto in cantos_saida:
		saida.append(_novo_portao(tipo, canto, invisiveis, altura_invisivel, retangulo))


## Topo (mundo) da parede invisivel de um portao com o pe em pe_y.
static func topo_invisivel(pe_y: float, altura_invisivel: float, retangulo: Rect2) -> float:
	if altura_invisivel > 0.0:
		return pe_y - altura_invisivel
	return retangulo.position.y - SOBRA_INVISIVEL


## Entrada e saida, nessa ordem.
func todos() -> Array[PortaoArena]:
	var lista: Array[PortaoArena] = []
	lista.append_array(entrada)
	lista.append_array(saida)
	return lista


func avancar() -> void:
	for g in todos():
		g.passo()


func fechar_todos() -> void:
	for g in todos():
		g.fechar()


func abrir_todos(na_hora: bool) -> void:
	for g in todos():
		g.abrir(na_hora)


func abrir_saida() -> void:
	for g in saida:
		g.abrir()


func abrir_entrada(na_hora: bool) -> void:
	for g in entrada:
		g.abrir(na_hora)


func todos_fechados() -> bool:
	for g in todos():
		if not g.fechado():
			return false
	return true


func saida_aberta() -> bool:
	return _abertos(saida)


func entrada_aberta() -> bool:
	return _abertos(entrada)


## Algum portao (com 2 px de folga) encosta em 'mascara'?
func algum_encosta(mascara: Rect2) -> bool:
	for g in todos():
		if g.get_rect().grow(2.0).intersects(mascara):
			return true
	return false


## x medio (mundo) do meio dos portoes de entrada.
func meio_x_da_entrada() -> float:
	var soma := 0.0
	for g in entrada:
		soma += g.position.x + Sprites.PORTAO_TAM.x * 0.5
	return soma / entrada.size()


func _abertos(lista: Array[PortaoArena]) -> bool:
	for g in lista:
		if not g.aberto():
			return false
	return true


func _novo_portao(tipo: String, canto: Vector2, invisiveis: bool, altura_invisivel: float,
		retangulo: Rect2) -> PortaoArena:
	var p := PortaoArena.new(tipo, canto)
	if invisiveis:
		p.invisivel = true
		p.topo_invisivel = topo_invisivel(p.position.y, altura_invisivel, retangulo)
	return p
