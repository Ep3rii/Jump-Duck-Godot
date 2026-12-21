class_name Configuracoes
extends RefCounted
## Configuracoes do jogador (user://jump_duck_settings.cfg): modo e tamanho da tela, volumes da
## musica e dos sons e as teclas escolhidas. Le, grava, aplica e ajusta pelas linhas de OPCOES.
## O formato do arquivo (secoes "audio", "display", "teclas", "jogo") nao pode mudar.

## Linhas de OPCOES ajustaveis com esquerda/direita (campo "ajuste" de LayoutOpcoes).
const LINHA_TELA := 0
const LINHA_TAMANHO := 1
const LINHA_MUSICA := 2
const LINHA_SONS := 3
const LINHA_TREMOR := 4
## Ordem dos modos na linha TELA.
const MODOS_DE_TELA: Array[String] = ["windowed", "fullscreen", "borderless"]
const VOLUME_MAXIMO := 10
const VOLUME_PADRAO := 8
const RESOLUCAO_PADRAO := 2

## Caminho do arquivo (variavel para os testes usarem um arquivo proprio).
var settings_path: String = "user://jump_duck_settings.cfg"
var resolution_index: int = RESOLUCAO_PADRAO
var music_volume: int = VOLUME_PADRAO
var sfx_volume: int = VOLUME_PADRAO
var screen_mode: String = "fullscreen"  # fullscreen | borderless | windowed
var tremor_camera: bool = true  # a camera treme nas pancadas dos chefes

var _teclas: MapaTeclas
var _tela: TelaJanela
var _aplicar_volumes: Callable  # (musica: int, sons: int) -> void
var _tocar_sfx: Callable  # (nome: String) -> void


func _init(teclas: MapaTeclas, tela: TelaJanela, aplicar_volumes: Callable,
		tocar_sfx: Callable) -> void:
	_teclas = teclas
	_tela = tela
	_aplicar_volumes = aplicar_volumes
	_tocar_sfx = tocar_sfx


## no_editor: rodando pelo editor abre em janela; o jogo exportado abre em tela cheia.
func carregar(no_editor: bool) -> void:
	screen_mode = "windowed" if no_editor else "fullscreen"
	var cfg := ConfigFile.new()
	if ArquivoCfg.carregar(cfg, settings_path) != OK:
		return
	# "volume" era o volume unico das versoes anteriores.
	var old_volume := int(cfg.get_value("audio", "volume", VOLUME_PADRAO))
	music_volume = clampi(int(cfg.get_value("audio", "music", old_volume)), 0, VOLUME_MAXIMO)
	sfx_volume = clampi(int(cfg.get_value("audio", "sfx", old_volume)), 0, VOLUME_MAXIMO)
	screen_mode = str(cfg.get_value("display", "mode", screen_mode))
	resolution_index = clampi(int(cfg.get_value("display", "resolution", RESOLUCAO_PADRAO)), 0,
		TelaJanela.TAMANHOS.size() - 1)
	tremor_camera = bool(cfg.get_value("jogo", "tremor_camera", true))
	_teclas.carregar_de(cfg)


func salvar() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("audio", "music", music_volume)
	cfg.set_value("audio", "sfx", sfx_volume)
	cfg.set_value("display", "mode", screen_mode)
	cfg.set_value("display", "resolution", resolution_index)
	cfg.set_value("jogo", "tremor_camera", tremor_camera)
	_teclas.gravar_em(cfg)
	ArquivoCfg.gravar(cfg, settings_path)


func aplicar() -> void:
	_aplicar_volumes.call(music_volume, sfx_volume)
	screen_mode = _tela.aplicar(screen_mode, resolution_index)


## CONTROLES: troca a tecla (trocando de lugar com quem ja a tinha) e grava na hora.
func definir_tecla(action: String, col: int, key: int) -> void:
	_teclas.definir(action, col, key)
	salvar()


## Botao PADRAO de CONTROLES: teclas de fabrica, gravadas na hora.
func restaurar_teclas_padrao() -> void:
	_teclas.teclas_padrao()
	salvar()


## Esquerda (dir = -1) ou direita (dir = 1) numa linha ajustavel de OPCOES; grava na hora.
func ajustar(linha: int, dir: int) -> void:
	match linha:
		LINHA_TELA:
			_trocar_modo_de_tela(dir)
		LINHA_TAMANHO:
			_trocar_tamanho(dir)
		LINHA_MUSICA:
			music_volume = clampi(music_volume + dir, 0, VOLUME_MAXIMO)
			aplicar()
		LINHA_SONS:
			sfx_volume = clampi(sfx_volume + dir, 0, VOLUME_MAXIMO)
			aplicar()
			_tocar_sfx.call("flower")  # amostra do volume escolhido
		LINHA_TREMOR:
			tremor_camera = not tremor_camera
	salvar()


func _trocar_modo_de_tela(dir: int) -> void:
	var mode_index := MODOS_DE_TELA.find(screen_mode)
	if mode_index < 0:
		mode_index = MODOS_DE_TELA.find("fullscreen")
	mode_index = (mode_index + dir + MODOS_DE_TELA.size()) % MODOS_DE_TELA.size()
	screen_mode = MODOS_DE_TELA[mode_index]
	aplicar()


## Em tela cheia o tamanho so vale quando voltar para janela: nao reaplica agora.
func _trocar_tamanho(dir: int) -> void:
	var total := TelaJanela.TAMANHOS.size()
	resolution_index = (resolution_index + dir + total) % total
	if screen_mode != "fullscreen":
		aplicar()
