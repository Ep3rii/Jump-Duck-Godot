@tool
class_name ArenaChefe
extends Node2D
## Arena de chefe: transforma um trecho da fase numa "fase unica" fechada.
##
## Coloque o no em qualquer lugar da fase (a posicao do no nao importa: TODAS as coordenadas
## abaixo sao em pixels do MUNDO) e configure:
## - retangulo: a area da arena. Quando o pato entra INTEIRO nele (e ja passou dos portoes), a
##   arena fecha: a camera fica presa ao retangulo (Game.sala.camera_limit, camera.gd) e nunca mostra
##   nada fora dele, nem o que havia antes. Use um retangulo de pelo menos 384x216 (a tela);
##   se for menor, a sobra da tela vira parede em pixel art (CortinaArena) enquanto a arena esta
##   fechada.
## - tipo_portao: "fazenda" (barranco de grama que sobe do chao, lagoa do jacare) ou "torre"
##   (grade de ferro que desce do teto, torre do gaviao). Arte: tools/arte/revisao_05_chefes.py
##   (16 desenhos diferentes; as alturas sao as de PORTAO_ALTURAS em tools/arte/objetos.py).
## - portoes_entrada / portoes_saida: canto INFERIOR esquerdo de cada portao (como Block e
##   Porta). Cada portao tem 16x48 px; empilhe/enfileire varios para passagens maiores. Ponha
##   os portoes DENTRO do retangulo, encostados na borda (assim a camera presa mostra o portao
##   fechando), com o chao logo embaixo (fazenda) ou o teto/lintel logo em cima (torre).
## - chefe: o no do chefe. Quando os portoes terminam de fechar, a arena chama
##   chefe.comecar_luta(arena) (se existir) e emite ciclo.luta_comecou. A vitoria e detectada
##   pelo sinal 'defeated' do Enemy, pelo chefe sumir da arvore ou chefe.hp <= 0 (ou chame
##   ciclo.vencer(), ou ponha a arena em alvos_ao_derrotar do chefe: set_active(true)).
##
## BARREIRA INVISIVEL (arena do jacare no brejo): com portoes_invisiveis = true os portoes nao
## aparecem (nada de barranco de terra subindo) e viram uma parede invisivel de 16 px de largura
## que vai do pe do portao ate bem acima do retangulo (altura_invisivel px; 0 = ate 64 px acima do
## topo do retangulo), para o pato nao pular por cima. O resto e igual.
##
## Este no e a borda com o autoload Game e a arvore: monta os modulos de
## scripts/chefes/arena_chefe/ e chama o ciclo por quadro. Quem esta de fora usa o modulo direto
## (arena.ciclo.estado, arena.ciclo.fechada(), arena.portoes.entrada, arena.cortina.visible);
## aqui ficam so os contratos com outros objetos: o grupo "arena_chefe" com 'retangulo'
## (celeiro_fundo.gd) e set_active (alvos_ao_derrotar do Enemy, placas).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const COR_EDITOR_RETANGULO := Color(1, 0.3, 0.2)
const COR_EDITOR_ENTRADA := Color(0.3, 1, 0.3)
const COR_EDITOR_SAIDA := Color(0.3, 0.6, 1)

@export var retangulo := Rect2(0, 0, 384, 216):
	set(v):
		retangulo = v
		queue_redraw()
@export_enum("fazenda", "torre") var tipo_portao := "fazenda":
	set(v):
		tipo_portao = v
		queue_redraw()
## Canto inferior esquerdo (mundo) de cada portao de 16x48 da entrada.
@export var portoes_entrada := PackedVector2Array():
	set(v):
		portoes_entrada = v
		queue_redraw()
## Canto inferior esquerdo (mundo) de cada portao de 16x48 da saida.
@export var portoes_saida := PackedVector2Array():
	set(v):
		portoes_saida = v
		queue_redraw()
## Portoes invisiveis: parede invisivel alta no lugar do barranco/grade (ver acima).
@export var portoes_invisiveis := false:
	set(v):
		portoes_invisiveis = v
		queue_redraw()
