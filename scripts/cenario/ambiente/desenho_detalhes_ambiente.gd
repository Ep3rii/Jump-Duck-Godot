class_name DesenhoDetalhesAmbiente
extends RefCounted
## Desenho dos detalhes do chao e do teto (DetalhesChaoAmbiente) com a arte 1:1: decalques_chao
## (tools/arte/revisao_12_ambiente.py) e decalques_brejo (revisao_23_brejo_decoracao.py). Sem a
## arte, cai no desenho em codigo de ReservaDetalhesAmbiente.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

## decalques_chao: linhas DEC_* (tufo e flor com a base em (4,7), musgo pendurado com o topo em
## (4,0); a linha DEC_ESTATICOS tem quadros unicos).
const ART_DECALQUES := "ambiente/decalques_chao"
const DEC_TUFO_BAIXO := 0
const DEC_TUFO_ALTO := 1
const DEC_FLOR := 2  # 2..5: branca, amarela, rosa, roxa (a mesma ordem de PETALS)
const DEC_MUSGO_CURTO := 6
const DEC_MUSGO_LONGO := 7
const DEC_ESTATICOS := 8  # quadro 0 pedrinha, 1 entulho, 2 teia (canto esquerdo), 3 musgo de chao
## Quadro fixo da linha DEC_ESTATICOS de cada detalhe parado.
const ESTATICOS_CHAO := {"pedrinha": 0, "entulho": 1, "musgo": 3}
const QUADRO_TEIA := 2
## decalques_brejo: linha 0 capim ralo, 1 broto de junco, 2 estaticos (base em (4,7)).
const ART_DECALQUES_BREJO := "ambiente/decalques_brejo"
## Detalhe do brejo -> [linha, quadro fixo (-1 = animado), espelha nos hashes impares, desvio y].
const DECALQUES_BREJO := {
	"capim": [0, -1, true, 0.0],
	"broto": [1, -1, true, 0.0],
	"cogumelo": [2, 0, false, 0.0],
	"poca": [2, 1, false, 1.0],
	"raiz": [2, 2, true, 0.0],
	"pedra_molhada": [2, 3, false, 0.0],
}
## Ritmo dos decalques (quadros por segundo): devagar.
const FPS_CHAO := 10.0
const CORES_DE_FLOR := 4
## Da base do detalhe (no chao) ao canto do quadro de 8x8.
const BASE_DO_QUADRO := Vector2(4, 8)

var _arte_chao := false
var _arte_brejo := false
## Detalhe do chao (fora do brejo) -> desenhador com a arte (canvas, p, h, q).
var _artes := {}


func _init() -> void:
	_arte_chao = Sprites.has_art(ART_DECALQUES)
	_arte_brejo = Sprites.has_art(ART_DECALQUES_BREJO)
	_artes = {"tufo": _arte_tufo, "flor": _arte_flor, "pedrinha": _arte_estatica,
		"entulho": _arte_estatica, "musgo": _arte_estatica, "teia": _arte_teia,
		"musgo_pendurado": _arte_musgo_pendurado}


## Desenha no 'canvas' os detalhes de 'lista' ([pos, tipo, semente]) que caem na vista.
func desenhar(canvas: CanvasItem, vista: Rect2, lista: Array[Array], tempo: float) -> void:
	for d in lista:
		var p: Vector2 = d[0]
		if not vista.has_point(p):
			continue
		var kind: String = d[1]
		var h: int = d[2]
		if _desenhar_com_arte(canvas, p, kind, h, tempo):
			continue
		ReservaDetalhesAmbiente.desenhar(canvas, p, kind, h, tempo)


## Decalque da arte; devolve false se a arte falta.
func _desenhar_com_arte(canvas: CanvasItem, p: Vector2, kind: String, h: int, tempo: float) -> bool:
	if not _arte_chao:
		return false
	var q := int(tempo * FPS_CHAO) + h  # fase por posicao (o vento nao bate igual em todos)
	if DECALQUES_BREJO.has(kind):
		return _arte_do_brejo(canvas, p, kind, h, q)
	var desenhador: Callable = _artes.get(kind, Callable())
	if not desenhador.is_valid():
		return false
	desenhador.call(canvas, p, kind, h, q)
	return true


func _arte_do_brejo(canvas: CanvasItem, p: Vector2, kind: String, h: int, q: int) -> bool:
	if not _arte_brejo:
		return false
	var dec: Array = DECALQUES_BREJO[kind]
	var quadro: int = q if int(dec[1]) < 0 else int(dec[1])
	var espelha: bool = dec[2] and h % 2 == 1
	QuadroAmbiente.desenhar(canvas, ART_DECALQUES_BREJO, dec[0], quadro,
		_base(p) + Vector2(0.0, dec[3]), espelha)
	return true


static func _base(p: Vector2) -> Vector2:
	return p.floor() - BASE_DO_QUADRO


func _arte_tufo(canvas: CanvasItem, p: Vector2, _kind: String, h: int, q: int) -> void:
	QuadroAmbiente.desenhar(canvas, ART_DECALQUES, DEC_TUFO_ALTO if h % 3 == 2 else DEC_TUFO_BAIXO,
		q, _base(p))


func _arte_flor(canvas: CanvasItem, p: Vector2, _kind: String, h: int, q: int) -> void:
	QuadroAmbiente.desenhar(canvas, ART_DECALQUES, DEC_FLOR + h % CORES_DE_FLOR, q, _base(p))


func _arte_estatica(canvas: CanvasItem, p: Vector2, kind: String, _h: int, _q: int) -> void:
	QuadroAmbiente.desenhar(canvas, ART_DECALQUES, DEC_ESTATICOS, ESTATICOS_CHAO[kind], _base(p))


## Canto esquerdo ou direito do bloco de ar (h = 1: direito, espelhada).
func _arte_teia(canvas: CanvasItem, p: Vector2, _kind: String, h: int, _q: int) -> void:
	var direita := h == 1
	QuadroAmbiente.desenhar(canvas, ART_DECALQUES, DEC_ESTATICOS, QUADRO_TEIA,
		p.floor() + Vector2(8.0 if direita else 0.0, 0.0), direita)


## Topo (4,0) do quadro preso no teto, onde ficavam os fios do desenho antigo.
func _arte_musgo_pendurado(canvas: CanvasItem, p: Vector2, _kind: String, h: int, q: int) -> void:
	var longo := h % 6 >= 3
	QuadroAmbiente.desenhar(canvas, ART_DECALQUES, DEC_MUSGO_LONGO if longo else DEC_MUSGO_CURTO, q,
		p.floor() + Vector2(2, 0))
