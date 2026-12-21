extends RefCounted
## Monta o CenarioFixo de um tema ao ar livre: onde ele comeca, a altura da base e a ordem das pecas
## que o no do fundo desenha a cada quadro (a parede da torre que chega e o celeiro).

const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")
const CenarioFixo := preload("res://scripts/cenario/parallax/cenario_fixo.gd")

enum Papel { PRINCIPAL, SEGUINTE, ANTERIOR }

var base := 0.0  # y do mundo da base do cenario
var origem := 0.0  # x do mundo do comeco da primeira tela do tema

var _papel: Papel
var _sala: Vector2
var _vista: Callable  # (canvas: CanvasItem) -> Vista
## A parede da torre fica na frente da margem (a proxima fase comeca dentro da torre).
var _parede_na_frente: bool


## camera = canto da tela agora: so conta em sala menor que a tela (menu, cutscenes), onde ela fica
## parada um pouco fora da sala. sobe = Parallax.cenario_sobe.
func _init(papel: Papel, sala: Vector2, camera: Vector2, sobe: float, vista: Callable,
		parede_na_frente: bool) -> void:
	_papel = papel
	_sala = sala
	_vista = vista
	_parede_na_frente = parede_na_frente
	var tela := Vector2(TelaJanela.TELA)
	base = (sala.y if sala.y >= tela.y else camera.y + tela.y) - sobe
	# a primeira tela de cada tema e igual ao comeco da fase dele: a do tema seguinte fica no fim da
	# sala, onde a camera para
	origem = camera.x if sala.x < tela.x else 0.0
	if papel == Papel.SEGUINTE:
		origem = sala.x - tela.x


## torre_distancia < 0 = sem torre. desenhar_parede e desenhar_celeiro: (canvas: CanvasItem) -> void.
func montar(pecas: Array, tinta: Color, torre_distancia: int, desenhar_parede: Callable,
		desenhar_celeiro: Callable) -> CenarioFixo:
	var fixo := CenarioFixo.new(tinta, base, origem, _sala.x)
	fixo.montar(pecas, torre_distancia, vista_no_nivel)
	var tem_parede := "torre_enorme" in pecas
	if tem_parede and not _parede_na_frente:
		fixo.por_continuo("ParedeDaTorre", desenhar_parede)
	fixo.montar_perto(pecas, vista_no_nivel)
	if _papel == Papel.PRINCIPAL:
		fixo.por_continuo("Celeiro", desenhar_celeiro)
	if tem_parede and _parede_na_frente:
		fixo.por_continuo("ParedeDaTorre", desenhar_parede)
	return fixo


func vista_no_nivel(canvas: CanvasItem) -> Vista:
	var v: Vista = _vista.call(canvas)
	v.prender_ao_nivel(base, origem)
	return v
