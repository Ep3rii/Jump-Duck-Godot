extends RefCounted
## Retrato do quadro que o fundo da fase desenha: o CanvasItem onde desenhar, o canto superior esquerdo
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


## Y da base de uma camada do ceu aberto: 'acima' px acima da base da tela. Nao ha parallax
## (pedido 2026-12-13): as camadas ficam paradas na tela e so o vento e o relogio as mexem.
func base_da_camada(acima: float) -> float:
	return y + altura - acima


## Cor da paleta escrita como 0xRRGGBB (como nos scripts de arte).
static func cor_hex(hex: int) -> Color:
	return Color8((hex >> 16) & 0xff, (hex >> 8) & 0xff, hex & 0xff)


## 1 pixel do jogo = 1 pixel da arte: as camadas param sempre na grade.
static func grade(valor: float) -> float:
	return floorf(valor)
