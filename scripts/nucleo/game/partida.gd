class_name Partida
extends RefCounted
## Dados da partida e da fase em andamento: vidas, flores, relogio, pontos, checkpoint, chaves,
## folego e a vida do chefe. Modulo do autoload Game (Game.partida), lido e escrito por jogador,
## inimigos, itens, chefes e UI.

## Uma pena dourada foi pega (pena_dourada.gd): quantas desta fase ja foram e quantas ela tem. A
## interface ouve.
signal pena_encontrada(pegas: int, total: int)

var max_lives: int = 3
var player_lives: int = 3
var invulnerability_remaining: int = 0
var current_collectibles: int = 0
var total_collectibles: int = 3
## Penas douradas escondidas na fase aberta (Game.begin_level conta); as pegas ficam em 'coletas'.
var total_penas: int = 0
var level_elapsed_seconds: float = 0.0
## O pato encostou na saida e caminha sozinho para o portal (o relogio da fase para).
var saindo: bool = false
var level_history: Array = []  # resultados das fases desta partida (Pontuacao.resultado_fase)
var total_score: int = 0
var last_result_is_record: bool = false
var has_checkpoint: bool = false
var machucou_na_fase: bool = false  # perdeu algum coracao desde o comeco da fase (elmo de cavaleiro)
var checkpoint_pos: Vector2 = Vector2.ZERO
## Itens ja contados nesta tentativa (cada um vale uma vez).
var coletas := ColetasFase.new()

# --- depuracao (so em builds de debug: F1..F4) ------------------------------
var debug_invincible: bool = false

# --- folego do pato (player.gd escreve; HudFolegoUi desenha as bolhas) -------------
var air_ratio: float = 1.0
var show_air: bool = false

# --- chaves no bolso do pato (chave.gd soma; porta trancada gasta; HudUi desenha) ---
var keys: int = 0
## A chave dourada do Rei foi pega nesta tentativa (chave_rei.gd); a do save fica em ProgressoSalvo.
var chave_do_rei: bool = false

# --- vida do chefe da fase (o chefe chama set_boss / clear_boss) ------------
# Nao ha mais barra no HUD (HudUi): boss_visible e boss_hp ficam para os chefes e os testes;
# boss_max da o nivel da musica da luta (arena_chefe.gd).
var boss_visible: bool = false
var boss_hp: int = 0
var boss_max: int = 0


func set_boss(hp: int, hp_max: int) -> void:
	boss_visible = true
	boss_hp = hp
	boss_max = hp_max


func clear_boss() -> void:
	boss_visible = false


## Ponto de volta: chamado pelo checkpoint (invisivel) na unica vez em que e pego; o ultimo
## pego vale. Zerado em zerar_fase (recomecar/morrer de vez recarrega a fase).
func set_checkpoint(pos: Vector2) -> void:
	has_checkpoint = true
	checkpoint_pos = pos


func collect_flower() -> void:
	current_collectibles += 1


## Penas pegas nesta fase (pedido 2026-12-21: a conta e de cada fase e comeca em 0 a cada entrada).
func penas_pegas() -> int:
	return coletas.quantas("pena")


## Partida nova: vidas cheias, sem pontos nem historico.
func reiniciar() -> void:
	encher_vidas()
	invulnerability_remaining = 0
	current_collectibles = 0
	total_score = 0
	level_history.clear()


## Comeco de uma fase: relogio, folego, chefe, chaves, flores e checkpoint zerados.
func zerar_fase() -> void:
	level_elapsed_seconds = 0.0
	saindo = false
	air_ratio = 1.0
	show_air = false
	boss_visible = false
	keys = 0
	chave_do_rei = false
	current_collectibles = 0
	has_checkpoint = false
	machucou_na_fase = false
	coletas.zerar()


func encher_vidas() -> void:
	player_lives = max_lives


## Recomecar ou seguir para a proxima fase: vidas cheias se tinham acabado.
func voltar_a_jogar() -> void:
	if player_lives <= 0:
		encher_vidas()
	invulnerability_remaining = 0


## Fase concluida: o resultado (Pontuacao.resultado_fase) entra no historico e no total.
func concluir_fase(fase_id: String) -> Dictionary:
	var resultado := Pontuacao.resultado_fase(fase_id, level_elapsed_seconds, current_collectibles,
		total_collectibles)
	resultado["ileso"] = not machucou_na_fase
	level_history.append(resultado)
	total_score = Pontuacao.total(level_history)
	return resultado


## Recomecar a fase: um resultado ja registrado dela (o ultimo) e descartado.
func descartar_resultado_de(fase_id: String) -> void:
	if level_history.is_empty() or level_history[-1]["level_name"] != fase_id:
		return
	level_history.pop_back()
	total_score = Pontuacao.total(level_history)
