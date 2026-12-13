class_name MapaTeclas
extends RefCounted
## Mapa de teclas e do controle (gamepad): registra as acoes no InputMap, guarda as teclas que o
## jogador escolheu em CONTROLES (2 por acao) e as le/grava na secao "teclas" das configuracoes.

const ACTIONS := {
	"left": [KEY_LEFT, KEY_A],
	"right": [KEY_RIGHT, KEY_D],
	"up": [KEY_UP, KEY_W],
	"down": [KEY_DOWN, KEY_S],
	"jump": [KEY_SPACE],
	"grab": [KEY_X, KEY_J],  # pegar / arremessar caixa
	"confirm": [KEY_ENTER, KEY_KP_ENTER, KEY_SPACE],
	"pause": [KEY_ESCAPE],
}
## Teclas que o jogador pode trocar (CONTROLES): 2 por acao, na ordem da tela. 0 = vazio.
## O padrao vem de ACTIONS (a pausa troca ESC, que e fixo, pela tecla P).
const TECLAS_ACOES: Array[String] = ["left", "right", "up", "down", "jump", "grab", "pause"]
const TECLAS_NOMES := {"left": "ESQUERDA", "right": "DIREITA", "up": "CIMA / OLHAR",
	"down": "BAIXO / OLHAR", "jump": "PULAR", "grab": "PEGAR CAIXA", "pause": "PAUSAR"}
const TECLAS_PADRAO := {"left": [KEY_LEFT, KEY_A], "right": [KEY_RIGHT, KEY_D],
	"up": [KEY_UP, KEY_W], "down": [KEY_DOWN, KEY_S], "jump": [KEY_SPACE, KEY_K],
	"grab": [KEY_X, KEY_J], "pause": [KEY_P, 0]}
## Fixas (nao aparecem para trocar): ESC pausa e volta nos menus; ENTER confirma (com as teclas
## de pular).
const TECLAS_FIXAS := {"pause": [KEY_ESCAPE], "confirm": [KEY_ENTER, KEY_KP_ENTER]}
## Controle (gamepad): botoes de cada acao e eixo do analogico esquerdo [eixo, sentido].
const JOY_BOTOES := {
	"left": [JOY_BUTTON_DPAD_LEFT],
	"right": [JOY_BUTTON_DPAD_RIGHT],
	"up": [JOY_BUTTON_DPAD_UP],
	"down": [JOY_BUTTON_DPAD_DOWN],
	"jump": [JOY_BUTTON_A],
	"grab": [JOY_BUTTON_X, JOY_BUTTON_Y],
	"confirm": [JOY_BUTTON_A, JOY_BUTTON_START],
	"pause": [JOY_BUTTON_START, JOY_BUTTON_BACK],
}
const JOY_EIXOS := {
	"left": [JOY_AXIS_LEFT_X, -1.0],
	"right": [JOY_AXIS_LEFT_X, 1.0],
	"up": [JOY_AXIS_LEFT_Y, -1.0],
	"down": [JOY_AXIS_LEFT_Y, 1.0],
}
## Nomes que OS.get_keycode_string nao da (ou da com letras que a fonte de pixel nao tem).
const NOMES_ESPECIAIS := {0: "-", KEY_LEFT: "SETA <", KEY_RIGHT: "SETA >", KEY_UP: "SETA CIMA",
	KEY_DOWN: "SETA BAIXO", KEY_SPACE: "ESPAÇO", KEY_ENTER: "ENTER", KEY_KP_ENTER: "ENTER",
	KEY_SHIFT: "SHIFT", KEY_CTRL: "CTRL", KEY_ALT: "ALT", KEY_TAB: "TAB", KEY_BACKSPACE: "APAGAR"}
const SECAO := "teclas"

## Teclas escolhidas: acao -> [tecla 1, tecla 2] (physical keycode; 0 = vazio).
var teclas: Dictionary = {}


## Cria as acoes no InputMap com os botoes do controle e poe as teclas de fabrica.
func registrar_acoes() -> void:
	for action: String in ACTIONS:
		if not InputMap.has_action(action):
			InputMap.add_action(action, 0.5)
		_registrar_controle(action)
	teclas_padrao()


