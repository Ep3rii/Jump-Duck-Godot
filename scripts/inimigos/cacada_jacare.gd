class_name CacadaJacare
extends EmboscadaJacare
## O jacare gigante procurando o pato nos lagos do territorio (fase 4, proposta aprovada em 2026-12-21):
## a sombra ronda de uma margem a outra e so ve para onde olha. Dentro de uma moita de juncos
## (MoitaJuncos) o pato some. Se ela o ve, vem atras durante o aviso de 1 s e morde: 1 coracao, como na
## travessia (decisao do dono). Chegar a uma moita ou a margem antes da bocada a faz desistir.

const VEL_PATRULHA := 1.3
const VISAO_A_FRENTE := 128.0
const VISAO_ATRAS := 32.0
const VISAO_FUNDO := 80.0  # mergulhar no aberto nao esconde
const TRAVA := 8  # quadros antes da bocada em que o ponto para de seguir o pato
const DESISTE := 40  # quadros parada depois de perder o pato


func _rondar(pato: Player) -> void:
	_x += _dir * VEL_PATRULHA
	var beira := SombraJacare.PIVO.x
	if _x < position.x + beira or _x > position.x + largura - beira:
		_x = clampf(_x, position.x + beira, position.x + largura - beira)
		_dir = -_dir
	if _ve(pato):
		_marcar(pato)


## Mais fundo que na travessia: ali ele so morde quem esta no tronco ou boiando.
func boca() -> Rect2:
	return super().grow_individual(0.0, 0.0, 0.0, VISAO_FUNDO - BOCA.z)


func _ve(pato: Player) -> bool:
	if not _dentro_do_lago(pato) or MoitaJuncos.esconde(get_tree(), pato):
		return false
	var adiante := (pato.position.x - _x) * _dir
	return adiante < VISAO_A_FRENTE and adiante > -VISAO_ATRAS


func _avisar(pato: Player) -> void:
	if _quadros > TRAVA:
		if not _dentro_do_lago(pato) or MoitaJuncos.esconde(get_tree(), pato):
			if _tronco != null:
				_tronco.mordido(false)
				_tronco = null
			_mudar("descanso", DESISTE)
			return
		_alvo = pato.position.x
		_dir = 1 if _alvo > _x else -1
	super(pato)
