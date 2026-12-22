@tool
class_name AguaFase
extends Node2D
## Agua em que da para nadar (Fases 2 e 3). Diferente do perigo.tscn: aqui o pato boia na
## superficie, mergulha com BAIXO e tem folego limitado. Caixas boiam; jacares vivem aqui.
## Origem no canto INFERIOR esquerdo (como o Block), tamanho em tiles de 16 px.
## Tres camadas: o no filho "Fundo" (FundoAgua: corpo do lago e raios de luz, atras de tudo), a
## superficie (SuperficieAgua, neste no) e o no filho "Veu" (VeuAgua: quadriculado por cima do
## que esta mergulhado). As cores e as pecas vem do estilo (EstiloAgua).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")

@export var tiles_w: int = 4:
	set(v):
		tiles_w = v
		queue_redraw()
@export var tiles_h: int = 3:
	set(v):
		tiles_h = v
		queue_redraw()
## Aparencia: "lago" (agua azul do lago, fases antigas) ou "brejo" (agua turva verde-oliva com
## lentilha-d'agua, bolhas e folhas boiando). So muda o desenho: boiar, mergulhar, folego,
## caixas e jacares funcionam igual.
@export_enum("lago", "brejo") var estilo := "lago":
	set(v):
		estilo = v
		_aplicar_estilo()
		queue_redraw()

const Z_FUNDO := -980  # atras de tudo, na frente do fundo da fase
const BLOCO := 16.0

## Estacas que atravessam a linha da agua: (x a partir da origem, largura), em px. A espuma, opaca, abre
## lugar para elas; o pato continua na frente.
var vaos: Array[Vector2] = []
var _time := 0.0
var _estilo := EstiloAgua.do_nome("lago")
var _fundo_agua: FundoAgua
var _veu: Node2D
var _fundo: Node2D
## true quando a arte nova do lago existe (corpo em tile + faiscas embutidas na espuma).
var _arte_nova := false
## Ultimos quadros desenhados (espuma, corpo) e tamanho do veu: so redesenha quando mudam.
var _q_espuma := -1
var _q_corpo := -1
var _tam_veu := Vector2i(-1, -1)


func _ready() -> void:
	add_to_group("agua")
	_aplicar_estilo()
	_arte_nova = Sprites.has_art(_estilo.arte_corpo)
	_fundo_agua = FundoAgua.new()
	_fundo = Node2D.new()
	_fundo.name = "Fundo"
	_fundo.z_as_relative = false
	_fundo.z_index = Z_FUNDO
	_fundo.material = _fundo_agua.material
	_aplicar_estilo()  # o material ja existe: cobertura e cor do raio do estilo
	_fundo.draw.connect(_draw_fundo)
	add_child(_fundo)
	# veu da frente (filho: desenha depois da agua, por cima do pato mergulhado)
	_veu = Node2D.new()
	_veu.name = "Veu"
	_veu.material = PixelFx.material_dither()
	_veu.draw.connect(_draw_veu)
	add_child(_veu)
	_atualiza_fundo()
	if not Engine.is_editor_hint():
		# o auto-tile da fase (AutoTileGrama, no _ready do Level) roda no _ready do pai, depois deste
		_fundo_sem_flores.call_deferred()
		_abrir_vaos.call_deferred()


func _process(delta: float) -> void:
	_time += delta
	_atualiza_fundo()
	# a espuma e o corpo trocam de quadro a 16 e 8 por segundo: so redesenha quando um deles
	# muda (na arte antiga os brilhinhos andam com o tempo, entao redesenha sempre)
	var q_espuma := int(_time * _estilo.fps_superficie)
	var q_corpo := int(_time * FundoAgua.CORPO_FPS)
	if q_espuma != _q_espuma or q_corpo != _q_corpo or not _arte_nova:
		_q_espuma = q_espuma
		_q_corpo = q_corpo
		queue_redraw()
		if _fundo != null and _arte_nova:
			_fundo.queue_redraw()  # o corpo do lago e animado


func _draw() -> void:
	SuperficieAgua.desenhar(self, _estilo, _arte_nova, _tiles(), _time, global_position.x, vaos)


func get_rect() -> Rect2:
	return Rect2(global_position.x, global_position.y - BLOCO * tiles_h,
		BLOCO * tiles_w, BLOCO * tiles_h)


func surface_y() -> float:
	return global_position.y - BLOCO * tiles_h


func _tiles() -> Vector2i:
	return Vector2i(tiles_w, tiles_h)


## Cores e nomes de arte do estilo; o material e as camadas filhas redesenham com ele.
func _aplicar_estilo() -> void:
	_estilo = EstiloAgua.do_nome(estilo)
	if _fundo_agua != null:
		_fundo_agua.aplicar_estilo(_estilo)
	if _veu != null:
		_veu.queue_redraw()
	if _fundo != null:
		_fundo.queue_redraw()


func _atualiza_fundo() -> void:
	if _fundo_agua == null:
		return
	_fundo_agua.atualizar(_time, global_position.floor(), Vector2(_tiles()) * BLOCO)
	# o veu so depende do tamanho do lago (o fundo tambem muda de tamanho junto)
	var tam := _tiles()
	if _veu != null and tam != _tam_veu:
		_tam_veu = tam
		_veu.queue_redraw()
		if _fundo != null:
			_fundo.queue_redraw()


func _draw_fundo() -> void:
	FundoAgua.desenhar(_fundo, _estilo, _arte_nova, _tiles(), _time)


func _draw_veu() -> void:
	VeuAgua.desenhar(_veu, _estilo, _arte_nova, _tiles())


func _abrir_vaos() -> void:
	if not is_inside_tree():
		return
	var espuma := Rect2(global_position.x, surface_y(), BLOCO * tiles_w, BLOCO)
	for passarela: Passarela in get_tree().get_nodes_in_group("estacas"):
		for estaca in passarela.estacas():
			var na_linha := estaca.intersection(espuma)
			if na_linha.size == Vector2(estaca.size.x, BLOCO):
				vaos.append(Vector2(estaca.position.x - global_position.x, estaca.size.x))
	vaos.sort()  # da esquerda para a direita, como a espuma se divide
	queue_redraw()


func _fundo_sem_flores() -> void:
	if not is_inside_tree():
		return
	FundoSemFloresAgua.trocar(get_tree().get_nodes_in_group("solid_tiles"), global_position, tiles_w)
