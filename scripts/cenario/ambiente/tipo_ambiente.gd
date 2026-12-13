class_name TipoAmbiente
extends RefCounted
## Tipos do Ambiente (ambiente.gd): o tipo da fase (e de cada bichinho) e o estilo de chao de
## cada camada de blocos, mais o hash por posicao que deixa as escolhas sempre iguais.

## Tipo da fase e do bicho: borboleta (fazenda), libelula (lago), poeira na luz (torre) ou
## vaga-lume (brejo).
enum Tipo { FAZENDA, LAGO, TORRE, BREJO }
## Estilo de chao da camada (pelo tileset): grama da fazenda, grama umida ou brejo. A ordem conta:
## na mesma coluna o brejo vence a grama umida (maior valor).
enum Chao { GRAMA, UMIDA, BREJO }

const BLOCO := 16.0


## Estilo do chao da camada pelo nome da textura do tileset.
static func chao_da_camada(camada: TileMapLayer) -> Chao:
	var caminho := TilesetCamada.caminho_textura(camada)
	if caminho.contains("brejo"):
		return Chao.BREJO
	if caminho.contains("umida"):
		return Chao.UMIDA
	return Chao.GRAMA


## Numero de 0 a 999 fixo para a celula (e o 'salt' de cada escolha).
static func hash_celula(c: Vector2i, salt: int) -> int:
	return absi((c.x * 73856093) ^ (c.y * 19349663) ^ (salt * 83492791)) % 1000


## Celula de 16 px (coordenadas do mundo) do ponto p.
static func celula_do_ponto(p: Vector2) -> Vector2i:
	return Vector2i(floori(p.x / BLOCO), floori(p.y / BLOCO))
