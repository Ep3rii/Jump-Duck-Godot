class_name TemasFundo
extends RefCounted
## O fundo de cada fase, na mesma ordem do enum FundoFase.tema. Os tiles de cada peca sao um TileSet de
## assets/tilesets/fundo/ (tools/arte/revisao_46_tilesets_fundo.py).
## - ceu: linha do atlas do ceu (a hora do dia); tinta e nuvem: cor das camadas; luz: luz ambiente;
## - astro_lugar: coluna e altura (linhas acima da base) do sol ou da lua, se nao for o de sempre;
## - horizonte, marco, torre, perto: pecas do ar livre ("" = sem); torre_sobe = tiles acima da base;
## - parede, janela: pecas da torre por dentro (janela = coluna do atlas das janelas).

enum Tema { CAMPO, FAZENDA, CAMINHO, BREJO, BREJO_FUNDO, CORREDOR, TRONO, ESCADARIA, VENTO, POCO, TOPO, NOITE }

const DIA := Color(1, 1, 1)
const TINTA_BREJO := Color(0.78, 0.9, 0.8)
const NUVEM_BREJO := Color(0.8, 0.88, 0.84)
const LUZ_BREJO := Color(0.86, 0.95, 0.88)
const LUZ_TORRE_TARDE := Color(0.66, 0.62, 0.8)
const LUZ_TORRE_NOITE := Color(0.6, 0.62, 0.85)

const TEMAS: Array[Dictionary] = [
	{"ceu": 0, "tinta": DIA, "nuvem": DIA, "luz": DIA, "astro": "sol", "horizonte": "", "marco": "",
		"torre": "torre_muito_longe", "torre_sobe": 6, "perto": "colinas_perto"},
	{"ceu": 0, "tinta": DIA, "nuvem": DIA, "luz": DIA, "astro": "sol", "horizonte": "horizonte_fazenda",
		"marco": "marco_fazenda", "torre": "torre_muito_longe", "torre_sobe": 6, "perto": "colinas_perto"},
	{"ceu": 1, "tinta": DIA, "nuvem": DIA, "luz": DIA, "astro": "sol", "horizonte": "horizonte_caminho",
		"marco": "marco_caminho", "torre": "torre_longe", "torre_sobe": 6, "perto": "colinas_perto_estrada"},
	{"ceu": 5, "tinta": TINTA_BREJO, "nuvem": NUVEM_BREJO, "luz": LUZ_BREJO, "astro": "", "brejo": true,
		"horizonte": "horizonte_brejo", "marco": "marco_brejo", "torre": "torre_media", "torre_sobe": 4,
		"perto": "brejo_perto"},
	{"ceu": 5, "tinta": TINTA_BREJO, "nuvem": NUVEM_BREJO, "luz": LUZ_BREJO, "astro": "", "brejo": true,
		"horizonte": "horizonte_pantano", "marco": "marco_pantano", "torre": "torre_perto", "torre_sobe": 4,
		"perto": "brejo_perto"},
	{"parede": "parede_corredor", "janela": 0, "luz": LUZ_TORRE_TARDE, "luz_janela": Color(1.0, 0.78, 0.7)},
	{"parede": "parede_trono", "janela": 1, "luz": LUZ_TORRE_TARDE, "luz_janela": Color(1.0, 0.78, 0.7),
		"dourado": true},
	{"parede": "parede_escadaria", "janela": 2, "luz": LUZ_TORRE_NOITE, "luz_janela": Color(0.7, 0.8, 1.0)},
	{"parede": "parede_vento", "janela": 3, "luz": LUZ_TORRE_NOITE, "luz_janela": Color(0.7, 0.8, 1.0)},
	{"parede": "parede_poco", "janela": 4, "luz": LUZ_TORRE_NOITE, "luz_janela": Color(0.7, 0.8, 1.0)},
	{"ceu": 6, "tinta": Color(0.74, 0.68, 0.78), "nuvem": Color(0.56, 0.56, 0.68), "luz": Color(0.84, 0.76, 0.8),
		"astro": "sol", "horizonte": "horizonte_topo", "marco": "marco_topo", "torre": "", "perto": ""},
	{"ceu": 4, "tinta": Color(0.4, 0.44, 0.64), "nuvem": Color(0.36, 0.41, 0.6), "luz": LUZ_TORRE_NOITE,
		"astro": "lua", "astro_lugar": Vector2i(26, 37), "horizonte": "horizonte_topo", "marco": "", "torre": "",
		"perto": ""},
]


static func do_tema(tema: Tema) -> Dictionary:
	return TEMAS[tema]


static func por_dentro(tema: Tema) -> bool:
	return TEMAS[tema].has("parede")


static func eh_brejo(tema: Tema) -> bool:
	return TEMAS[tema].get("brejo", false)
