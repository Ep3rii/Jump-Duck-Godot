@tool
class_name PortaoTopo
extends Node2D
## Portao do topo da torre: o fim da fase 9 (fase8.tscn, "O POCO ALTO") e o comeco da fase 10
## (fase_final.tscn) sao o MESMO portao. Arte: assets/sprites/arte/portao_topo.png
## (tools/arte/revisao_30_portao.py), 16 quadros de 48x64 (FolhasPortaoTopo).
##
## modo SAIDA (fase 9): fechado ele e solido e nao ha rota por fora (a fase fecha a parede ate o
## teto em cima dele). Com a chave ele abre (ChavePortaoTopo, FolhasPortaoTopo) e o pato
## atravessa ate o meio do vao. Ali o portao conta como a saida da fase (grupo "exit", como a
## placa de saida.gd): o pato entra no estado "saindo", anda para a borda e a fase termina.
## modo ENTRADA (fase 10): comeca aberto; o pato entra andando pela borda (level.gd
## entrada_andando), sai de dentro dele e o portao fecha atras.
## Origem = meio da soleira (o pe do portao, no chao).
##
## PRIMEIRO PLANO: o portao tem duas camadas. O FUNDO (este no, z da Mecanicas) e o portao
## inteiro com o corredor em perspectiva atras das folhas. A FRENTE (FrentePortaoTopo, no filho
## "Frente") cobre o pato: ele some no escuro do portao (saida, fase 9) ou sai de dentro dele
## (entrada, fase 10).
##
## Este no e a borda com o autoload Game e a arvore: monta os modulos de
## scripts/objetos/portao_topo/ e chama as folhas por quadro. Quem esta de fora usa o modulo
## direto (portao.folhas.estado, portao.folhas.quadro(), portao.frente.muro_largura()); aqui
## ficam so os contratos com outros objetos: solido (get_rect), saida (get_mask, sentido,
## liberada), luz (luzes) e lado_frente.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")

const ARTE := "portao_topo"
const COR_RESERVA := Color("#3e2731")
## Velocidade do giro da chave no voo (quadros da chave por segundo).
const GIRO_CHAVE := 18.0

@export_enum("Saída (abre com a chave)", "Entrada (fecha atrás do pato)") var modo := 0:
	set(v):
		modo = v
		_redesenha()
## Para onde o pato atravessa (1 = direita, -1 = esquerda).
@export var direcao := 1:
	set(v):
		direcao = v
		_redesenha()
## Muro de pedra na FRENTE do pato, da ombreira (lado_frente) para fora, em px: -1 = ate a borda
## da sala (o pato some atras dele ate sair da tela), 0 = sem muro.
@export var muro_frente := -1.0:
	set(v):
		muro_frente = v
		_redesenha()

var frente: FrentePortaoTopo = null
var folhas: FolhasPortaoTopo = null  # so no jogo (no editor o desenho usa _quadro_desenho)
var _chave: ChavePortaoTopo = null


func _ready() -> void:
	_montar_frente()
	if Engine.is_editor_hint():
		return
	add_to_group("solid")
	add_to_group("portao_topo")
	add_to_group("luz")
	_montar_modulos()
	if modo == FolhasPortaoTopo.MODO_SAIDA:
		add_to_group("exit")


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	folhas.passo(get_tree().get_first_node_in_group("player") as Player)


func _process(delta: float) -> void:
	if folhas != null:
		folhas.segundos_animacao += delta
	_redesenha()


## Lado (1 direita, -1 esquerda) que fica na frente do pato: o lado "de dentro" do portao, para
## onde ele vai na saida e de onde ele vem na entrada.
func lado_frente() -> int:
	return sentido() if modo == FolhasPortaoTopo.MODO_SAIDA else -sentido()


## Luz quente no brasao fechado; aberto, o corredor clareia um pouco (luz.gd).
func luzes() -> Array:
	if folhas.aberto():
		return [[global_position + Vector2(0, -24), 40.0, Color(1.0, 0.92, 0.78), 0.6]]
	return [[global_position + Vector2(0, -44), 34.0, Color(1.0, 0.9, 0.6), 0.7]]


