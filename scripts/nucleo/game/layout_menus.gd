class_name LayoutMenus
extends RefCounted
## Layout dos botoes de cada menu, na grade de 320x180. E o mesmo usado pela navegacao (mouse e
## teclado) e pelo desenho (ui.gd), para nunca desalinhar. As acoes dos botoes sao escolhidas
## pelo texto (label), nao pela posicao.
##
## Modulo do autoload Game (Game.layout_menus): atual() monta o menu da tela de agora com o
## estado, as fases e o progresso injetados; montar() e a regra pura, por estado e contexto:
## {"levels": Array, "liberadas": int, "tem_progresso": bool,
## "zerado": bool, "proxima_fase": String, "na_fase_final": bool, "laboratorio": String,
## "debug": bool}

const CENTRO_X := 160

var _estado: EstadoJogo
var _lista_fases: ListaFases
var _progresso: ProgressoSalvo


func _init(estado: EstadoJogo, fases: ListaFases, progresso: ProgressoSalvo) -> void:
	_estado = estado
	_lista_fases = fases
	_progresso = progresso


## Layout unico usado pela navegacao (mouse/teclado) e pelo desenho (ui.gd).
func atual() -> Array:
	var nome_da_fase := _estado.current_level_name
	return montar(_estado.game_state, {"levels": _lista_fases.lista,
		"liberadas": _progresso.unlocked_count, "tem_progresso": _progresso.tem_progresso(),
		"zerado": _progresso.zerado, "proxima_fase": _lista_fases.proxima(nome_da_fase),
		"na_fase_final": nome_da_fase == ListaFases.FASE_FINAL,
		"laboratorio": ListaFases.LABORATORIO, "debug": OS.is_debug_build()})


static func ui_rect(cy: int, w: int, h: int, label: String, extra: Dictionary = {}) -> Dictionary:
	var half_w := floori(w / 2.0)
	var half_h := floori(h / 2.0)
	var r := {
		"x1": CENTRO_X - half_w,
		"y1": cy - half_h,
		"x2": CENTRO_X + half_w,
		"y2": cy + half_h,
		"label": label,
	}
	r.merge(extra)
	return r


static func montar(estado: String, contexto: Dictionary) -> Array:
	match estado:
		"main":
			return _principal(contexto)
		"confirmar_novo":
			return [ui_rect(118, 70, 16, "NÃO"), ui_rect(138, 70, 16, "SIM")]
		"levels":
			return _fases(contexto)
		"credits":
			return [ui_rect(158, 120, 16, "VOLTAR")]
		"controls":
			return _controles()
		"settings":
			return _opcoes()
		"pause":
			return _pausa()
		"complete":
			return _fase_concluida(contexto)
		"gameover":
			return [ui_rect(118, 150, 20, "TENTAR DE NOVO"), ui_rect(142, 150, 20, "MENU")]
	return []


static func _pausa() -> Array:
	return [ui_rect(76, 150, 18, "CONTINUAR"), ui_rect(98, 150, 18, "RECOMEÇAR"),
		ui_rect(120, 150, 18, "OPÇÕES"), ui_rect(142, 150, 18, "MENU")]


## Instalacao nova: JOGAR, OPCOES, SAIR. Com progresso: CONTINUAR, NOVO JOGO (apaga tudo, com
## confirmacao), OPCOES, SAIR. FASES so depois de zerar o jogo (ver a cutscene final). Creditos
## ficam em OPCOES.
static func _principal(contexto: Dictionary) -> Array:
	var tem_progresso: bool = contexto["tem_progresso"]
	var nomes: Array[String] = ["OPÇÕES", "SAIR"]
	if tem_progresso and contexto["zerado"]:
		nomes = ["NOVO JOGO", "FASES", "OPÇÕES", "SAIR"]
	elif tem_progresso:
		nomes = ["NOVO JOGO", "OPÇÕES", "SAIR"]
	var out := [ui_rect(70, 164, 24, "CONTINUAR" if tem_progresso else "JOGAR", {"big": true})]
	var passo := 18 if nomes.size() > 3 else 20
	for i in nomes.size():
		out.append(ui_rect(97 + i * passo, 112, 16, nomes[i]))
	return out


## Linhas compactas: cabem as 10 fases + o laboratorio (so em debug) acima do VOLTAR.
static func _fases(contexto: Dictionary) -> Array:
	var levels: Array = contexto["levels"]
	var liberadas: int = contexto["liberadas"]
	var out := []
	for i in levels.size():
		var label: String = levels[i]["name"] if i < liberadas else "BLOQUEADA"
		out.append(ui_rect(35 + i * 12, 220, 11, label, {"level": i}))
	if contexto["debug"]:
		out.append(ui_rect(35 + levels.size() * 12, 220, 11, "LABORATÓRIO",
			{"room": contexto["laboratorio"]}))
	out.append(ui_rect(169, 120, 12, "VOLTAR"))
	return out


static func _controles() -> Array:
	var linhas := []
	for i in MapaTeclas.TECLAS_ACOES.size():
		var acao: String = MapaTeclas.TECLAS_ACOES[i]
		linhas.append(ui_rect(38 + i * 13, 236, 12, MapaTeclas.TECLAS_NOMES[acao], {"tecla": acao}))
	linhas.append(ui_rect(134, 110, 12, "PADRÃO"))
	linhas.append(ui_rect(150, 110, 12, "VOLTAR"))
	return linhas


static func _opcoes() -> Array:
	return [ui_rect(46, 220, 14, "TELA"),
		ui_rect(62, 220, 14, "TAMANHO"),
		ui_rect(78, 220, 14, "MÚSICA"),
		ui_rect(94, 220, 14, "SONS"),
		ui_rect(112, 120, 14, "CONTROLES"),
		ui_rect(128, 120, 14, "CRÉDITOS"),
		ui_rect(146, 120, 14, "VOLTAR")]


static func _fase_concluida(contexto: Dictionary) -> Array:
	if not String(contexto["proxima_fase"]).is_empty():
		return [ui_rect(128, 150, 16, "PRÓXIMA FASE"), ui_rect(146, 150, 16, "JOGAR DE NOVO"),
			ui_rect(164, 150, 16, "MENU")]
	if contexto["na_fase_final"]:
		return [ui_rect(128, 150, 16, "VER O FINAL"), ui_rect(146, 150, 16, "JOGAR DE NOVO"),
			ui_rect(164, 150, 16, "MENU")]
	return [ui_rect(137, 150, 18, "MENU"), ui_rect(158, 150, 18, "JOGAR DE NOVO")]
