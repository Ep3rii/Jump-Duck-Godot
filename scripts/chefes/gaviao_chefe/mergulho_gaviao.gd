class_name MergulhoGaviao
extends RefCounted
## Mergulho do Rei Gaviao: depois do grito (aviso) mira onde o pato esta e desce em linha reta;
## ao bater no chao (ou num ressalto) sobe de volta. As caixas nao interrompem o mergulho (passa
## por cima delas). No duelo o mergulho termina com ele tonto no chao: a hora do pisao.

const Solids := preload("res://scripts/nucleo/solids.gd")

## Distancia do centro ate a parede em que o mergulho para (corpo de 32 px de largura).
const MARGEM_MERGULHO := 22.0

var _corpo: CorpoGaviao
var _ritmo: RitmoGaviao
var _solidos: Callable  # () -> Array: Solids.snapshot da fase
var _caixas: Callable  # () -> Array: as caixas (que ele atravessa)
var _tocar_som: Callable  # (nome: String) -> void
var _emitir_particulas: Callable  # (tipo: String, pos: Vector2, qtd: int, dir: Vector2) -> void


func _init(corpo: CorpoGaviao, ritmo: RitmoGaviao, solidos: Callable, caixas: Callable,
		tocar_som: Callable, emitir_particulas: Callable) -> void:
	_corpo = corpo
	_ritmo = ritmo
	_solidos = solidos
	_caixas = caixas
	_tocar_som = tocar_som
	_emitir_particulas = emitir_particulas


## Fim do aviso: mira no pato (ou no chao embaixo dele, sem pato) e mergulha.
func comecar(p: Node2D) -> void:
	_corpo.alvo = (p.position + Vector2(0, -8)) if p != null else Vector2(_corpo.posicao.x, _corpo.chao)
	var d := _corpo.alvo - _corpo.posicao
	if d.length() < 1.0:
		d = Vector2(0, 1)
	_corpo.vel = d.normalized() * _ritmo.dive_speed()
	_corpo.merg_t = 0.0
	_corpo.state = "mergulho"
	_tocar_som.call("swoop")


func passo_mergulho() -> void:
	var snap: Array = _solidos.call()
	var next := _corpo.posicao + _corpo.vel
	var no_chao := next.y > _corpo.chao - 8.0
	var fora := next.x < _corpo.limite_esq + MARGEM_MERGULHO \
		or next.x > _corpo.limite_dir - MARGEM_MERGULHO or no_chao
	if not (fora or Solids.hits(snap, _corpo.caixa_do_mergulho(next), _caixas.call()) or bico_bate(snap, next)):
		_corpo.posicao = next
		_corpo.merg_t += 1.0
		return
	if _corpo.duelo:
		_parar_no_duelo(no_chao)
		return
	_corpo.dives_left -= 1
	_corpo.state = "subida"
	_tocar_som.call("thud")


## Duelo: o mergulho parou no ar (limite da arena ou parede). Cai na vertical ate o chao e so
## entao fica atordoado. Um ressalto no caminho tambem serve de chao (fica tonto em cima dele).
func passo_queda() -> void:
	var alvo := _corpo.chao - 8.0
	var next := Vector2(_corpo.posicao.x, minf(_corpo.posicao.y + _corpo.vel.y, alvo))
	if Solids.hits(_solidos.call(), _corpo.caixa_do_mergulho(next), _caixas.call()):
		_ficar_tonto_duelo(false)
		return
	_corpo.posicao = next
	_corpo.merg_t += 1.0
	if _corpo.posicao.y >= alvo:
		_ficar_tonto_duelo()


## A pose de mergulho desce abaixo da caixa de colisao (o bico vai ate ~centro + 9 na arte
## nova, + 15 na antiga): sem isto o bico entrava ~7 px num ressalto antes da caixa bater.
## O chao fica de fora (la quem acerta e o ajuste do desenho em DesenhoGaviao).
func bico_bate(snap: Array, next: Vector2) -> bool:
	var ponta := TiraGaviao.ponta_quadro(quadro_mergulho())
	if not ponta.has_area():
		return false
	var x0 := roundf(next.x) + (ponta.position.x if _corpo.dir > 0 else -ponta.end.x)
	var y0 := roundf(next.y) + ponta.position.y
	var y1 := minf(y0 + ponta.size.y, _corpo.chao)
	if y1 <= y0:
		return false
	return Solids.hits(snap, Rect2(x0, y0, ponta.size.x, y1 - y0), _caixas.call())


## Quadro da arte no mergulho. Descida rasa: o corpo da investida combina mais com a direcao.
## Senao a entrada (0..7: a asa fecha e o corpo inclina) toca uma vez e o laco (8..15: asa
## colada tremendo, linhas de vento) repete. Arte antiga (80 quadros): 0..11 e laco de 12..15.
func quadro_mergulho() -> int:
	if absf(_corpo.vel.y) < absf(_corpo.vel.x) * 0.45:
		return TiraGaviao.B_INVESTIDA + int(_corpo.anim / 1.5) % 16
	var k := int(_corpo.merg_t / 1.5)
	var entrada := 8 if TiraGaviao.n_quadros() >= TiraGaviao.QUADROS else 12
	if k >= entrada:
		k = entrada + (k - entrada) % (16 - entrada)
	return TiraGaviao.B_MERGULHO + k


## No duelo o mergulho termina com ele tonto no chao. Se parou no ar (limite da arena ou parede
## antes do chao), termina a descida na vertical primeiro, em vez de teleportar para o chao.
func _parar_no_duelo(no_chao: bool) -> void:
	if not no_chao and _corpo.posicao.y < _corpo.chao - 8.0:
		_corpo.posicao.x = clampf(_corpo.posicao.x, _corpo.limite_esq + MARGEM_MERGULHO,
			_corpo.limite_dir - MARGEM_MERGULHO)
		_corpo.vel = Vector2(0.0, maxf(_ritmo.dive_speed(), 1.0))
		_corpo.state = "queda"
		return
	_ficar_tonto_duelo()


## Fim do mergulho no duelo: tonto (DUELO_TONTO quadros), com poeira e pancada.
## no_piso: encosta o centro em chao - 8 (o normal); false fica onde esta (em cima de um ressalto).
func _ficar_tonto_duelo(no_piso := true) -> void:
	if no_piso:
		_corpo.posicao.y = _corpo.chao - 8.0
	_corpo.state = "atordoado"
	_corpo.timer = RitmoGaviao.DUELO_TONTO
	_corpo.hits_in_stun = 0
	_emitir_particulas.call("pouso", Vector2(_corpo.posicao.x, _corpo.posicao.y + 7.0), 6, Vector2.ZERO)
	_tocar_som.call("thud")
