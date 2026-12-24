class_name PassageirosPlataforma
extends RefCounted
## Quem esta em cima de uma plataforma que se move (plataforma movel, tronco boiando, lustre): o pato
## vivo e as caixas paradas com o pe encostando no topo do retangulo. Contrato: Player e Caixa
## implementam carry_by(delta, plataforma), que a plataforma chama depois de se mover.
##
## Desvio do desenho: a colisao anda em pixel inteiro (com meio pixel o pe do pato entraria na plataforma),
## e a 0,5 px por quadro a imagem saia aos saltos. Quem se move assim tem desvio_do_desenho() -> Vector2, a
## fracao que o arredondamento tirou, e quem esta em cima e desenhado com a mesma fracao.


static func em_cima(arvore: SceneTree, retangulo: Rect2) -> Array:
	var passageiros := []
	for pato: Player in arvore.get_nodes_in_group("player"):
		var mascara := pato.get_mask()
		if pato.corpo.player_state != "dead" and _pisa(mascara, retangulo):
			passageiros.append(pato)
	for caixa: Caixa in arvore.get_nodes_in_group("caixa"):
		var area := caixa.get_rect()
		if caixa.corpo.state == "idle" and _pisa(area, retangulo):
			passageiros.append(caixa)
	return passageiros


## Desvio do desenho de quem segura um corpo com esta mascara (ZERO = chao parado ou no ar).
static func desvio_do_apoio(arvore: SceneTree, mascara: Rect2) -> Vector2:
	for plataforma: Node2D in arvore.get_nodes_in_group("plataforma"):
		if plataforma.has_method("desvio_do_desenho") and _pisa(mascara, plataforma.get_rect()):
			return plataforma.desvio_do_desenho()
	for caixa: Caixa in arvore.get_nodes_in_group("caixa"):
		if caixa.corpo.state == "idle" and _pisa(mascara, caixa.get_rect()):
			return caixa.desvio_do_desenho()
	return Vector2.ZERO


## O pe do corpo encosta no topo do retangulo, sem entrar nele?
static func _pisa(mascara: Rect2, retangulo: Rect2) -> bool:
	var sonda := Rect2(retangulo.position.x, retangulo.position.y - 1.0, retangulo.size.x, 1.0)
	return sonda.intersects(mascara) and not retangulo.intersects(mascara)
