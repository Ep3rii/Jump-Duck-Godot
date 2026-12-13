class_name ChavePortaoTopo
extends RefCounted
## A chave do portao do topo no modo saida (portao_topo.gd, fase 9): o pato chega na frente com
## uma chave (Game.partida.keys), ele para (caminhada.conduzir), a chave sai do bolso, sobe
## acima da cabeca e voa girando ate a fechadura. Sem chave, um aviso curto.

const Chave := preload("res://scripts/objetos/chave.gd")

## px antes da face do portao em que o pato "usa" a chave (ou ouve o aviso sem ela)
const ALCANCE := 18.0
## Quadros de fisica de cada etapa do voo.
const CHAVE_SOBE := 14  # a chave aparece e sobe acima da cabeca do pato
const CHAVE_VOA := 26  # voa em arco, girando, ate a fechadura
## Buraco da fechadura no quadro da arte (pixel (24, 39) de 48x64), relativo a origem.
const FECHADURA := Vector2(0, -25)
const AVISO := "O PORTÃO ESTÁ TRANCADO... PRECISA DA CHAVE!"
const QUADROS_ENTRE_AVISOS := 240

var _quadros_no_voo: int = 0
var _de: Vector2 = Vector2.ZERO  # onde a chave aparece (acima da cabeca do pato, global)
var _aviso_ate: int = 0
var _partida: Partida
var _audio: AudioJogo
var _legendas: FilaLegendas
var _emitir_particulas: Callable  # (tipo: String, pos: Vector2, qtd: int) -> void
var _quadro_de_fisica: Callable  # () -> int: o quadro de fisica atual (o relogio do aviso)
var _soleira: Vector2  # posicao do portao (meio da soleira) no pai
var _soleira_global: Vector2
var _sentido: int


func _init(partida: Partida, audio: AudioJogo, legendas: FilaLegendas,
		emitir_particulas: Callable, quadro_de_fisica: Callable) -> void:
	_partida = partida
	_audio = audio
	_legendas = legendas
	_emitir_particulas = emitir_particulas
	_quadro_de_fisica = quadro_de_fisica


## soleira: a posicao do portao (no pai e global); sentido: para onde o pato atravessa.
func posicionar(soleira: Vector2, soleira_global: Vector2, sentido: int) -> void:
	_soleira = soleira
	_soleira_global = soleira_global
	_sentido = sentido


## Pato parado na frente do portao fechado: com chave, gasta a chave, para o pato por
## 'quadros_parado' e comeca o voo (devolve true); sem chave, avisa (no maximo a cada 4 s).
func tentar_usar(p: Player, quadros_parado: int) -> bool:
	if p == null or p.corpo.player_state != "alive" or not _perto(p):
		return false
	if _partida.keys <= 0:
		_avisar()
		return false
	_partida.keys -= 1
	_audio.play_sfx("pickup")
	_quadros_no_voo = 0
	_de = p.global_position + Vector2(0, -22)
	_emitir_particulas.call("brilho", _de, 6)
	# o pato fica parado ate o portao abrir (depois anda sozinho para dentro)
	p.caminhada.conduzir(p.position.x, quadros_parado)
	return true


## Um quadro do voo. Devolve true quando a chave chega na fechadura.
func avancar_voo() -> bool:
	_quadros_no_voo += 1
	if _quadros_no_voo < CHAVE_SOBE + CHAVE_VOA:
		return false
	_emitir_particulas.call("brilho", _soleira_global + FECHADURA, 8)
	return true


## A chave de prata girando no caminho (o quadro 4 da arte ja a mostra na fechadura).
func desenhar_no_voo(no: Node2D, giro: int) -> void:
	Chave.draw_key(no, no.to_local(posicao_no_voo()), giro)


## Onde a chave esta (global) no voo ate a fechadura: sobe e depois faz um arco por cima.
func posicao_no_voo() -> Vector2:
	var alto := _de + Vector2(0, -12)
	if _quadros_no_voo < CHAVE_SOBE:
		var k := float(_quadros_no_voo) / CHAVE_SOBE
		return _de.lerp(alto, 1.0 - (1.0 - k) * (1.0 - k))
	var k2 := clampf(float(_quadros_no_voo - CHAVE_SOBE) / CHAVE_VOA, 0.0, 1.0)
	var alvo := _soleira_global + FECHADURA
	var meio := alto.lerp(alvo, 0.5) + Vector2(0, -14)
	var a := alto.lerp(meio, k2)
	var b := meio.lerp(alvo, k2)
	return a.lerp(b, k2).round()


func _perto(p: Player) -> bool:
	var meia := FolhasPortaoTopo.LARGURA * 0.5
	var face := _soleira.x - meia if _sentido > 0 else _soleira.x + meia
	var dx: float = (face - p.position.x) * _sentido
	return absf(p.position.y - _soleira.y) < 4.0 and dx >= 0.0 and dx <= ALCANCE


func _avisar() -> void:
	var agora: int = _quadro_de_fisica.call()
	if agora <= _aviso_ate:
		return
	_aviso_ate = agora + QUADROS_ENTRE_AVISOS
	_audio.play_sfx("denied")
	_legendas.legendar([AVISO], 2.6, false)
