class_name RodopioDerrotaGaviao
extends Node2D
## Derrota do Rei Gaviao (bloco B_DERROTA da linha de dano final), num no proprio: o chefe some
## na hora (a arena e os testes contam com isso) e este rodopio (16 quadros, uma volta) sobe,
## cai ate o chao e some em quadriculado (alfa do material_dither, pixel cheio ou vazio). O
## quadro e desenhado com o mesmo pivo do chefe, para nao pular na troca.

const FxDither := preload("res://scripts/nucleo/pixelfx.gd")
const Sprites := preload("res://scripts/nucleo/sprites.gd")
const QUADRO_FPS := 2.0  # quadros de fisica por quadro da arte (uma volta em ~0,5 s)
const GRAVIDADE := 0.18
const SUMIR := 40.0

var textura: Texture2D
var lado := 48.0
var linha := 0
var pivo := TiraGaviao.PIVO
var fundo := 47.0  # linha opaca mais baixa dos quadros do rodopio
var chao := 192.0
var espelha := false
var _estado_jogo: EstadoJogo
var _t := 0.0
var _vy := -3.2
var _y := 0.0
var _no_chao := -1.0


## O rodopio no lugar do chefe (posicao, lado para onde olhava); null se a tira gravada nao tem
## o bloco da derrota (arte antiga: fica o poof generico do Enemy).
static func criar(estado_jogo: EstadoJogo, chao_da_arena: float, olhando: int,
		posicao: Vector2) -> RodopioDerrotaGaviao:
	if not TiraGaviao.tem_bloco(TiraGaviao.B_DERROTA):
		return null
	var qa := TiraGaviao.quadro_arte()
	var d := RodopioDerrotaGaviao.new()
	d._estado_jogo = estado_jogo
	d.textura = Sprites.art(TiraGaviao.ARTE)
	d.lado = qa.x
	d.linha = int(qa.z) - 1
	d.pivo = TiraGaviao.pivo()  # o mesmo pivo do chefe: o rodopio comeca onde o sprite estava
	# pouso: a linha opaca mais baixa do rodopio (o maior fundo dos 16 quadros) encosta no chao
	var maior_fundo := TiraGaviao.fundo_do_bloco(TiraGaviao.B_DERROTA)
	d.fundo = float(maior_fundo) if maior_fundo >= 0 else qa.y - 1.0
	d.chao = chao_da_arena
	d.espelha = olhando < 0
	d.position = posicao.round()
	return d


func _ready() -> void:
	material = FxDither.material_dither()
	_y = position.y


func _physics_process(_delta: float) -> void:
	if _estado_jogo.game_state != "playing":
		return
	_t += 1.0
	if _no_chao < 0.0:
		_cair()
	else:
		_sumir()
	position.y = roundf(_y)
	queue_redraw()


func _draw() -> void:
	if textura == null:
		return
	var q := TiraGaviao.B_DERROTA + int(_t / QUADRO_FPS) % 16
	TiraChefe.desenhar_quadro(self, textura, Rect2(-pivo, Vector2(lado, lado)),
		Rect2(q * lado, linha * lado, lado, lado), espelha)


func _cair() -> void:
	_vy += GRAVIDADE
	_y += _vy
	# a linha 'fundo' do quadro ocupa [y - pivo.y + fundo, +1): termina no chao
	var pouso := chao - fundo - 1.0 + pivo.y
	if _vy > 0.0 and _y > pouso:
		_y = pouso
		_no_chao = _t


func _sumir() -> void:
	modulate.a = clampf(1.0 - (_t - _no_chao) / SUMIR, 0.0, 1.0)
	if _t - _no_chao > SUMIR:
		queue_free()