## Altura (px) da parede invisivel a partir do pe do portao; 0 = ate 64 px acima do retangulo.
@export var altura_invisivel := 0.0
@export var chefe: NodePath
## Quadros entre a derrota do chefe e a saida comecar a abrir.
@export var espera_saida := 40
## Sala do Trono (pedido 2026-12-13): a saida so abre quando o pato pega a chave dourada que o Rei
## larga (chave_rei.gd chama chave_do_rei_pega), nao quando o Rei some.
@export var vence_pela_chave_do_rei := false
## Abre tambem a entrada depois da vitoria (padrao: ela fica fechada).
@export var reabrir_entrada := false
## Quadros da transicao suave da camera ao soltar (camera.gd).
@export var soltar_quadros := 45
## Quadros da camera deslizando para dentro do retangulo ao fechar (camera.gd). Deixe menor
## ou igual ao tempo dos portoes fecharem (PortaoArena.FECHADO * PortaoArena.PASSO = 30).
@export var fechar_quadros := 30

var portoes: PortoesArena
var cortina: CortinaArena
var ciclo: CicloArena
var _chefe_da_arena: ChefeDaArena


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	add_to_group("arena_chefe")
	_montar_modulos()
	_ligar_chefe.call_deferred()


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint():
		return
	if Game.estado.game_state != "playing":
		return
	ciclo.passo(_player())
	if ciclo.estado == "luta" and Game.partida.boss_visible:
		Game.audio.luta.mudar_nivel(CamadasLuta.nivel_da_vida(Game.partida.boss_hp, Game.partida.boss_max))


## A chave dourada do Rei foi pega (chave_rei.gd, pelo grupo "arena_chefe").
func chave_do_rei_pega() -> void:
	if vence_pela_chave_do_rei:
		ciclo.vencer()


## Para usar a arena em alvos_ao_derrotar (Enemy) ou numa placa: true = chefe vencido.
func set_active(on: bool) -> void:
	if on:
		ciclo.vencer()


# ------------------------------------------------------------------- montagem
func _montar_modulos() -> void:
	portoes = PortoesArena.new(tipo_portao, portoes_entrada, portoes_saida, portoes_invisiveis,
		altura_invisivel, retangulo)
	for g in portoes.todos():
		add_child(g)
	cortina = CortinaArena.new(retangulo, tipo_portao, Game.sala)
	add_child(cortina)
	var deteccao := DeteccaoPatoArena.new(retangulo, portoes)
	_chefe_da_arena = ChefeDaArena.new(self)
	var camera := CameraArena.new(Game.sala, self, retangulo, fechar_quadros)
	ciclo = CicloArena.new(portoes, deteccao, camera, _chefe_da_arena, cortina, Game.audio.play_sfx)
	ciclo.configurar(espera_saida, reabrir_entrada, soltar_quadros)
	_chefe_da_arena.so_pelo_gatilho = vence_pela_chave_do_rei
	# musica: a de chefe da entrada fechando ate a vitoria (ou ate o pato voltar para fora)
	ciclo.fechou.connect(Game.audio.tocar_musica.bind("chefe"))
	ciclo.vencida.connect(_volta_musica_da_fase)
	ciclo.reiniciada.connect(_volta_musica_da_fase)


func _volta_musica_da_fase() -> void:
	Game.audio.tocar_musica(ListaFases.musica_da_fase(Game.estado.current_level_name))


func _ligar_chefe() -> void:
	if chefe.is_empty():
		return
	var no := get_node_or_null(chefe)
	_chefe_da_arena.ligar(no)
	if no == null:
		var cena := owner.scene_file_path if owner != null else "?"
		push_error("ArenaChefe: chefe '%s' nao encontrado (cena %s; esperado um no no caminho do @export chefe)" % [chefe, cena])
		return
	if no.has_signal("defeated"):
		no.connect("defeated", ciclo.vencer)


func _player() -> Player:
	var p := get_tree().get_first_node_in_group("player") as Player
	if p == null or p.is_queued_for_deletion():
		return null
	return p


# ------------------------------------------------------------------- editor
func _draw() -> void:
	if not Engine.is_editor_hint():
		return
	var o := global_position
	draw_rect(Rect2(retangulo.position - o, retangulo.size), COR_EDITOR_RETANGULO, false, 1.0)
	_desenha_portoes_no_editor(portoes_entrada, COR_EDITOR_ENTRADA)
	_desenha_portoes_no_editor(portoes_saida, COR_EDITOR_SAIDA)


func _desenha_portoes_no_editor(cantos: PackedVector2Array, cor: Color) -> void:
	var o := global_position
	var tam := Sprites.PORTAO_TAM
	for c in cantos:
		var r := Rect2(c - o - Vector2(0, tam.y), tam)
		if portoes_invisiveis:
			var topo := PortoesArena.topo_invisivel(c.y, altura_invisivel, retangulo)
			r = Rect2(c.x - o.x, topo - o.y, tam.x, c.y - topo)
		draw_rect(r, cor, false, 1.0)
