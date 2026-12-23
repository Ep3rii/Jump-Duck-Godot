class_name CapturasMenus
extends RefCounted
## Capturas dos menus: principal, fases, album, creditos e opcoes.

var _apoio: ApoioCapturas


func _init(apoio: ApoioCapturas) -> void:
	_apoio = apoio


func tirar() -> void:
	await _principal()
	await _album_e_creditos()
	await _opcoes()


func _principal() -> void:
	Game.progresso.carregar()
	Game.go_to_menu()
	await _apoio.wait_ready()
	await _apoio.frames(20)  # fim do fade
	await _apoio.frames(10)
	await _apoio.shot("01_menu_novo")

	Game.progresso.best = {"tutorial": {"score": 87, "stars": 2, "time": 64.0, "flores": 5, "flores_total": 7,
		"medalha": true}}
	Game.progresso.penas = {"tutorial": true, "fase2": true}
	Game.progresso.bichos = {"galinha": true, "vaca": true, "raposa": true, "jacare_chefe": true, "gaviao_chefe": true}
	Game.progresso.unlocked_count = 2
	await _apoio.shot("02_menu_com_progresso")
	Game.estado.game_state = "confirmar_novo"
	Game.estado.ui_selection = 0
	await _apoio.shot("02b_confirmar_novo_jogo")
	Game.estado.game_state = "main"
	Game.progresso.zerado = true
	await _apoio.shot("02c_menu_depois_de_zerar")
	Game.estado.game_state = "levels"
	await _apoio.shot("03_fases")


func _album_e_creditos() -> void:
	Game.estado.abrir("album")
	Game.estado.ui_selection = 2
	await _apoio.shot("03b_album")
	_todas_as_conquistas()
	Game.estado.ui_selection = 3
	await _apoio.shot("03c_album_completo")
	Game.progresso.best = {"tutorial": {"score": 87, "stars": 2, "time": 64.0}}
	Game.progresso.chapeu = ""
	Game.estado.game_state = "credits"
	await _apoio.shot("04_creditos")


func _opcoes() -> void:
	Game.estado.pause_origin = "main"
	Game.acoes_menu.abrir_aba(LayoutOpcoes.ABA_TELA)
	await _apoio.shot("05_configuracoes")
	Game.acoes_menu.abrir_aba(LayoutOpcoes.ABA_SOM)
	Game.estado.ui_selection = 4
	await _apoio.shot("05b_opcoes_som")
	Game.acoes_menu.abrir_aba(LayoutOpcoes.ABA_JOGO)
	Game.estado.ui_selection = 4
	await _apoio.shot("05c_opcoes_jogo")
	Game.acoes_menu.abrir_aba(LayoutOpcoes.ABA_CONTROLES)
	await _apoio.shot("06_controles")
	Game.estado.ui_selection = 8
	Game.espera_tecla.tecla_coluna = 1
	Game.espera_tecla.tecla_esperando = "jump"
	await _apoio.shot("06b_controles_esperando_tecla")
	Game.espera_tecla.tecla_esperando = ""


## Album cheio: todas as penas, medalhas, flores e fases sem dano, e todos os bichos.
func _todas_as_conquistas() -> void:
	for f: Dictionary in Game.fases.lista:
		Game.progresso.penas[f["id"]] = true
		Game.progresso.best[f["id"]] = {"score": 100, "stars": 3, "time": 60.0, "flores": 4,
			"flores_total": 4, "medalha": true, "ileso": true}
	for id in BichosAlbum.IDS:
		Game.progresso.bichos[id] = true
	Game.progresso.chapeu = Chapeus.CAVALEIRO