## Solido (solids.gd) enquanto as folhas fecham o vao.
func get_rect() -> Rect2:
	return folhas.retangulo_solido()


# ------------------------------------------------------------- saida (grupo exit)
## Sentido em que o pato sai (CaminhadaPato.comecar_saida).
func sentido() -> int:
	return 1 if direcao >= 0 else -1


## Area que conclui a fase: do meio do vao ate alem da borda da sala, no sentido da saida.
## Fechado o portao e solido, entao ninguem chega nela antes de abrir.
func get_mask() -> Rect2:
	var x := roundf(global_position.x)
	var y := roundf(global_position.y)
	var altura := FolhasPortaoTopo.ALTURA
	var longe := float(Game.sala.room_width) + 128.0
	if sentido() > 0:
		return Rect2(x - 4.0, y - altura, longe, altura + 8.0)
	return Rect2(x + 4.0 - longe, y - altura, longe, altura + 8.0)


func liberada() -> bool:
	return folhas.aberto()


# ------------------------------------------------------------------- desenho
## FUNDO (atras do pato): o portao inteiro, com o corredor em perspectiva atras das folhas.
func _draw() -> void:
	var meia := FolhasPortaoTopo.LARGURA * 0.5
	var altura := FolhasPortaoTopo.ALTURA
	if not Sprites.has_art(ARTE):
		draw_rect(Rect2(-meia, -altura, FolhasPortaoTopo.LARGURA, altura), COR_RESERVA)
		return
	Sprites.draw_art(self, ARTE, -meia, -altura, _quadro_desenho(), FolhasPortaoTopo.QUADROS)


func _redesenha() -> void:
	queue_redraw()
	if frente == null:
		return
	frente.lado = lado_frente()
	frente.muro_frente = muro_frente
	frente.queue_redraw()


## No editor: fechado (saida) ou aberto (entrada); no jogo, o quadro das folhas.
func _quadro_desenho() -> int:
	if folhas == null:
		return 0 if modo == FolhasPortaoTopo.MODO_SAIDA else FolhasPortaoTopo.QUADROS - 1
	return folhas.quadro()


## A chave so aparece voando no estado "chave" (por cima de tudo do portao).
func _desenhar_chave_voando(no: Node2D) -> void:
	if folhas == null or folhas.estado != "chave":
		return
	_chave.desenhar_no_voo(no, int(folhas.segundos_animacao * GIRO_CHAVE))


# ------------------------------------------------------------------- montagem
## A camada da frente existe tambem no editor (nao vai para a cena salva: sem owner).
func _montar_frente() -> void:
	if frente != null:
		return
	frente = FrentePortaoTopo.new(_quadro_desenho, _largura_sala, _desenhar_chave_voando)
	frente.lado = lado_frente()
	frente.muro_frente = muro_frente
	add_child(frente)


func _montar_modulos() -> void:
	_chave = ChavePortaoTopo.new(Game.partida, Game.audio, Game.legendas, _emitir_particulas,
		Engine.get_physics_frames)
	_chave.posicionar(position, global_position, sentido())
	folhas = FolhasPortaoTopo.new(modo, sentido(), position, global_position, _chave, Game.audio,
		_emitir_particulas)


func _emitir_particulas(tipo: String, pos: Vector2, qtd: int) -> void:
	Particulas.emit(get_tree(), tipo, pos, qtd)


## Largura da sala: a do jogo, ou no editor a da fase (no com room_size) acima deste.
func _largura_sala() -> float:
	if not Engine.is_editor_hint():
		return float(Game.sala.room_width)
	var n: Node = get_parent()
	while n != null:
		# no editor o Level (sem @tool) e um placeholder: so a propriedade gravada na cena responde
		if "room_size" in n:
			return float(n.room_size.x)
		n = n.get_parent()
	return 0.0
