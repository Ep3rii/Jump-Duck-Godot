class_name PassageirosPlataforma
extends RefCounted
## Quem esta em cima de uma plataforma que se move (plataforma movel, tronco boiando, lustre): o pato
## vivo e as caixas paradas com o pe encostando no topo do retangulo. Contrato: Player e Caixa
## implementam carry_by(delta, plataforma), que a plataforma chama depois de se mover.


static func em_cima(arvore: SceneTree, retangulo: Rect2) -> Array:
	var sonda := Rect2(retangulo.position.x, retangulo.position.y - 1.0, retangulo.size.x, 1.0)
	var passageiros := []
	for pato: Player in arvore.get_nodes_in_group("player"):
		var mascara := pato.get_mask()
		if pato.corpo.player_state != "dead" and sonda.intersects(mascara) and not retangulo.intersects(mascara):
			passageiros.append(pato)
	for caixa: Caixa in arvore.get_nodes_in_group("caixa"):
		var area := caixa.get_rect()
		if caixa.corpo.state == "idle" and sonda.intersects(area) and not retangulo.intersects(area):
			passageiros.append(caixa)
	return passageiros
