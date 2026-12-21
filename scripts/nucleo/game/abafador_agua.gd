class_name AbafadorAgua
extends RefCounted
## Debaixo d'agua a musica e os efeitos ficam abafados (pedido 2026-12-21): um passa-baixa nos
## barramentos Music e SFX, cujo corte desce no mergulho e volta ao sair. O barramento Menu fica
## de fora: pausar mergulhado nao abafa os sons do menu. Fora d'agua o filtro fica desligado.

const BARRAMENTOS: Array[String] = ["Music", "SFX"]
const CORTE_ABERTO := 16000.0
const CORTE_FECHADO := 650.0
const TROCA_S := 0.3

var ligado := false

var _quanto := 0.0  # 0 = aberto, 1 = abafado
var _filtros: Array[AudioEffectLowPassFilter] = []


## Poe os filtros nos barramentos (ja criados).
func preparar() -> void:
	for nome in BARRAMENTOS:
		var filtro := AudioEffectLowPassFilter.new()
		filtro.cutoff_hz = CORTE_ABERTO
		_filtros.append(filtro)
		AudioServer.add_bus_effect(AudioServer.get_bus_index(nome), filtro)
	_aplicar()


## na_hora: sem transicao (troca de fase).
func abafar(ligar: bool, na_hora := false) -> void:
	ligado = ligar
	if na_hora:
		_quanto = 1.0 if ligar else 0.0
		_aplicar()


func passo(delta: float) -> void:
	var alvo := 1.0 if ligado else 0.0
	if _quanto == alvo:
		return
	_quanto = move_toward(_quanto, alvo, delta / TROCA_S)
	_aplicar()


## Corte de agora em Hz (a curva e exponencial, como o ouvido percebe a frequencia).
func corte() -> float:
	return CORTE_ABERTO * pow(CORTE_FECHADO / CORTE_ABERTO, _quanto)


func _aplicar() -> void:
	for i in _filtros.size():
		_filtros[i].cutoff_hz = corte()
		var barramento := AudioServer.get_bus_index(BARRAMENTOS[i])
		for efeito in AudioServer.get_bus_effect_count(barramento):
			if AudioServer.get_bus_effect(barramento, efeito) == _filtros[i]:
				AudioServer.set_bus_effect_enabled(barramento, efeito, _quanto > 0.0)
