extends Node
## Estado global do jogo, lido e escrito por fases, jogador, inimigos, camera e UI pelo autoload
## Game (scripts/game.gd estende este script). So dados e a regra da pausa da arvore; o
## comportamento fica no game.gd e nos modulos de scripts/nucleo/game/.
##
## Pausa: numa fase, fora do estado "playing", a arvore inteira e pausada (get_tree().paused).
## O Game e a UI rodam com PROCESS_MODE_ALWAYS; jogador, inimigos, itens, efeitos e paralaxe
## param sozinhos. Durante o fade entre cenas e com uma fala esperando o jogador tambem.

## Tela do jogo: 384x216 pixels do jogo (o mundo visivel), ampliada por um fator INTEIRO
## (Window.CONTENT_SCALE_STRETCH_INTEGER): 3x com faixas pretas em 1280x720, 5x em 1920x1080,
## 6x com faixas em 2560x1440, 10x em 4K. Assim cada pixel da arte tem sempre o mesmo numero
## de pixels da tela (nada de contorno de 3 e 4 px, nem a arte tremendo com a camera), e o HUD
## tem o mesmo pixel do mundo.
const TELA := Vector2i(384, 216)
## Os menus foram desenhados numa grade de 320x180: ficam centrados na tela de 384x216.
const UI_DESIGN := Vector2(320, 180)
const UI_OFS := (Vector2(TELA) - UI_DESIGN) / 2.0

## Ordem das fases do jogo. "id" = caminho da cena a partir de res://scenes/ (sem .tscn);
## "name" = nome nas telas. (E "var" so para os testes trocarem pela fase de testes.)
## Para adicionar uma fase: crie a cena (ver README) e acrescente uma linha aqui.
var levels: Array = [
	{"id": "tutorial", "name": "A FAZENDA"},        # tutorial
	{"id": "fase1", "name": "O CAMINHO"},
	{"id": "fase2", "name": "O BREJO"},
	{"id": "fase3", "name": "O JACARÉ GIGANTE"},
	{"id": "fase4", "name": "O CORREDOR DO REI"},
	{"id": "fase5", "name": "A SALA DO TRONO"},
	{"id": "fase6", "name": "A ESCADARIA"},
	{"id": "fase7", "name": "VENTO FORTE"},
	{"id": "fase8", "name": "O POÇO ALTO"},
	{"id": "fase_final", "name": "O TOPO DA TORRE"},
]

## main | levels | credits | settings | controls | pause | playing | complete | gameover |
## cutscene | confirmar_novo
var game_state: String = "main":
	set(value):
		if value == "playing" and game_state != "playing":
			# O mesmo aperto de ESPACO que confirmou o menu nao pode virar pulo.
			resume_frame = Engine.get_physics_frames()
		game_state = value
		_update_pause()
var credits_after_ending: bool = false  # creditos abertos pelo fim da cutscene (mostra "FIM")
var pause_origin: String = "playing"  # de onde as configuracoes foram abertas: "pause" ou "main"
var ui_selection: int = 0
## Frame de fisica em que o jogo voltou para "playing" (o jogador ignora o pulo nesse frame).
var resume_frame: int = -1
## Uma fala espera o jogador agora e a fase esta congelada por ela (get_tree().paused).
var dialogo_congelado: bool = false
var transitioning: bool = false

# --- partida e fase atual ----------------------------------------------------
var max_lives: int = 3
var player_lives: int = 3
var invulnerability_remaining: int = 0
var current_collectibles: int = 0
var total_collectibles: int = 3
var level_elapsed_seconds: float = 0.0
## O pato encostou na saida e caminha sozinho para o portal (o relogio da fase para).
var saindo: bool = false
var level_started: bool = false  # fase em andamento (ainda nao concluida)
var level_history: Array = []  # resultados das fases desta partida (Pontuacao.resultado_fase)
var total_score: int = 0
var last_result_is_record: bool = false
var in_level: bool = false  # true enquanto uma cena de fase (level.gd) esta ativa
var current_level_name: String = ""
var has_checkpoint: bool = false
var checkpoint_pos: Vector2 = Vector2.ZERO

