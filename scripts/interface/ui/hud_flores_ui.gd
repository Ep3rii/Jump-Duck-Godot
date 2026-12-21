class_name HudFloresUi
extends RefCounted
## Contador de flores no canto direito do HUD. HUD discreto (pedido 2026-12-21): ele some depois
## de FICA_MS e volta ao pegar uma flor, com o pato parado, na pausa e no comeco da fase; os
## coracoes ficam sempre. Ao pegar uma flor, o icone e o numero dao um pulinho.
## Entra e sai deslizando para fora da tela (nada de transparencia: a arte e toda opaca).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const FICA_MS := 4000
const PARADO_MS := 1000  # tempo parado para o contador voltar
const FICA_DEPOIS_DE_ANDAR_MS := 1000
const ENTRA_MS := 120.0  # rapido: quem pegou a flor quer ver o numero logo
const SAI_MS := 250.0
const FORA_PX := 22.0  # altura do contador: deslocado isto, saiu inteiro da tela
const COMECO_DA_FASE_S := 0.5
const NUNCA := -100000

var _ci: CanvasItem
var _pincel: PincelUi
var _partida: Partida
var _pato_parado: Callable  # () -> bool
var _escondido := 0.0  # 0 = na tela, 1 = fora
var _fica_ate := NUNCA
var _parado_desde := NUNCA
var _pulo_desde := NUNCA
var _pulo_pendente := false  # pula quando terminar de entrar
var _flores_antes := 0
var _agora := 0


func _init(ci: CanvasItem, pincel: PincelUi, partida: Partida, pato_parado: Callable) -> void:
	_ci = ci
	_pincel = pincel
	_partida = partida
	_pato_parado = pato_parado


func na_tela() -> bool:
	return _escondido < 1.0


func pulando() -> bool:
	return PuloUi.quadro(_agora - _pulo_desde) >= 0


## Um quadro do relogio da UI (ms). sempre: pausa e telas abertas dela.
func atualiza(now: int, sempre: bool) -> void:
	var passou := maxi(0, now - _agora)
	_agora = now
	_conta_flores()
	if sempre or _partida.level_elapsed_seconds < COMECO_DA_FASE_S:
		_fica_ate = now + FICA_MS
	elif _parado_faz_tempo():
		_fica_ate = maxi(_fica_ate, now + FICA_DEPOIS_DE_ANDAR_MS)
	var fica := now < _fica_ate
	_escondido = move_toward(_escondido, 0.0 if fica else 1.0, passou / (ENTRA_MS if fica else SAI_MS))
	if _pulo_pendente and _escondido == 0.0:
		_pulo_pendente = false
		_pulo_desde = now


func desenha(w: int) -> void:
	if not na_tela():
		return
	var ms := _agora - _pulo_desde
	var y := float(PuloUi.altura(ms)) - roundf(_escondido * FORA_PX)
	var txt := "%d/%d" % [_partida.current_collectibles, _partida.total_collectibles]
	var tx := float(w) - 5.0 - PixelFont.width(txt)
	Sprites.draw_frame(_ci, "flor", Rect2(floorf(tx - 17.0), 3.0 + y, 16, 16), maxi(0, PuloUi.quadro(ms)))
	var acesa := pulando() or _partida.current_collectibles >= _partida.total_collectibles
	_pincel.texto_fonte_normal(tx, 11.0 + y, txt, CoresUi.COL_YELLOW if acesa else Color.WHITE, PixelFont.LEFT)


## Menos flores que antes = fase recomecada: so acompanha o numero.
func _conta_flores() -> void:
	var flores := _partida.current_collectibles
	if flores > _flores_antes:
		_fica_ate = _agora + FICA_MS
		_pulo_pendente = true
	_flores_antes = flores


func _parado_faz_tempo() -> bool:
	if not _pato_parado.call():
		_parado_desde = NUNCA
		return false
	if _parado_desde == NUNCA:
		_parado_desde = _agora
	return _agora - _parado_desde >= PARADO_MS
