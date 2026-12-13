extends "res://scripts/nucleo/game/estado_jogo.gd"
## Parte do autoload Game (scripts/game.gd estende este script): cria os modulos de
## scripts/nucleo/game/, injeta neles o que usam e expoe a API publica antiga do Game (nomes que
## fases, UI e testes usam) delegando a eles. Nenhuma regra nova mora aqui.

const AudioJogo := preload("res://scripts/nucleo/game/audio_jogo.gd")
const TelaJanela := preload("res://scripts/nucleo/game/tela_janela.gd")
const Configuracoes := preload("res://scripts/nucleo/game/configuracoes.gd")
const MapaTeclas := preload("res://scripts/nucleo/game/mapa_teclas.gd")
const EsperaTecla := preload("res://scripts/nucleo/game/espera_tecla.gd")
const FilaLegendas := preload("res://scripts/nucleo/game/fila_legendas.gd")
const ProgressoSalvo := preload("res://scripts/nucleo/game/progresso_salvo.gd")
const Pontuacao := preload("res://scripts/nucleo/game/pontuacao.gd")
const LayoutMenus := preload("res://scripts/nucleo/game/layout_menus.gd")
const AcoesMenu := preload("res://scripts/nucleo/game/acoes_menu.gd")
const NavegacaoMenu := preload("res://scripts/nucleo/game/navegacao_menu.gd")

const SAVE_VERSAO := ProgressoSalvo.SAVE_VERSAO
const SETTINGS_ADJUST_ROWS := Configuracoes.SETTINGS_ADJUST_ROWS
const TECLAS_ACOES := MapaTeclas.TECLAS_ACOES
const LEGENDA_LARGURA := FilaLegendas.LEGENDA_LARGURA
## Fase de testes com todas as mecanicas (nao conta progresso; so aparece em build de debug).
const LAB_LEVEL := "laboratorio"
## Ultima fase do jogo: a tela de fase concluida dela leva a cutscene final.
const FINAL_LEVEL := "fase_final"

# (os testes trocam save_path e settings_path por arquivos proprios)
var save_path: String:
	get: return _progresso.save_path
	set(valor): _progresso.save_path = valor
var unlocked_count: int:
	get: return _progresso.unlocked_count
	set(valor): _progresso.unlocked_count = valor
var best: Dictionary:
	get: return _progresso.best
	set(valor): _progresso.best = valor
var zerado: bool:
	get: return _progresso.zerado
	set(valor): _progresso.zerado = valor
var chave_rei: bool:
	get: return _progresso.chave_rei
	set(valor): _progresso.chave_rei = valor
var final_concluido: bool:
	get: return _progresso.final_concluido
	set(valor): _progresso.final_concluido = valor
var settings_path: String:
	get: return _config.settings_path
	set(valor): _config.settings_path = valor
var screen_mode: String:
	get: return _config.screen_mode
	set(valor): _config.screen_mode = valor
var resolution_index: int:
	get: return _config.resolution_index
	set(valor): _config.resolution_index = valor
var music_volume: int:
	get: return _config.music_volume
	set(valor): _config.music_volume = valor
var sfx_volume: int:
	get: return _config.sfx_volume
	set(valor): _config.sfx_volume = valor
var teclas: Dictionary:
	get: return _teclas.teclas
	set(valor): _teclas.teclas = valor
var tecla_esperando: String:
	get: return _espera.tecla_esperando
	set(valor): _espera.tecla_esperando = valor
var tecla_coluna: int:
	get: return _espera.tecla_coluna
	set(valor): _espera.tecla_coluna = valor
var legendas: Array:
	get: return _legendas.legendas
	set(valor): _legendas.legendas = valor
var falas_automaticas: bool:
	get: return _legendas.falas_automaticas
	set(valor): _legendas.falas_automaticas = valor
var musica_tensa_ligada: bool:
	get: return _audio.musica_tensa_ligada

var _teclas := MapaTeclas.new()
var _tela := TelaJanela.new()
var _audio := AudioJogo.new()
var _progresso := ProgressoSalvo.new()
var _config: Configuracoes
var _espera: EsperaTecla
var _legendas: FilaLegendas
var _acoes: AcoesMenu
var _navegacao: NavegacaoMenu


func _init() -> void:
	_config = Configuracoes.new(_teclas, _tela, _audio.aplicar_volumes, play_sfx)
	_espera = EsperaTecla.new(definir_tecla, play_sfx)
	_legendas = FilaLegendas.new(tocar_blip)
	_acoes = AcoesMenu.new(self)
	_navegacao = NavegacaoMenu.new(self, _acoes, _config)


# ------------------------------------------------------------------ som
func play_sfx(sfx_name: String) -> void:
	_audio.play_sfx(sfx_name)


func musica_tensa(ligar: bool, na_hora := false) -> void:
	_audio.musica_tensa(ligar, na_hora)


func tocar_blip(grave := false) -> void:
	_audio.tocar_blip(grave)


# ------------------------------------------------------------------ teclas (CONTROLES)
func teclas_padrao() -> void:
	_teclas.teclas_padrao()


