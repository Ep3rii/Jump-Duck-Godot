class_name EstadoJogo
extends RefCounted
## Onde o jogo esta agora (menu, fase, pausa, cutscene...), a selecao dos menus e a regra da pausa
## da arvore. Modulo do autoload Game (Game.estado): lido por fases, jogador, inimigos e UI;
## escrito pelo fluxo do Game e pelas acoes dos menus.
##
## Pausa: numa fase, fora do estado "playing", a arvore inteira e pausada (get_tree().paused).
## O Game e a UI rodam com PROCESS_MODE_ALWAYS; jogador, inimigos, itens, efeitos e paralaxe
## param sozinhos. Durante o fade entre cenas e com uma fala esperando o jogador tambem.

## main | levels | album | credits | settings | controls | pause | playing | complete | gameover |
## cutscene | confirmar_novo
var game_state: String = "main":
	set(value):
		if value == "playing" and game_state != "playing":
			# O mesmo aperto de ESPACO que confirmou o menu nao pode virar pulo.
			resume_frame = _quadro_de_fisica.call()
		game_state = value
		atualizar_pausa()
var credits_after_ending: bool = false  # creditos abertos pelo fim da cutscene (mostra "FIM")
var pause_origin: String = "playing"  # de onde as configuracoes foram abertas: "pause" ou "main"
var ui_selection: int = 0
var aba_opcoes: int = 0  # aba aberta em OPCOES (LayoutOpcoes)
## Frame de fisica em que o jogo voltou para "playing" (o jogador ignora o pulo nesse frame).
var resume_frame: int = -1
## Uma fala espera o jogador agora e a fase esta congelada por ela (get_tree().paused).
var dialogo_congelado: bool = false
var transitioning: bool = false
var in_level: bool = false  # true enquanto uma cena de fase (level.gd) esta ativa
var level_started: bool = false  # fase em andamento (ainda nao concluida)
var current_level_name: String = ""

var _pausar_arvore: Callable  # (pausada: bool) -> void
var _quadro_de_fisica: Callable  # () -> int


func _init(pausar_arvore: Callable, quadro_de_fisica: Callable) -> void:
	_pausar_arvore = pausar_arvore
	_quadro_de_fisica = quadro_de_fisica


## Troca de tela com a selecao no primeiro botao.
func abrir(estado: String) -> void:
	ui_selection = 0
	game_state = estado


func atualizar_pausa() -> void:
	_pausar_arvore.call(transitioning or (in_level and game_state != "playing") \
		or dialogo_congelado)


## Congela a fase enquanto a fala da vez espera o jogador (e solta quando ela sai).
## So congela jogando; ja congelada, continua assim nos menus da pausa (CONFIGURACOES,
## CONTROLES): senao, ao voltar para o jogo, a fase rodava 1 quadro antes de congelar de novo.
func atualizar_dialogo(fala_esperando: bool) -> void:
	var congela := fala_esperando and in_level \
		and (game_state == "playing" or dialogo_congelado)
	if congela == dialogo_congelado:
		return
	dialogo_congelado = congela
	if not congela:
		# o mesmo aperto de PULO que passou a fala nao vira pulo do pato
		resume_frame = _quadro_de_fisica.call()
	atualizar_pausa()
