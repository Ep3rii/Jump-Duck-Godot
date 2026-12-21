extends Node
## Autoload "Game" (o obj_game_manager do GameMaker). Cria os modulos de scripts/nucleo/game/,
## injeta em cada um so o que ele usa e os expoe como propriedades tipadas: fases, UI e testes
## usam o modulo direto (Game.estado.game_state, Game.partida.player_lives, Game.audio.play_sfx).
## Aqui ficam so o ciclo de vida (_ready, entrada, quadro de fisica) e o fluxo entre menus,
## cutscenes e fases (o desenho dos menus e do HUD fica em InterfaceJogo, scripts/interface/ui.gd).

const Sfx := preload("res://scripts/nucleo/sfx.gd")

const ENDING_SCENE := "cutscene_final"
## Cutscene do comeco (o Rei Gaviao leva a Pata): abre o jogo novo e termina no tutorial.
const INTRO_SCENE := "cutscene_inicial"
## Camadas de CanvasLayer: menus/HUD, controles de toque acima deles e o fade acima de tudo.
const CAMADA_UI := 10
const CAMADA_TOQUE := 15
const CAMADA_FADE := 20

## Onde o jogo esta (menu, fase, pausa...), a selecao dos menus e a pausa da arvore.
var estado: EstadoJogo
## Vidas, flores, relogio, pontos, checkpoint, chaves, folego e chefe da partida.
var partida := Partida.new()
## Tamanho da sala atual e a vista da camera.
var sala := SalaAtual.new()
var fases := ListaFases.new()
var audio := AudioJogo.new()
var progresso: ProgressoSalvo
var mapa_teclas := MapaTeclas.new()
var config: Configuracoes
## CONTROLES esperando a tecla nova.
var espera_tecla: EsperaTecla
var legendas: FilaLegendas
var layout_menus: LayoutMenus
var acoes_menu: AcoesMenu
## Troca de cena (maquina de estados, fade e titulo da fase).
var transicao: TransicaoSalas
## Menus e HUD desenhados (relogio_ms troca o relogio das animacoes nas capturas).
var ui: InterfaceJogo = null
var toque: ControlesToque = null  # controles de toque na tela

var _tela := TelaJanela.new()
var _navegacao: NavegacaoMenu
var _fade := CortinaFade.new()
var _depuracao: TeclasDepuracao


func _init() -> void:
	estado = EstadoJogo.new(_pausar_arvore, Callable(Engine, "get_physics_frames"))
	progresso = ProgressoSalvo.new(fases)
	config = Configuracoes.new(mapa_teclas, _tela, audio.aplicar_volumes, audio.play_sfx)
	sala.tremor.permitido = func() -> bool: return config.tremor_camera
	espera_tecla = EsperaTecla.new(config.definir_tecla, audio.tocar_menu)
	legendas = FilaLegendas.new(audio.tocar_blip, audio.play_sfx, estado)
	layout_menus = LayoutMenus.new(estado, fases, progresso)
	acoes_menu = AcoesMenu.new(estado, audio, progresso, config, espera_tecla, layout_menus)
	_ligar_fluxo_dos_menus()
	_navegacao = NavegacaoMenu.new(estado, acoes_menu, layout_menus, config, espera_tecla, audio)
	transicao = TransicaoSalas.new(get_tree, _fade, estado)
	transicao.trocando.connect(_limpar_sala_anterior)
	_depuracao = TeclasDepuracao.new(partida, restart_level, finish_level)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	# Particulas e ambiente contam quadros de desenho: 60 por segundo em qualquer monitor.
	Engine.max_fps = 60
	mapa_teclas.registrar_acoes()
	AudioJogo.criar_barramentos()
	config.carregar(OS.has_feature("editor"))
	progresso.carregar()
	TelaJanela.limitar_tamanho_minimo()
	TelaJanela.configurar_raiz(get_tree().root, TelaJanela.TELA)
	ui = InterfaceJogo.new()
	TelaJanela.nova_camada(self, CAMADA_UI).add_child(ui)  # menus na grade de 320x180, centrada
	toque = ControlesToque.new()
	TelaJanela.nova_camada(self, CAMADA_TOQUE).add_child(toque)
	TelaJanela.nova_camada(self, CAMADA_FADE).add_child(_fade)
	add_child(audio)
	config.aplicar()
	# Sintetiza todos os sons agora (e nao no primeiro play_sfx, no meio do jogo).
	Sfx.aquecer()


