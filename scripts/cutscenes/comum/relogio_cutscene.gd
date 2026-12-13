class_name RelogioCutscene
extends RefCounted
## Relogio de uma cutscene: segundos desde o comeco da cena. Anda no _process do no da cena; os
## testes e as capturas o adiantam direto (relogio.t = ...) para ver um momento do roteiro.

var t: float = 0.0


func avancar(delta: float) -> void:
	t += delta


## Progresso (0..1) do trecho [a, b] da linha do tempo.
func fase(a: float, b: float) -> float:
	return clampf((t - a) / (b - a), 0.0, 1.0)
