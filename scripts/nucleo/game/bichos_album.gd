class_name BichosAlbum
extends RefCounted
## Bichos do ALBUM DO PATO, na ordem dos retratos (ui/album_bichos.png, 16x16 cada; o ultimo
## retrato e o "?" de quem ainda nao foi encontrado). O id e o 'bicho' do animal.gd ou o nome do
## script do inimigo.

const IDS: Array[String] = ["galinha", "porco", "vaca", "ovelha", "sapo", "coruja", "raposa",
	"jacare", "gaviaozinho", "aguia", "cobra", "corvo", "jacare_chefe", "gaviao_chefe"]
const QUADRO_DESCONHECIDO := 14


## Id do album deste no ("" = nao e um bicho do album).
static func id_do_no(no: Node) -> String:
	var id := ""
	if "bicho" in no:
		id = String(no.get("bicho"))
	elif no is Enemy and no.get_script() != null:
		id = (no.get_script() as Script).resource_path.get_file().get_basename()
	return id if id in IDS else ""


static func retrato(indice: int, encontrado: bool) -> int:
	return indice if encontrado else QUADRO_DESCONHECIDO