func aplicar_teclas() -> void:
	_teclas.aplicar()


## Troca a tecla (trocando de lugar com quem ja a tinha) e grava as configuracoes.
func definir_tecla(action: String, col: int, key: int) -> void:
	_teclas.definir(action, col, key)
	save_settings()


static func tecla_reservada(key: int) -> bool:
	return MapaTeclas.tecla_reservada(key)


static func nome_tecla(key: int) -> String:
	return MapaTeclas.nome_tecla(key)


# ------------------------------------------------------------------ configuracoes
func _load_settings() -> void:
	_config.carregar(OS.has_feature("editor"))


func save_settings() -> void:
	_config.salvar()


func apply_settings() -> void:
	_config.aplicar()


func _adjust_setting(row: int, dir: int) -> void:
	_config.ajustar(row, dir)


# ------------------------------------------------------------------ progresso e pontuacao
func load_progress() -> void:
	_progresso.carregar(levels.size(), level_index("fase5"))


func save_progress() -> void:
	_progresso.salvar()


func has_progress() -> bool:
	return _progresso.tem_progresso()


## NOVO JOGO confirmado: apaga fases liberadas, recordes, flores e o "zerado".
func apagar_progresso() -> void:
	_progresso.apagar()


## Guarda o resultado da fase atual. Laboratorio / cena fora de levels: nao salva nada.
func _registrar_progresso(resultado: Dictionary) -> void:
	var indice := level_index(current_level_name)
	if indice < 0:
		last_result_is_record = false
		return
	last_result_is_record = _progresso.registrar_resultado(resultado, indice, levels.size(),
		current_level_name == FINAL_LEVEL)


static func stars_for(score: int) -> int:
	return Pontuacao.stars_for(score)


static func buque_nivel(colhidas: int, total: int) -> int:
	return Pontuacao.buque_nivel(colhidas, total)


func flores_colhidas() -> Vector2i:
	return Pontuacao.flores_colhidas(levels, best)


func level_index(id: String) -> int:
	for i in levels.size():
		if levels[i]["id"] == id:
			return i
	return -1


## Proxima fase depois da atual ("" = era a ultima).
func next_level_id() -> String:
	var i := level_index(current_level_name)
	if i >= 0 and i + 1 < levels.size():
		return levels[i + 1]["id"]
	return ""


func is_level_unlocked(index: int) -> bool:
	return index < unlocked_count


# ------------------------------------------------------------------ legendas e falas
## Ver FilaLegendas.legendar. fala = true espera PULO/ENTER e congela a fase.
func legendar(textos: Array, segundos := 2.6, fala := true) -> float:
	var restante := _legendas.legendar(textos, segundos, fala)
	_atualizar_dialogo()
	return restante


func legenda_atual() -> Dictionary:
	return _legendas.atual()


## Apertou PULO/ENTER (ou o teste chamou): a fala da vez aparece inteira; se ja estava inteira,
## passa para a proxima (avisos tambem podem ser passados assim).
func avancar_legenda() -> void:
	if not _legendas.avancar():
		return
	play_sfx("select")
	_atualizar_dialogo()


## Passa todas as falas e avisos da fila de uma vez (testes).
func pular_legendas() -> void:
	_legendas.limpar()
	_atualizar_dialogo()


func _linhas_legenda(l: Dictionary) -> PackedStringArray:
	return _legendas.linhas(l)


## Congela a fase enquanto a fala da vez espera o jogador (e solta quando ela sai).
## So congela jogando; ja congelada, continua assim nos menus da pausa (CONFIGURACOES,
## CONTROLES): senao, ao voltar para o jogo, a fase rodava 1 quadro antes de congelar de novo.
func _atualizar_dialogo() -> void:
	var congela := _legendas.primeira_espera() and in_level \
		and (game_state == "playing" or dialogo_congelado)
	if congela == dialogo_congelado:
		return
	dialogo_congelado = congela
	if not congela:
		# o mesmo aperto de PULO que passou a fala nao vira pulo do pato
		resume_frame = Engine.get_physics_frames()
	_update_pause()


# ------------------------------------------------------------------ menus
func ui_rect(cy: int, w: int, h: int, label: String, extra: Dictionary = {}) -> Dictionary:
	return LayoutMenus.ui_rect(cy, w, h, label, extra)


## Layout unico usado pela navegacao (mouse/teclado) e pelo desenho (ui.gd).
func ui_layout() -> Array:
	return LayoutMenus.montar(game_state, {"levels": levels, "liberadas": unlocked_count,
		"tem_progresso": has_progress(), "zerado": zerado, "proxima_fase": next_level_id(),
		"na_fase_final": current_level_name == FINAL_LEVEL, "laboratorio": LAB_LEVEL,
		"debug": OS.is_debug_build()})


## ESC / VOLTAR: sobe um nivel nos menus. Devolve true se tratou.
func _handle_back() -> bool:
	return _acoes.voltar()


func _run_menu_action(label: String) -> void:
	_acoes.executar(label)
