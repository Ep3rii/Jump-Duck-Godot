extends RefCounted
## Alvos que algo aciona: a placa de pressao liga e desliga os dela; inimigos e o chefe jacare,
## derrotados, ligam os deles (abrem o caminho). Contrato (sem classe base comum): o alvo
## implementa set_active(on: bool) -- porta.gd, plataforma.gd, arena_chefe.gd, checkpoint.gd e tronco_boiando.gd.
## Uso: const AlvosAcionados := preload("res://scripts/nucleo/alvos_acionados.gd")


## Chama set_active(ligado) em cada alvo (caminhos relativos a 'dono') e devolve os caminhos
## preenchidos que nao levam a no nenhum (quem chamou decide se avisa).
static func acionar(dono: Node, caminhos: Array[NodePath], ligado: bool) -> Array[NodePath]:
	var ausentes: Array[NodePath] = []
	for path in caminhos:
		var alvo := dono.get_node_or_null(path)
		if alvo == null and not path.is_empty():
			ausentes.append(path)
		if alvo != null and alvo.has_method("set_active"):
			alvo.set_active(ligado)
	return ausentes
