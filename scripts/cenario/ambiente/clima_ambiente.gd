class_name ClimaAmbiente
extends RefCounted
## Clima da fase (pedido 2026-12-13, ideias extras): "chuva" (chuvinha fina e inclinada no brejo),
## "temporal" (a mesma, mais cerrada e deitada pelo vento, sem relampago: fase 4, decisao do dono) ou "folhas" (folhas e gravetos levados pelo vento no alto da torre). So enfeite: nada colide.
## As gotas e folhas vivem em coordenadas da TELA (giram em volta da vista), entao a quantidade
## nao depende do tamanho da fase. Cores da Endesga 32, sem alfa (pixels cheios).

const GOTAS := 70
## Por tipo de chuva: quantas gotas, px por quadro e o risco de cada gota (inclinado como a queda).
const CHUVAS := {
	"chuva": {"gotas": GOTAS, "vel": Vector2(-1.2, 5.5), "risco": Vector2(-1.0, 4.0)},
	"temporal": {"gotas": 190, "vel": Vector2(-3.0, 8.0), "risco": Vector2(-3.0, 8.0)},
}
const COR_GOTA := Color("#8b9bb4")
const FOLHAS := 14
const FOLHA_VEL := Vector2(2.6, 0.5)
const CORES_FOLHA: Array[Color] = [Color("#3e8948"), Color("#63c74d"), Color("#b86f50"), Color("#feae34")]

var tipo: String = ""
## Gotas ou folhas: [posicao na tela (Vector2), fase (float) para o balanco].
var particulas: Array = []
var _rng := RandomNumberGenerator.new()


## tipo: "chuva", "temporal", "folhas" ou "" (sem clima). tela: tamanho da vista.
func _init(tipo_do_clima: String, tela: Vector2) -> void:
	tipo = tipo_do_clima
	_rng.seed = 1302
	var n: int = CHUVAS[tipo]["gotas"] if chove() else (FOLHAS if tipo == "folhas" else 0)
	for i in n:
		particulas.append([Vector2(_rng.randf_range(0.0, tela.x), _rng.randf_range(0.0, tela.y)),
			_rng.randf_range(0.0, TAU)])


func chove() -> bool:
	return CHUVAS.has(tipo)


## Um quadro: tudo anda e o que sai da tela volta pelo outro lado.
func atualizar(tela: Vector2) -> void:
	var vel: Vector2 = CHUVAS[tipo]["vel"] if chove() else FOLHA_VEL
	for p: Array in particulas:
		p[1] += 0.08
		var balanco := Vector2(0.0, sin(p[1]) * 0.6) if tipo == "folhas" else Vector2.ZERO
		var pos: Vector2 = p[0] + vel + balanco
		p[0] = Vector2(fposmod(pos.x, tela.x), fposmod(pos.y, tela.y))


## Desenha em 'ci' com a vista 'vista' (o canto da camera no mundo). coberto: faixa de x do mundo
## debaixo de teto, onde nada cai; aberto: se nao for ZERO, so ali cai (patio no meio da torre).
func desenhar(ci: CanvasItem, vista: Rect2, coberto := Vector2.ZERO, aberto := Vector2.ZERO) -> void:
	for i in particulas.size():
		var pos: Vector2 = vista.position + (particulas[i][0] as Vector2).floor()
		if pos.x >= coberto.x and pos.x < coberto.y:
			continue
		if aberto != Vector2.ZERO and (pos.x < aberto.x or pos.x >= aberto.y):
			continue
		if chove():
			ci.draw_line(pos, pos + CHUVAS[tipo]["risco"], COR_GOTA, 1.0)
		else:
			ci.draw_rect(Rect2(pos, Vector2(2, 1 + i % 2)), CORES_FOLHA[i % CORES_FOLHA.size()])
