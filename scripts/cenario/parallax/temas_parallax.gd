extends RefCounted
## Temas do fundo (mesma ordem dos enums 'tema', 'tema_seguinte' e 'tema_anterior' do
## parallax.gd). Cada um: cenario, hora, torre ao fundo, distancia da torre, andar (por dentro) e
## as pecas extras:
## - estrada: estrada de terra batida pela crista das colinas de perto (o caminho);
## - agua_longe: as colinas de longe dao lugar a margem com o lago ao longe;
## - arvores_mortas: arvores secas entre as colinas (o pantano);
## - torre_enorme: a parede da torre, enorme, toma o lado direito da tela (pantano -> torre);
## - dourado: friso dourado na parede e estandarte em toda janela (corredor -> trono);
## - brejo: brejo raso no lugar das colinas, nevoa e vaga-lumes (brejo_parallax.gd).
##
## Corrente de temas das fases ao ar livre (o FIM de cada fase e exatamente o COMECO da seguinte):
##   tutorial: tema Fazenda      -> tema_seguinte Caminho
##   fase1:    tema Caminho      -> tema_seguinte Brejo        (transicao longa: campo -> brejo)
##   fase2:    tema Brejo        -> tema_seguinte Brejo fundo  (so a torre ao fundo cresce)
##   fase3:    tema Brejo fundo  -> tema_seguinte Base da torre (com comeco_seguinte: na placa a
##             parede da torre para onde o TemaAnterior da fase4 a mostra no primeiro quadro,
##             atras da margem do brejo; o resto da tela continua brejo, como o comeco da fase4)
##   fase4:    tema_anterior Base da torre (anterior_ate = fachada) -> tema Corredor: a fase
##             comeca na beira do brejo, do lado de fora; a esquerda da fachada da torre a tela
##             mostra o brejo com a parede da torre crescendo atras dela, a direita o Corredor
##             (TemaAnterior recortado por RecorteAnterior, clip_children). Depois Trono no fim.

## Fundo proprio de cada fase (pedido 2026-12-21): a peca "horizonte_<nome>" e o horizonte pintado
## do ceu aberto (HorizonteFundo) e "parede_<nome>" a parede do andar da torre (TorrePorDentro).

const TEMAS: Array[Dictionary] = [
	{},  # Nenhum
	{"cenario": 0, "hora": 0, "torre": true, "dist": 0, "andar": 0, "pecas": ["horizonte_fazenda"]},  # Fazenda
	{"cenario": 0, "hora": 1, "torre": true, "dist": 1, "andar": 0,
		"pecas": ["horizonte_caminho", "estrada"]},  # Caminho
	{"cenario": 0, "hora": 2, "torre": true, "dist": 2, "andar": 0, "pecas": ["agua_longe"]},  # Lago
	{"cenario": 0, "hora": 3, "torre": true, "dist": 3, "andar": 0, "pecas": ["arvores_mortas"]},  # Pantano
	{"cenario": 0, "hora": 5, "torre": false, "dist": 3, "andar": 0,
		"pecas": ["horizonte_pantano", "brejo", "torre_enorme"], "luz": Color(0.66, 0.62, 0.8)},  # Base da torre (fim do brejo)
	{"cenario": 1, "hora": 3, "torre": false, "dist": 0, "andar": 0, "pecas": ["parede_corredor"]},  # Corredor
	{"cenario": 1, "hora": 3, "torre": false, "dist": 0, "andar": 1,
		"pecas": ["parede_trono", "dourado"]},  # Trono
	{"cenario": 1, "hora": 4, "torre": false, "dist": 0, "andar": 2, "pecas": ["parede_escadaria"]},  # Escadaria
	{"cenario": 1, "hora": 4, "torre": false, "dist": 0, "andar": 3, "pecas": ["parede_vento"]},  # Vento
	{"cenario": 1, "hora": 4, "torre": false, "dist": 0, "andar": 3, "pecas": ["parede_poco"]},  # Poco
	{"cenario": 0, "hora": 6, "torre": false, "dist": 0, "andar": 4, "pecas": ["horizonte_topo", "sem_colinas"]},  # Topo (terraco, tarde sombria)
	{"cenario": 0, "hora": 5, "torre": true, "dist": 2, "andar": 0,
		"pecas": ["horizonte_brejo", "brejo"]},  # Brejo
	{"cenario": 0, "hora": 5, "torre": true, "dist": 3, "andar": 0,
		"pecas": ["horizonte_pantano", "brejo"]},  # Brejo fundo
]
## Indices dos temas do brejo (para as cenas e os scripts de fase).
const TEMA_BREJO := 12
const TEMA_BREJO_FUNDO := 13
const TEMA_BASE_DA_TORRE := 5


## Indice que aponta um tema de verdade (0 = Nenhum).
static func tema_valido(indice: int) -> bool:
	return indice > 0 and indice < TEMAS.size()


## Copia das pecas extras do tema (cada no mexe na sua propria lista).
static func pecas_do_tema(indice: int) -> Array:
	return (TEMAS[indice]["pecas"] as Array).duplicate()
