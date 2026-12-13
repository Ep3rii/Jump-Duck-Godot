class_name VooGaviao
extends RefCounted
## Voo do Rei Gaviao: paira no alto seguindo o pato, sobe de volta depois de cada ataque e vai
## para o meio da arena na transicao de etapa. Ferido, o voo fica mais baixo e pesado.

var _corpo: CorpoGaviao
var _ritmo: RitmoGaviao


func _init(corpo: CorpoGaviao, ritmo: RitmoGaviao) -> void:
	_corpo = corpo
	_ritmo = ritmo


## Voo mais pesado com o dano: paira mais baixo e balanca mais devagar e mais fundo.
func altura_pairar() -> float:
	var g := _corpo.golpes()
	return _corpo.altura_voo + g * 1.5 + sin(_corpo.anim * (0.07 - g * 0.003)) * (4.0 + g * 0.4)


## Altura de volta ao voo (subida e transicao): o mesmo rebaixamento do dano, sem balanco.
func altura_ferido() -> float:
	return _corpo.altura_voo + _corpo.golpes() * 1.5


## Pairando: segue o pato no alto, sem passar das margens da arena.
func passo_voo(p: Node2D) -> void:
	var tx := clampf(p.position.x if p != null else _corpo.posicao.x,
		_corpo.limite_esq + CorpoGaviao.MARGEM_VOO, _corpo.limite_dir - CorpoGaviao.MARGEM_VOO)
	var target := Vector2(tx, altura_pairar())
	_corpo.dir = 1 if target.x > _corpo.posicao.x else -1
	_corpo.posicao = _corpo.posicao.move_toward(target, _ritmo.fly_speed())


## Subindo de volta ao voo depois de um ataque, de um golpe ou do atordoado.
func passo_subida() -> void:
	var target := Vector2(clampf(_corpo.posicao.x, _corpo.limite_esq + CorpoGaviao.MARGEM_VOO,
		_corpo.limite_dir - CorpoGaviao.MARGEM_VOO), altura_ferido())
	_corpo.posicao = _corpo.posicao.move_toward(target, 2.5)
	if _corpo.posicao.distance_to(target) < 1.0:
		_corpo.state = "voo"
		_corpo.timer = floori(_ritmo.hover_time() / 2.0)


## Transicao para a etapa 2 (grito da furia): vai para o meio da arena e recomeca o ciclo.
func passo_transicao() -> void:
	var target := Vector2(_corpo.meio_da_arena(), altura_ferido())
	_corpo.posicao = _corpo.posicao.move_toward(target, 2.0)
	if _corpo.timer <= 0:
		_corpo.state = "voo"
		_corpo.timer = _ritmo.hover_time()
		_corpo.dives_left = _ritmo.dives()
