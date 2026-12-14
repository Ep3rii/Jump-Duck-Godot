extends RefCounted
## Retrato do quadro que o parallax desenha: o CanvasItem onde desenhar, o canto superior esquerdo
## da camera (ja na grade de 1 px), o tamanho da tela, o tamanho da sala e o relogio proprio do
## fundo. O no principal (parallax.gd) monta um por quadro a partir do autoload Game; as camadas
## so leem daqui, sem buscar nada no autoload nem na arvore.

var canvas: CanvasItem
var x: float
var y: float
var largura: float
var altura: float
var sala_largura: float
var sala_altura: float
## Tempo proprio do fundo (para de contar quando o jogo pausa: as nuvens nao "pulam").
var tempo_ms: float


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


## Pedido 2026-12-13: o projeto nao tem mais parallax. As camadas do ceu aberto ficam paradas na
## tela (um cenario pintado atras da fase); so o vento e o relogio as mexem. Os fatores de cada
## camada continuam nas tabelas (historico/arte), mas nao deslocam mais nada.
const SEM_PARALLAX := true


## Quanto a camada rola na horizontal com a camera (0 sem parallax: parada na tela).
func rolagem_x(fator: float) -> float:
	return 0.0 if SEM_PARALLAX else x * fator


## Y da base de uma camada: 'acima' px acima da base da tela (sem parallax ela nao desce quando a
## camera sobe; com ele, desceria mais devagar que o mundo: fator_y).
func base_da_camada(fator_y: float, acima: float) -> float:
	return base_da_camada_em(y, altura, sala_altura, 0.0 if SEM_PARALLAX else fator_y, acima)


static func base_da_camada_em(vy: float, vh: float, altura_sala: float, fator_y: float,
		acima: float) -> float:
	return vy + vh - acima + (altura_sala - vh - vy) * fator_y


## Cor da paleta escrita como 0xRRGGBB (como nos scripts de arte).
static func cor_hex(hex: int) -> Color:
	return Color8((hex >> 16) & 0xff, (hex >> 8) & 0xff, hex & 0xff)


## 1 pixel do jogo = 1 pixel da arte: as camadas param sempre na grade.
static func grade(valor: float) -> float:
	return floorf(valor)
