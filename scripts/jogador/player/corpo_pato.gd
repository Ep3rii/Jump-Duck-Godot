class_name CorpoPato
extends RefCounted
## Estado fisico do pato, compartilhado pelos modulos de scripts/jogador/player/: velocidades,
## pulos, estado (alive/hurt/...), agua, cipo, caixa carregada e folego. O player.gd expoe estes
## campos com os nomes de sempre (spdv, player_state, swim...) para cenas, inimigos e testes.
##
## A posicao e o z sao os do proprio no do pato: guardar uma copia aqui obrigaria a sincronizar
## a cada chamada de fora (caixa, plataforma e testes mexem em position a qualquer momento).

## Folego: 5 s debaixo d'agua.
const AIR_MAX := 300
## Pulo simples: o pe sobe 30 px (3,75 + 3,5 + ... + 0,25), nao sobe 2 blocos; o duplo no apice
## chega a 60 px (sobe 3 blocos, nao 4). Pular da agua e do cipo usam o mesmo valor e o quique
## do pisao e 0,8 dele (19,5 px). tools/fases/alcance_pulo.py tem de acompanhar este numero.
const SPD_PULO := -3.75
const SPD_ANDANDO := 2.0
const GRAVIDADE := 0.25
const QUEDA_MAX := 6.0
## Pausa no pico do pulo (pedido 2026-12-13): 12 quadros (0,2 s) parado no ar antes de cair. Nao
## muda a altura. Na pausa o pato anda a metade (PICO_ANDAR): com a velocidade cheia o pulo
## correndo ganharia ~24 px e passaria das pedras que caem (vaos de 2 com pedras de 3 blocos).
const PICO_QUADROS := 12
const PICO_ANDAR := 0.5

var spdh: float = 0.0
var spdv: float = 0.0
var jump_buffer: int = 0
var pulos: int = 2
var player_state: String = "alive"  # alive | hurt | dead | saindo (fim da fase) | auto | chegando
var invulnerability_timer: int = 0
var state_timer: int = 0
var fall_start_y: float = -1.0
var xscale: int = 1  # image_xscale: 1 = olhando p/ direita, -1 = esquerda
var move: int = 0
var knockback_dir: int = 0
var carrying: Caixa = null  # caixa acima da cabeca
var climbing: bool = false
var swim: String = "none"  # none | surface (boiando) | dive (mergulhado)
var air: int = AIR_MAX
var pico_restante: int = 0  # quadros que ainda faltam da pausa no pico

var posicao: Vector2:
	get:
		return _no_do_pato.position
	set(valor):
		_no_do_pato.position = valor
var z_do_pato: int:
	get:
		return _no_do_pato.z_index
	set(valor):
		_no_do_pato.z_index = valor

var _no_do_pato: Node2D


## no_do_pato: so a posicao e o z_index dele sao usados.
func _init(no_do_pato: Node2D) -> void:
	_no_do_pato = no_do_pato


## Gravidade de um quadro, limitada a velocidade maxima de queda.
func cair_um_quadro() -> void:
	spdv = minf(spdv + GRAVIDADE, QUEDA_MAX)


## Gravidade do pato no controle: ao parar de subir, fica PICO_QUADROS parado no ar. Qualquer
## impulso nesse meio tempo (pulo duplo, quique, corrente de ar) muda spdv e cancela a pausa.
func cair_com_pico() -> void:
	if pico_restante > 0 and spdv == 0.0:
		pico_restante -= 1
		return
	pico_restante = 0
	var subia := spdv < 0.0
	cair_um_quadro()
	if subia and spdv >= 0.0:
		spdv = 0.0
		pico_restante = PICO_QUADROS