## O jogo perdeu o foco (alt-tab) ou o celular foi para segundo plano: pausa a fase.
func _notification(what: int) -> void:
	if what != NOTIFICATION_APPLICATION_FOCUS_OUT and what != NOTIFICATION_APPLICATION_PAUSED:
		return
	if not estado.in_level or estado.game_state != "playing" or estado.transitioning \
			or partida.saindo:
		return
	_abrir_pausa()
	if toque != null:
		toque.soltar_tudo()


func _input(event: InputEvent) -> void:
	var resultado := espera_tecla.processar_evento(event, Engine.get_physics_frames())
	if resultado == EsperaTecla.Resultado.TRATADO:
		get_viewport().set_input_as_handled()
	if resultado != EsperaTecla.Resultado.IGNORADO:
		return
	if not OS.is_debug_build() or not estado.in_level or estado.transitioning:
		return
	var key := event as InputEventKey
	if key != null and key.pressed and not key.echo:
		_depuracao.apertou(key.physical_keycode, estado.game_state == "playing")


func _physics_process(delta: float) -> void:
	_tela.aplicar_redimensionamento()
	var esc := Input.is_action_just_pressed("pause")
	legendas.passo_do_quadro(delta, get_tree().paused, not esc \
		and (Input.is_action_just_pressed("confirm") or Input.is_action_just_pressed("jump")))
	if estado.transitioning:
		return
	# CONTROLES esperando a tecla nova (ou ela acabou de chegar): o menu nao reage a ela
	if espera_tecla.prende_o_menu(Engine.get_physics_frames(), esc):
		_navegacao.lembrar_mouse(Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT))
		return
	if estado.in_level and estado.level_started and estado.game_state == "playing" \
			and not partida.saindo and not estado.dialogo_congelado:
		partida.level_elapsed_seconds += delta
	if estado.in_level and estado.game_state == "playing" and esc:
		_abrir_pausa()
		audio.tocar_menu("select")
		return
	# START do controle e pause e confirm ao mesmo tempo: nos menus ele confirma; na pausa despausa
	if esc and (not Input.is_action_just_pressed("confirm") or estado.game_state == "pause") \
			and acoes_menu.voltar_pela_tecla():
		return
	# o mouse vem em pixels da tela do jogo (384x216); os botoes estao na grade de 320x180
	var mouse := get_viewport().get_mouse_position() - TelaJanela.UI_OFS
	_navegacao.passo(NavegacaoMenu.entrada_do_quadro(mouse))


## Troca de cena com fade (o titulo aparece na tela preta).
func room_goto(room_name: String, titulo := "") -> void:
	await transicao.ir_para(room_name, titulo)


## Partida nova direto numa sala fora da lista de fases (o laboratorio, pelo menu FASES).
func jogar_sala(room_name: String) -> void:
	if not transicao.aceita(room_name):
		return
	partida.reiniciar()
	estado.game_state = "playing"
	room_goto(room_name, fases.titulo(room_name))


func start_new_game() -> void:
	if not transicao.aceita(INTRO_SCENE):
		return
	partida.reiniciar()
	audio.tocar_musica("inicial")
	estado.abrir("cutscene")
	room_goto(INTRO_SCENE)


## Partida a partir da fase 'index'. Vinda do menu ('pelo_menu': JOGAR, CONTINUAR, FASES), a
## fazenda (indice 0) passa pela cutscene inicial, que depois chama play_level(0) sem a flag.
func play_level(index: int, pelo_menu := false) -> void:
	if index < 0 or index >= fases.lista.size():
		return
	if pelo_menu and index == 0:
		start_new_game()
		return
	jogar_sala(fases.lista[index]["id"])


## Fim de jogo -> TENTAR DE NOVO: o pato volta ao ultimo checkpoint (DanoPato); sem pato, recomeca.
func continuar_do_checkpoint() -> void:
	var p := get_tree().get_first_node_in_group("player") as Player
	if p == null or not estado.in_level:
		restart_level()
		return
	p.dano.voltar_do_fim_de_jogo()


## Recomeca a fase atual (pausa, "jogar novamente", F3).
## Vidas cheias se tinham acabado; um resultado ja registrado desta fase e descartado.
func restart_level() -> void:
	if estado.current_level_name.is_empty() or not transicao.aceita(estado.current_level_name):
		return
	partida.descartar_resultado_de(estado.current_level_name)
	_ir_para_fase(estado.current_level_name)


