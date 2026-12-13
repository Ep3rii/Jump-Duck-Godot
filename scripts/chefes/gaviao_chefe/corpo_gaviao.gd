class_name CorpoGaviao
extends CorpoChefe
## Estado do Rei Gaviao (gaviao_chefe.gd) dividido pelos modulos de scripts/chefes/gaviao_chefe/:
## etapa, mergulhos que faltam, velocidade, alvo, as travas do golpe e da caixa, e as medidas da
## arena. As medidas vem dos @export do no (as fases so as definem na cena) e sao copiadas uma
## vez quando ele fica pronto.
##
## state: espera | fala | fuga | voo | aviso | mergulho | queda (so no duelo) | subida |
## preparar | carga_aviso | investida | caindo (caixa) | atordoado | transicao

## Distancia do centro ate a parede quando a investida bate (a cauda e o bico tem ~24 px).
const MARGEM_PAREDE := 26.0
const MARGEM_VOO := 28.0

var stage: int = 1
var dives_left: int = 3
var hits_in_stun: int = 0
var vel: Vector2 = Vector2.ZERO
## Destino do mergulho (onde o pato estava) ou da preparacao da investida (perto da parede).
var alvo: Vector2 = Vector2.ZERO
var merg_t: float = 0.0  ## quadros desde o comeco do mergulho (a asa fecha por etapas so uma vez)
## Ja levou 1 golpe neste ataque (fora do atordoado): nao leva outro ate o proximo aviso ou
## carga_aviso. Garante 1 golpe por ataque, mesmo que o pato o alcance de novo.
var golpe_no_ataque: bool = false
## A caixa arremessada pode atordoa-lo agora? false depois de um atordoamento por caixa, true de
## novo quando ele volta a atacar (aviso / carga_aviso), ao comecar ou reiniciar a luta.
var caixa_pronta: bool = true
## Quantas vezes a caixa o atordoou (testes e HUD de depuracao).
var atordoado_por_caixa: int = 0
var chave_solta: bool = false  ## duelo: a chave dourada ja caiu
var pos_inicial: Vector2 = Vector2.ZERO

## Paredes e chao da arena (px), altura do voo e modo duelo (gaviao_chefe.gd).
var limite_esq: float
var limite_dir: float
var chao: float
var altura_voo: float
var duelo: bool


func _init(no_do_chefe: Enemy, esq: float, dir_arena: float, chao_arena: float, voo_altura: float,
		modo_duelo: bool) -> void:
	super(no_do_chefe)
	limite_esq = esq
	limite_dir = dir_arena
	chao = chao_arena
	altura_voo = voo_altura
	duelo = modo_duelo
	pos_inicial = no_do_chefe.position


## Onde ele espera a luta: no duelo fica fora da sala, no alto (a luta abre com a entrada voando,
## FalasGaviao.comecar_entrada); na luta final, no proprio lugar.
func posicao_de_espera() -> Vector2:
	if duelo:
		return pos_inicial + Vector2(48.0, -200.0)
	return pos_inicial


## Duelo: onde ele para no alto para as falas de antes da luta (batendo as asas).
func ponto_da_fala() -> Vector2:
	return Vector2(pos_inicial.x, altura_voo)


## Golpes levados (0..9).
func golpes() -> int:
	return clampi(max_hp - hp, 0, max_hp)


func meio_da_arena() -> float:
	return (limite_esq + limite_dir) * 0.5


## Vira a cabeca para o pato (empate: olha para a direita).
func olhar_para(p: Node2D) -> void:
	if p != null:
		dir = 1 if p.position.x >= posicao.x else -1


## Ataque novo (aviso do mergulho, raspar as garras): aceita 1 golpe de novo e a caixa volta a
## atordoar.
func comecar_ataque() -> void:
	golpe_no_ataque = false
	caixa_pronta = true


## Corpo inteiro numa posicao (a mascara do Enemy e o choque da investida).
func mascara_em(p: Vector2) -> Rect2:
	return Rect2(roundf(p.x) - 18.0, roundf(p.y) - 14.0, 36.0, 22.0)


## Corpo mais baixo e estreito do mergulho e da queda (base em centro + 8).
func caixa_do_mergulho(p: Vector2) -> Rect2:
	return Rect2(roundf(p.x) - 16.0, roundf(p.y) - 10.0, 32.0, 18.0)
