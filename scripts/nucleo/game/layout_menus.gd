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
const FILEIRA_Y := 166  # meio da fileira de botoes do menu principal (faixa de baixo do mapa)
const FILEIRA_VAO := 8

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


## Botao centrado em (cx, cy).
static func ui_caixa(cx: int, cy: int, w: int, h: int, label: String, extra: Dictionary = {}) -> Dictionary:
	var r := ui_rect(cy, w, h, label, extra)
	var desloc := cx - CENTRO_X
	r["x1"] += desloc
	r["x2"] += desloc
	return r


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
## ficam em OPCOES. Menu do mapa da aventura: uma fileira na faixa de baixo do mapa.
static func _principal(contexto: Dictionary) -> Array:
	var tem_progresso: bool = contexto["tem_progresso"]
	var nomes: Array[String] = ["CONTINUAR" if tem_progresso else "JOGAR"]
	if tem_progresso and contexto["zerado"]:
		nomes.append_array(["NOVO JOGO", "FASES"])
	elif tem_progresso:
		nomes.append("NOVO JOGO")
	nomes.append_array(["OPÇÕES", "SAIR"])
	return _fileira(nomes, FILEIRA_Y, 16)


## Botoes lado a lado, centrados na grade, cada um da largura do proprio texto.
static func _fileira(nomes: Array[String], cy: int, h: int) -> Array:
	var larguras: Array[int] = []
	var total := FILEIRA_VAO * (nomes.size() - 1)
	for n in nomes:
		larguras.append(n.length() * 6 + 14)
		total += larguras[-1]
	var x := CENTRO_X - total / 2
	var out := []
	for i in nomes.size():
		out.append(ui_caixa(x + larguras[i] / 2, cy, larguras[i], h, nomes[i]))
		x += larguras[i] + FILEIRA_VAO
	return out


## As fases sao os marcos do mapa da aventura (PontosMapa); o laboratorio (so em debug) e o
## VOLTAR ficam na faixa de baixo, a direita da legenda da fase.
static func _fases(contexto: Dictionary) -> Array:
	var levels: Array = contexto["levels"]
	var liberadas: int = contexto["liberadas"]
	var pontos := PontosMapa.pontos()
	var lado := PontosMapa.LADO_MARCO + 2
	var out := []
	for i in levels.size():
		var label: String = levels[i]["name"] if i < liberadas else "BLOQUEADA"
		var p: Vector2 = pontos[i] if i < pontos.size() else Vector2(20 + i * 30, 100)
		out.append(ui_caixa(int(p.x), int(p.y), lado, lado, label, {"level": i}))
	if contexto["debug"]:
		out.append(ui_caixa(268, 155, 88, 12, "LABORATÓRIO", {"room": contexto["laboratorio"]}))
	out.append(ui_caixa(294, 170, 44, 12, "VOLTAR"))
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