# --- depuracao (so em builds de debug: F1..F4) ------------------------------
var debug_invincible: bool = false

# --- folego do pato (player.gd escreve; ui.gd desenha as bolhas) -------------
var air_ratio: float = 1.0
var show_air: bool = false

# --- chaves no bolso do pato (chave.gd soma; porta trancada gasta; ui.gd desenha) ---
var keys: int = 0

# --- vida do chefe da fase (o chefe chama set_boss / clear_boss) ------------
# Nao ha mais barra no HUD (ui.gd): boss_visible e boss_hp ficam para os chefes e os testes;
# boss_label e boss_max so sao gravados por set_boss (ninguem le hoje).
var boss_visible: bool = false
var boss_label: String = ""
var boss_hp: int = 0
var boss_max: int = 0

# --- sala atual (preenchido por menu.gd / level.gd) ------------------------
var room: String = "menu"
var room_width: int = 320
var room_height: int = 180
var cam_pos: Vector2 = Vector2.ZERO  # canto superior esquerdo da "view" (camera.gd)
var view_size: Vector2 = Vector2(TELA)  # area do mundo que a tela mostra (384x216, ver TELA)
## Px a mais que a camera mostra acima (<0) ou abaixo (>0) com o pato olhando (player.gd).
var camera_olhar: float = 0.0
var camera_offset_y: float = -50.0  # Level.camera_offset_y da fase atual
## Retangulo da sala que a camera pode mostrar (vazio = a sala toda). A arena do chefe
## (arena_chefe.gd) prende a camera nele: nada fora dele aparece, em x e em y.
var camera_limit: Rect2 = Rect2()
## Quadros da transicao suave quando camera_limit volta a ficar vazio (camera.gd le e zera).
## 0 = usa o padrao da camera (camera.gd SOLTAR_QUADROS).
var camera_soltar_quadros: int = 0
## Quadros do deslize suave quando camera_limit liga (arena fechando; camera.gd le e zera).
## 0 = usa o padrao da camera (camera.gd FECHAR_QUADROS).
var camera_fechar_quadros: int = 0
## Arena de chefe fechada agora (arena_chefe.gd), ou null.
var arena_chefe: Node = null
var toque: Node2D = null  # controles de toque na tela (toque.gd)


func _update_pause() -> void:
	if is_inside_tree():
		get_tree().paused = transitioning or (in_level and game_state != "playing") \
			or dialogo_congelado


func set_boss(label: String, hp: int, hp_max: int) -> void:
	boss_visible = true
	boss_label = label
	boss_hp = hp
	boss_max = hp_max


func clear_boss() -> void:
	boss_visible = false


## Ponto de volta: chamado pelo checkpoint (invisivel) na unica vez em que e pego; o ultimo
## pego vale. Zerado em begin_level (recomecar/morrer de vez recarrega a fase).
func set_checkpoint(pos: Vector2) -> void:
	has_checkpoint = true
	checkpoint_pos = pos


func collect_flower() -> void:
	current_collectibles += 1


## Partida nova: vidas cheias, sem pontos nem historico.
func _reset_run() -> void:
	player_lives = max_lives
	invulnerability_remaining = 0
	current_collectibles = 0
	total_score = 0
	level_history.clear()


## Comeco de uma fase (begin_level): relogio, folego, chefe, chaves, camera e checkpoint zerados.
func _zerar_estado_da_fase() -> void:
	level_elapsed_seconds = 0.0
	saindo = false
	dialogo_congelado = false
	air_ratio = 1.0
	show_air = false
	boss_visible = false
	keys = 0
	camera_limit = Rect2()
	camera_olhar = 0.0
	camera_soltar_quadros = 0
	camera_fechar_quadros = 0
	arena_chefe = null
	current_collectibles = 0
	has_checkpoint = false