func teclas_padrao() -> void:
	teclas = {}
	for acao: String in TECLAS_ACOES:
		teclas[acao] = (TECLAS_PADRAO[acao] as Array).duplicate()
	aplicar()


## Poe as teclas escolhidas (e as fixas) no InputMap; os eventos do controle ficam como estao.
func aplicar() -> void:
	for action: String in ACTIONS:
		_apagar_teclas(action)
		for key: int in _teclas_da_acao(action):
			_adicionar_tecla(action, key)


## Troca a tecla da coluna 'col' de 'action' por 'key'. Se a tecla ja era de outra acao (ou da
## outra coluna), as duas trocam de lugar: nenhuma tecla faz duas coisas.
func definir(action: String, col: int, key: int) -> void:
	var antiga: int = teclas[action][col]
	for acao: String in TECLAS_ACOES:
		_devolver_repetida(acao, key, antiga, action, col)
	teclas[action][col] = key
	aplicar()


## Le as teclas gravadas (so os pares validos) e aplica.
func carregar_de(cfg: ConfigFile) -> void:
	for acao: String in TECLAS_ACOES:
		var v: Variant = cfg.get_value(SECAO, acao) if cfg.has_section_key(SECAO, acao) else null
		if v is Array and (v as Array).size() == 2:
			teclas[acao] = [int(v[0]), int(v[1])]
	aplicar()


func gravar_em(cfg: ConfigFile) -> void:
	for acao: String in TECLAS_ACOES:
		cfg.set_value(SECAO, acao, teclas[acao])


## Tecla fixa ou proibida de escolher (ESC cancela a escolha; ENTER ja confirma nos menus).
static func tecla_reservada(key: int) -> bool:
	return key == KEY_ESCAPE or key == KEY_NONE or key == KEY_ENTER or key == KEY_KP_ENTER


## Nome curto da tecla para a tela (so letras que a fonte tem).
static func nome_tecla(key: int) -> String:
	if NOMES_ESPECIAIS.has(key):
		return NOMES_ESPECIAIS[key]
	var nome := OS.get_keycode_string(key as Key).to_upper()
	var visivel := ""
	for ch in nome:
		visivel += ch if _fonte_tem_letra(ch) else ""
	return visivel if not visivel.is_empty() else "TECLA %d" % key


static func _fonte_tem_letra(ch: String) -> bool:
	return ch == " " or (ch >= "A" and ch <= "Z") or (ch >= "0" and ch <= "9") or ch in ".,-+/*"


func _registrar_controle(action: String) -> void:
	for botao: int in JOY_BOTOES.get(action, []):
		var jb := InputEventJoypadButton.new()
		jb.button_index = botao as JoyButton
		InputMap.action_add_event(action, jb)
	if not JOY_EIXOS.has(action):
		return
	var jm := InputEventJoypadMotion.new()
	jm.axis = JOY_EIXOS[action][0] as JoyAxis
	jm.axis_value = JOY_EIXOS[action][1]
	InputMap.action_add_event(action, jm)


func _apagar_teclas(action: String) -> void:
	for ev in InputMap.action_get_events(action):
		if ev is InputEventKey:
			InputMap.action_erase_event(action, ev)


## Fixas, escolhidas e (no confirm) as de pular: ENTER e PULO confirmam nos menus.
func _teclas_da_acao(action: String) -> Array:
	var lista: Array = (TECLAS_FIXAS.get(action, []) as Array).duplicate()
	lista.append_array(teclas.get(action, []))
	if action == "confirm":
		lista.append_array(teclas.get("jump", []))
	return lista


func _adicionar_tecla(action: String, key: int) -> void:
	if key == 0:
		return
	var ev := InputEventKey.new()
	ev.physical_keycode = key as Key
	InputMap.action_add_event(action, ev)


func _devolver_repetida(acao: String, key: int, antiga: int, action: String, col: int) -> void:
	for c in 2:
		if teclas[acao][c] == key and not (acao == action and c == col):
			teclas[acao][c] = antiga
