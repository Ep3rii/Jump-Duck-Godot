class_name RitmoGaviao
extends RefCounted
## Tempos e velocidades do Rei Gaviao por etapa: na etapa 2 (depois de 5 golpes) tudo fica mais
## rapido e ele mergulha mais vezes. No duelo (Sala do Trono) so mergulha.

const DUELO_TONTO := 120  # quadros atordoado depois de cada mergulho no duelo

var _corpo: CorpoGaviao


func _init(corpo: CorpoGaviao) -> void:
	_corpo = corpo


func hover_time() -> int:
	return 80 if _corpo.stage == 1 else 50


func dives() -> int:
	if _corpo.duelo:
		return 9999  # no duelo so mergulha
	return 3 if _corpo.stage == 1 else 5


func warn_time() -> int:
	return 30 if _corpo.stage == 1 else 20


func dive_speed() -> float:
	return 4.0 if _corpo.stage == 1 else 5.2


func charge_warn() -> int:
	return 40 if _corpo.stage == 1 else 26


func charge_speed() -> float:
	return 4.5 if _corpo.stage == 1 else 6.0


func stun_time() -> int:
	return 170 if _corpo.stage == 1 else 140


func fly_speed() -> float:
	return 2.0 if _corpo.stage == 1 else 2.8


func charge_y() -> float:
	return _corpo.chao - 9.0


## Tempo tonto depois de despencar pela caixa: o do atordoado da investida; no duelo, DUELO_TONTO.
func tonto_depois_da_queda() -> int:
	return DUELO_TONTO if _corpo.duelo else stun_time()