func go_to_next_level() -> void:
	var next := fases.proxima(estado.current_level_name)
	if next.is_empty():
		go_to_menu()
		return
	if transicao.aceita(next):
		_ir_para_fase(next, fases.titulo(next))


## Cutscene final (o pato encontra a Pata no topo da torre).
func play_ending() -> void:
	if not transicao.aceita(ENDING_SCENE):
		return
	audio.tocar_musica("final")  # segue nos creditos depois dela
	estado.abrir("cutscene")
	room_goto(ENDING_SCENE)


## Fim da cutscene (ou pulou): creditos com "FIM" sobre o menu.
func finish_ending() -> void:
	if not transicao.aceita("menu"):
		return
	if not progresso.zerado:
		progresso.zerado = true
		progresso.salvar()
	estado.credits_after_ending = true
	estado.abrir("credits")
	room_goto("menu")


func go_to_menu() -> void:
	if not transicao.aceita("menu"):
		return
	audio.tocar_musica("menu")
	estado.abrir("main")
	room_goto("menu")


## Cenas fora de fase (menu.gd, cutscenes).
func leave_level() -> void:
	estado.in_level = false
	estado.level_started = false
	audio.musica_tensa(false, true)
	audio.tocar_ambiente("")
	audio.agua.abafar(false, true)
	estado.atualizar_pausa()


## Chamado por level.gd quando a fase esta pronta (todos os filhos ja rodaram _ready).
func begin_level(level: Level) -> void:
	estado.in_level = true
	estado.current_level_name = level.level_id
	estado.dialogo_congelado = false
	partida.zerar_fase()
	_limpar_sala_anterior(level.level_id)
	audio.musica_tensa(false, true)  # recomecar/morrer de vez: volta a musica normal
	audio.som_da_fase(level.level_id)
	audio.agua.abafar(false, true)
	var flores := get_tree().get_nodes_in_group("flor").filter(level.is_ancestor_of)
	partida.total_collectibles = maxi(1, flores.size())
	partida.total_penas = get_tree().get_nodes_in_group("pena_dourada").filter(level.is_ancestor_of).size()
	estado.level_started = true
	# Rodar a cena da fase direto pelo editor (F6) cai aqui com o estado "main".
	if estado.game_state == "main":
		estado.game_state = "playing"
	estado.atualizar_pausa()


func finish_level() -> void:
	if not estado.level_started or partida.player_lives <= 0:
		return
	var resultado := Pontuacao.resultado_fase(estado.current_level_name,
		partida.level_elapsed_seconds, partida.current_collectibles, partida.total_collectibles)
	resultado["ileso"] = not partida.machucou_na_fase
	partida.guardar_resultado(resultado)
	partida.last_result_is_record = progresso.registrar_resultado(resultado)
	estado.level_started = false
	estado.abrir("complete")
	audio.play_sfx("complete")
	Registro.info("fase_concluida", {"fase": estado.current_level_name, "pontos": resultado["score"]})


func _ligar_fluxo_dos_menus() -> void:
	acoes_menu.ao_jogar_fase = play_level
	acoes_menu.ao_jogar_sala = jogar_sala
	acoes_menu.ao_ir_ao_menu = go_to_menu
	acoes_menu.ao_recomecar_fase = restart_level
	acoes_menu.ao_tentar_de_novo = continuar_do_checkpoint
	acoes_menu.ao_proxima_fase = go_to_next_level
	acoes_menu.ao_ver_final = play_ending
	acoes_menu.ao_sair = func() -> void: get_tree().quit()


## Nada da sala anterior continua na seguinte: camera presa, falas, faixa da pena e dedos na tela.
func _limpar_sala_anterior(_sala_nova: String) -> void:
	sala.zerar_camera()
	legendas.limpar()
	ui.faixa_pena.cancelar()
	toque.soltar_tudo()


func _pausar_arvore(pausada: bool) -> void:
	if is_inside_tree():
		get_tree().paused = pausada


func _abrir_pausa() -> void:
	estado.pause_origin = "playing"
	estado.abrir("pause")


func _ir_para_fase(id: String, titulo := "") -> void:
	partida.voltar_a_jogar()
	estado.game_state = "playing"
	room_goto(id, titulo)
