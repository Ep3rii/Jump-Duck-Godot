class_name LegendasCutscene
extends RefCounted
## Legendas do roteiro (tabela de FalaCutscene) na caixa de texto do jogo, letra a letra: passam
## sozinhas, pelo tempo, e ESPACO adianta o relogio ate a proxima (inicio_da_proxima). Toca o
## blip da maquina de escrever quando aparecem letras novas.

const CaixaTexto := preload("res://scripts/interface/caixa_texto.gd")

var _falas: Array[FalaCutscene]
var _centro: Vector2
var _relogio: RelogioCutscene
var _tocar_blip: Callable
var _letras_antes: int = 0  # letras visiveis no quadro anterior


## centro: meio da caixa na tela. tocar_blip: () -> void.
func _init(falas: Array[FalaCutscene], centro: Vector2, relogio: RelogioCutscene,
		tocar_blip: Callable) -> void:
	_falas = falas
	_centro = centro
	_relogio = relogio
	_tocar_blip = tocar_blip


## Segundo em que comeca a primeira fala depois de t; sem mais falas, 'fim' (fim da cena).
func inicio_da_proxima(t: float, fim: float) -> float:
	for fala: FalaCutscene in _falas:
		if fala.inicio > t + 0.01:
			return fala.inicio
	return fim


func desenhar(ci: CanvasItem) -> void:
	var t := _relogio.t
	var letras := 0
	for fala: FalaCutscene in _falas:
		if t <= fala.inicio or t >= fala.fim:
			continue
		var alfa := _relogio.fase(fala.inicio, fala.entrada_ate) \
			* (1.0 - _relogio.fase(fala.saida_de, fala.saida_ate))
		letras = CaixaTexto.desenha_legenda(ci, _centro, fala.texto, t - fala.inicio,
			MolduraCaixa.MADEIRA, fala.cor, alfa)
	if letras > _letras_antes \
			and letras / MaquinaEscrever.BLIP_A_CADA != _letras_antes / MaquinaEscrever.BLIP_A_CADA:
		_tocar_blip.call()
	_letras_antes = letras
