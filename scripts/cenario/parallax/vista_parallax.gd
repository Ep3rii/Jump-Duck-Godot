extends RefCounted
## Retrato do quadro que o fundo da fase desenha: o CanvasItem onde desenhar, o canto superior esquerdo
## da camera (ja na grade de 1 px), o tamanho da tela, o tamanho da sala e o relogio proprio do
## fundo. O no principal (parallax.gd) monta um por quadro a partir do autoload Game; as camadas
## so leem daqui, sem buscar nada no autoload nem na arvore.
##
## Duas referencias: a TELA (o ceu: longe demais para andar com a camera) e o NIVEL (prender_ao_nivel:
## o que tem lugar no chao). As camadas usam base_da_camada() e inicio_da_tira() e servem para as duas.

var canvas: CanvasItem
var x: float
var y: float
var largura: float
var altura: float
var sala_largura: float
var sala_altura: float
## Tempo proprio do fundo (para de contar quando o jogo pausa: as nuvens nao "pulam").
var tempo_ms: float

var _no_nivel := false
var _base := 0.0
var _origem := 0.0


func _init(onde: CanvasItem, canto_x: float, canto_y: float, tamanho: Vector2, sala: Vector2,
		relogio_ms: float) -> void:
	canvas = onde
	x = canto_x
	y = canto_y
	largura = tamanho.x
	altura = tamanho.y
	sala_largura = sala.x
	sala_altura = sala.y
	tempo_ms = relogio_ms


## Passa a medir a partir do nivel: 'base' = y do mundo da base do cenario; 'origem' = x do mundo onde
## a primeira tira comeca.
func prender_ao_nivel(base: float, origem: float) -> void:
	_no_nivel = true
	_base = base
	_origem = origem


## Y da base de uma camada: 'acima' px acima da base da tela ou do cenario do nivel.
func base_da_camada(acima: float) -> float:
	return (_base if _no_nivel else y + altura) - acima


## X do mundo onde desenhar a primeira repeticao de uma tira de 'periodo' px que ja andou 'andou' px
## sozinha (vento). Na tela, 'fator' diz quanto ela acompanha a camera (0 = parada, 1 = no nivel).
func inicio_da_tira(periodo: float, andou := 0.0, fator := 0.0) -> float:
	var rolou := x - _origem if _no_nivel else x * fator
	return x - fposmod(rolou + andou, periodo)


## Cor da paleta escrita como 0xRRGGBB (como nos scripts de arte).
static func cor_hex(hex: int) -> Color:
	return Color8((hex >> 16) & 0xff, (hex >> 8) & 0xff, hex & 0xff)


## 1 pixel do jogo = 1 pixel da arte: as camadas param sempre na grade.
static func grade(valor: float) -> float:
	return floorf(valor)
