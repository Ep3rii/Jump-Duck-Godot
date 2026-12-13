class_name TiraChefe
extends RefCounted
## Leitura e desenho das tiras de quadros dos chefes (chefe_gaviao.png, chefe_jacare.png e o
## rodopio da derrota do gaviao): as duas tiras sao cortadas pela largura real do quadro (uma
## arte refeita com outro tamanho nao desalinha) e desenhadas espelhadas quando o chefe olha
## para a esquerda (a arte olha para a direita).


## Quadros por linha da tira; sem a textura, a contagem da arte atual (reserva).
static func quadros_na_tira(textura: Texture2D, largura_quadro: float, reserva: int) -> int:
	if textura == null:
		return reserva
	return maxi(1, roundi(textura.get_width() / largura_quadro))


## Desenha em 'ci' a regiao 'origem' da tira em 'destino' (relativo ao chefe), espelhada se
## 'espelha', deslocada por 'deslocamento' (tremor e ajustes so do desenho).
static func desenhar_quadro(ci: CanvasItem, textura: Texture2D, destino: Rect2, origem: Rect2,
		espelha: bool, deslocamento := Vector2.ZERO) -> void:
	ci.draw_set_transform(deslocamento, 0.0, Vector2(-1, 1) if espelha else Vector2.ONE)
	ci.draw_texture_rect_region(textura, destino, origem)
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
