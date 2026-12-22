class_name ArDebaixoDagua
extends RefCounted
## Onde quem mergulha respira sem subir: coluna de bolhas (fase 3) e bolsao de ar (fase 9).

const AR_POR_QUADRO := 6  # do vazio ao cheio em menos de 1 s


static func encher(pato: Player, area: Rect2) -> void:
	if pato != null and pato.corpo.swim == "dive" and area.intersects(pato.get_mask()):
		pato.corpo.air = mini(CorpoPato.AIR_MAX, pato.corpo.air + AR_POR_QUADRO)
