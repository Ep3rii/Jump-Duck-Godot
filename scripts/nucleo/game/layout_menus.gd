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
const RESULTADO_Y := 156  # meio da fileira de botoes da tela de fase concluida
const RESULTADO_VAO := 8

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
			return [ui_rect(116, 70, 16, "NÃO"), ui_rect(140, 70, 16, "SIM")]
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
			return [ui_rect(114, 150, 20, "TENTAR DE NOVO"), ui_rect(142, 150, 20, "MENU")]
	return []


static func _pausa() -> Array:
	return [ui_rect(70, 150, 18, "CONTINUAR"), ui_rect(94, 150, 18, "RECOMEÇAR"),
		ui_rect(118, 150, 18, "OPÇÕES"), ui_rect(142, 150, 18, "MENU")]


## Menu principal (pedido 2026-12-13): so JOGAR (abre o mapa de fases), OPCOES e SAIR, em
## coluna embaixo do logo, com folga entre os botoes. Apagar o progresso fica em OPCOES.
static func _principal(_contexto: Dictionary) -> Array:
	# (acima do chao da fazenda do menu, y 164, onde o pato passeia)
	return [ui_rect(88, 132, 24, "JOGAR", {"big": true}), ui_rect(116, 104, 18, "OPÇÕES"),
		ui_rect(140, 104, 18, "SAIR")]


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
		linhas.append(ui_rect(34 + i * 15, 236, 10, MapaTeclas.TECLAS_NOMES[acao], {"tecla": acao}))
	linhas.append(ui_rect(141, 110, 10, "PADRÃO"))
	linhas.append(ui_rect(156, 110, 10, "VOLTAR"))
	return linhas


static func _opcoes() -> Array:
	# (botoes de 12 px com 4 px de vao alem da sombra: cabem os 8 acima da dica da base, y 172)
	return [ui_rect(34, 220, 12, "TELA"),
		ui_rect(51, 220, 12, "TAMANHO"),
		ui_rect(68, 220, 12, "MÚSICA"),
		ui_rect(85, 220, 12, "SONS"),
		ui_rect(102, 150, 12, "CONTROLES"),
		ui_rect(119, 150, 12, "CRÉDITOS"),
		ui_rect(136, 150, 12, "APAGAR PROGRESSO"),
		ui_rect(153, 150, 12, "VOLTAR")]


## Fase concluida (2026-12-13: mais espaco): os botoes numa fileira na base do painel.
static func _fase_concluida(contexto: Dictionary) -> Array:
	if not String(contexto["proxima_fase"]).is_empty():
		return _fileira_resultado(["PRÓXIMA FASE", "JOGAR DE NOVO", "MENU"])
	if contexto["na_fase_final"]:
		return _fileira_resultado(["VER O FINAL", "JOGAR DE NOVO", "MENU"])
	return _fileira_resultado(["MENU", "JOGAR DE NOVO"])


## Botoes lado a lado, todos da MESMA largura (a do maior texto) e com o mesmo vao, centrados na
## grade: alinhados por igual, na fonte pequena (pedido 2026-12-13).
static func _fileira_resultado(nomes: Array) -> Array:
	var largura := 0
	for n: String in nomes:
		largura = maxi(largura, _largura_texto_pequeno(n) + 16)
	var passo := largura + RESULTADO_VAO
	var primeiro := CENTRO_X - (passo * (nomes.size() - 1)) / 2
	var out := []
	for i in nomes.size():
		out.append(ui_caixa(primeiro + i * passo, RESULTADO_Y, largura, 18, nomes[i]))
	return out


## Largura do texto do botao na fonte pequena (sem ela gravada, a conta da fonte normal).
static func _largura_texto_pequeno(texto: String) -> int:
	if FontePequena.existe():
		return ceili(FontePequena.largura(texto))
	return texto.length() * 5
