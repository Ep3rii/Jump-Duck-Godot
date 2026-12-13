class_name PontosMapa
extends RefCounted
## Onde fica cada fase no MAPA DA AVENTURA do menu (pedido 2026-12-13): os centros dos marcos,
## na ordem de ListaFases, lidos de assets/sprites/arte/ui/mapa_marcos.json (gravado junto com o
## desenho por tools/arte/revisao_38_mapa_aventura.py, para o mapa e os botoes nunca
## desalinharem). Px da grade de 320x180 dos menus.

const ARQUIVO := "res://assets/sprites/arte/ui/mapa_marcos.json"
const LADO_MARCO := 16

static var _pontos: Array[Vector2] = []


static func pontos() -> Array[Vector2]:
	if not _pontos.is_empty():
		return _pontos
	var texto := FileAccess.get_file_as_string(ARQUIVO)
	var dados: Variant = JSON.parse_string(texto)
	if not dados is Dictionary or not (dados as Dictionary).has("pontos"):
		push_error("mapa da aventura sem pontos: %s (esperado {\"pontos\": [[x, y], ...]})" % ARQUIVO)
		return _pontos
	for p: Array in dados["pontos"]:
		_pontos.append(Vector2(float(p[0]), float(p[1])))
	return _pontos


## Pontinhos da trilha entre os marcos (canto de cima a esquerda de cada um, 2x2).
static func trilha() -> Array[Vector2]:
	var out: Array[Vector2] = []
	var dados: Variant = JSON.parse_string(FileAccess.get_file_as_string(ARQUIVO))
	if dados is Dictionary:
		for p: Array in (dados as Dictionary).get("trilha", []):
			out.append(Vector2(float(p[0]), float(p[1])))
	return out
