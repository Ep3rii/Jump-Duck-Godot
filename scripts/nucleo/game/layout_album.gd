class_name LayoutAlbum
extends RefCounted
## Botoes do ALBUM DO PATO (pedido 2026-12-21; abre pelo mapa da aventura): uma casinha por
## chapeu (a primeira e "sem chapeu"), lado a lado, e o VOLTAR. Penas, medalhas e bichos so
## aparecem desenhados (TelaAlbumUi).

const CHAPEUS_Y := 132
const CASINHA := 26
const PASSO := 34


static func botoes() -> Array:
	var ids: Array[String] = [""]
	for c: Dictionary in Chapeus.LISTA:
		ids.append(c["id"])
	var primeiro := LayoutMenus.CENTRO_X - int(PASSO * (ids.size() - 1) / 2.0)
	var out := []
	for i in ids.size():
		var nome: String = "SEM CHAPÉU" if ids[i].is_empty() else Chapeus.dados(ids[i])["nome"]
		out.append(LayoutMenus.ui_caixa(primeiro + i * PASSO, CHAPEUS_Y, CASINHA, CASINHA, nome,
			{"chapeu": ids[i]}))
	out.append(LayoutMenus.ui_rect(168, 90, 12, "VOLTAR"))
	return out
