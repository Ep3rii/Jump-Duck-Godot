"""Tipos de objeto das fases: cena de cada um, grupo (no pai) com o z_index e as medidas que as
conferencias usam (quem fica em pe, folga da tocha, caixa ocupada)."""

TOCHA = 16  # decoracao.gd: indice de "Tocha" no export_enum (TOCHA := 16)
Z_ESCADAS_FRENTE = -480  # level.gd Z_ESCADAS_FRENTE (o level tambem forca, isto e para o editor)
Z_ESCADAS_FUNDO = -790

# ---------------------------------------------------------------------- cena
CENAS = {
    "block": "block", "porta": "porta", "placa": "placa",
    "plataforma": "plataforma", "plataforma_cai": "plataforma_cai", "vento": "vento",
    "caixa": "caixa", "chave": "chave", "flor": "flor", "vida": "vida", "checkpoint": "checkpoint",
    "saida": "saida", "gaviaozinho": "gaviaozinho", "dica": "dica",
    "player": "player", "decoracao": "decoracao", "arena_chefe": "arena_chefe",
    "gaviao_chefe": "gaviao_chefe", "porta_trono": "porta_trono", "perigo": "perigo",
    "rei_passagem": "rei_passagem", "animal": "animal",
    "corvo": "corvo", "cobra": "cobra", "pena_dourada": "pena_dourada",
    "parede_falsa": "parede_falsa", "guarda_caixas": "guarda_caixas", "lustre": "lustre",
    "lancador_barris": "lancador_barris", "parede_fragil": "parede_fragil", "agua": "agua",
    "passarela": "passarela", "contrapeso": "contrapeso", "roda_relogio": "roda_relogio", "sino": "sino",
    "acionador_toque": "acionador_toque", "tanque_agua": "tanque_agua",
    "estante_deslizante": "estante_deslizante",
    "veneziana": "veneziana", "ameia_abrigo": "ameia_abrigo", "cesto_vento": "cesto_vento",
    "arcada_muralha": "arcada_muralha", "telhado_torre": "telhado_torre", "cabo_da_ponte": "cabo_da_ponte",
    "agua_poco": "agua_poco", "bolsao_de_ar": "bolsao_de_ar", "baldes_bica": "baldes_bica", "roda_dagua": "roda_dagua",
    "bando": "bando", "gaiola_presa": "gaiola_presa", "telhado_fraco": "telhado_fraco",
    "trancas_viveiro": "trancas_viveiro", "viveiro_ferro": "viveiro_ferro", "parede_interna": "parede_interna",
    "rei_cacador": "rei_cacador", "portao_de_ferro": "portao_de_ferro",
}
# grupo de cada tipo (no pai) e z_index do grupo
GRUPO = {
    "decoracao": "Decoracao", "block": "Mecanicas", "porta": "Mecanicas", "placa": "Mecanicas",
    "plataforma": "Mecanicas", "plataforma_cai": "Mecanicas",
    "vento": "Mecanicas", "arena_chefe": "Mecanicas", "porta_trono": "Mecanicas",
    "perigo": "Mecanicas", "caixa": "Itens", "chave": "Itens",
    "flor": "Itens", "vida": "Itens",
    "checkpoint": "Itens", "saida": "Itens", "gaviaozinho": "Entidades",
    "corvo": "Entidades", "cobra": "Entidades", "pena_dourada": "Itens", "parede_falsa": "Mecanicas",
    "guarda_caixas": "Mecanicas", "lustre": "Mecanicas",
    "lancador_barris": "Mecanicas", "parede_fragil": "Mecanicas", "agua": "Agua", "passarela": "Mecanicas",
    "contrapeso": "Mecanicas", "roda_relogio": "Mecanicas", "sino": "Mecanicas",
    "acionador_toque": "Mecanicas", "tanque_agua": "Agua", "estante_deslizante": "Mecanicas",
    "veneziana": "Mecanicas", "ameia_abrigo": "Mecanicas", "cesto_vento": "Mecanicas",
    "arcada_muralha": "Decoracao", "telhado_torre": "Mecanicas", "cabo_da_ponte": "Mecanicas",
    "agua_poco": "Agua", "bolsao_de_ar": "Mecanicas", "baldes_bica": "Mecanicas", "roda_dagua": "Mecanicas",
    "bando": "Entidades", "gaiola_presa": "Mecanicas", "telhado_fraco": "Mecanicas",
    "trancas_viveiro": "Mecanicas", "viveiro_ferro": "Decoracao", "parede_interna": "Decoracao",
    "rei_cacador": "Entidades", "portao_de_ferro": "Mecanicas",
    "gaviao_chefe": "Entidades", "rei_passagem": "Entidades", "dica": "Dicas", "animal": "Dicas",
    "player": "Jogador",
}
Z = {"Agua": -480, "Decoracao": -850, "Mecanicas": -750, "Itens": -700, "Entidades": -600, "Dicas": -450,
     "Jogador": -500}
# objetos que ficam em pe no chao (conferir_apoio) e meia largura que a tocha evita na frente
EM_PE = ("flor", "vida", "checkpoint", "saida", "player", "chave", "caixa", "dica", "animal", "pena_dourada")
AFASTA_TOCHA = {"flor": 16, "vida": 16, "checkpoint": 20, "saida": 24, "chave": 16, "caixa": 20,
                "dica": 24, "animal": 20, "placa": 24, "porta": 24, "porta_trono": 48,
                "decoracao": 20, "player": 16}
# caixa aproximada (x0, x1, y0, y1) dos objetos que a decoracao nao pode cobrir
CAIXA_OBJ = {"flor": (-8, 8, -16, 0), "vida": (-8, 8, -16, 0), "chave": (-8, 8, -16, 0),
             "dica": (-12, 12, -24, 0), "animal": (-8, 8, -16, 0), "saida": (-16, 16, -32, 0), "caixa": (-8, 8, -16, 0),
             "gaviaozinho": (-14, 14, -16, 14),
             "corvo": (-13, 13, -13, 14), "cobra": (-11, 11, -16, 0),
             "player": (-8, 8, -16, 0), "porta": (0, 16, -48, 0),
             "portao_de_ferro": (0, 48, -160, 0), "placa": (0, 32, -8, 0)}
# mascara do gaviaozinho (gaviaozinho.gd): +-8 px em x em volta do corpo
GAVIAOZINHO_MASK = 8
