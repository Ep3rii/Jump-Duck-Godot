"""Catalogo das pecas de arte: tamanho do quadro, familia do contorno, tipo de animacao e
(opcional) quadros por linha; e os tamanhos exatos de imagem que o jogo recorta por posicao.
Peca nova entra aqui (o revisao_09_bichos.py injeta as suas tiras antes de conferir)."""
# Familias: 'heroi' 262b44, 'bicho' 3e2731, 'folha' 193c3e, 'pedra' 181425; uma tupla aceita
# qualquer uma delas (peca mista); None = nao confere contorno (fundo, textura que emenda,
# efeito, fonte).
H, B, F, P = "heroi", "bicho", "folha", "pedra"

# nome: (largura do quadro, altura do quadro, familia, tipo[, quadros por linha])
# quadros por linha (opcional): largura da tira / largura do quadro tem de dar exatamente isso
# (o mesmo QUADROS do script do jogo; ex.: scripts/inimigos/jacare.gd, scripts/chefes/gaviao_chefe.gd).
# tipo: 'anim' = laco de 16 (confere distintos); 'estatico' = quadros soltos (estados, pecas);
#       'anim+1' = quadro 0 a parte (ex.: apagado) e o resto em blocos de 16.
CATALOGO = {
    # --- heroi
    "pato_parado": (16, 16, H, "anim"), "pato_correndo": (16, 16, H, "anim"),
    "pato_pulando": (16, 16, H, "anim"), "pato_apice": (16, 16, H, "anim"),
    "pato_caindo": (16, 16, H, "anim"), "pato_mergulhando": (16, 16, H, "anim"),
    "pato_coragem": (16, 16, H, "anim"), "pato_dano": (16, 16, H, "anim"),
    "pato_morte": (16, 16, H, "anim"), "pato_olhando_cima": (16, 16, H, "anim"),
    "pato_olhando_baixo": (16, 16, H, "anim"), "pata": (16, 16, H, "anim"),
    # --- bichos, inimigos e chefes
    "galinha": (16, 16, B, "anim"), "porco": (24, 16, B, "anim"), "ovelha": (24, 16, B, "anim"),
    "vaca": (32, 24, B, "anim"), "raposa": (23, 17, B, "anim", 32),
    # jacares: o verde-escuro 193c3e tambem vale (o plano nao manda regravar o contorno deles)
    "jacare": (32, 14, (B, F), "anim", 48),
    "gaviaozinho": (27, 29, B, "anim", 64),
    "chefe_jacare": (88, 36, (B, F), "anim", 112),  # revisao_32_jacare.py: boca longa, mordida presa no tronco
    "chefe_jacare_rabada": (88, 36, (B, F), "anim", 16),  # revisao_42_jacare_rabada.py: cauda batendo na agua
    "onda_jacare": (32, 16, None, "anim", 16),  # revisao_42_jacare_rabada.py: onda da rabada (efeito)
    "chefe_gaviao": (48, 48, B, "anim", 192),
    # --- itens
    "chave": (16, 16, B, "estatico"), "chave_dourada": (16, 16, B, "anim"),
    "coracao": (16, 16, B, "estatico"), "coracao_grande": (32, 32, B, "anim"),
    "estrela": (16, 16, B, "estatico"), "estrela_mini": (9, 9, B, "estatico"),
    "brilho": (16, 16, None, "anim"),
    "flor": (16, 16, F, "anim"), "flor_unica": (16, 16, (F, B), "anim"),
    "buque_pequeno": (16, 16, (F, B), "anim"), "buque_grande": (16, 16, (F, B), "anim"),
    # --- objetos
    "caixa": (16, 16, B, "estatico"), "feno": (16, 16, B, "estatico"),
    "placa": (16, 16, B, "estatico"), "dica": (16, 20, B, "estatico"),
    "seta": (20, 24, B, "anim"), "ninho": (20, 8, B, "estatico"),  # seta: revisao_16_placa.py
    "pedra_cai": (16, 16, (P, B), "anim"), "porta": (16, 16, None, "estatico"),
    "checkpoint": (14, 28, B, "anim+1"),
    "saida": (20, 48, None, "anim"),  # bandeira antiga: so no laboratorio e na fase de testes
    "cerca_portao": (16, 48, B, "anim"), "cerca_portao_alta": (16, 96, B, "anim"),
    "portao_fazenda": (16, 48, B, "anim"), "portao_torre": (16, 48, (P, B), "anim"),
    "vento": (12, 12, None, "anim"),
    # revisao_33_gaviaozinho.py: vento fino e suave, investida completa do gaviaozinho
    "vento_fino": (16, 16, None, "anim", 16),
    "gaviaozinho_ataque": (27, 29, B, "anim", 48),
    # --- vegetacao
    "junco": (16, 28, F, "anim"),
    # --- texturas que emendam (contorno nao se aplica do mesmo jeito)
    "agua": (16, 16, None, "anim"), "bloco": (16, 16, None, "estatico"),
    "tileset_grama": (16, 16, None, "estatico"), "tileset_pedra": (16, 16, None, "estatico"),
    "fonte": (528, 12, None, "estatico"),
    # --- cenario
    "cenario/arbusto": (48, 28, F, "anim"), "cenario/arvore_copa": (80, 112, F, "anim"),
    "cenario/arvore_jovem_copa": (48, 67, F, "estatico"),
    "cenario/arvore_tronco": (80, 112, B, "estatico"),
    "cenario/arvore_jovem_tronco": (48, 67, B, "estatico"),
    "cenario/celeiro": (152, 108, B, "estatico"), "cenario/celeiro_fundo": (104, 76, B, "estatico"),
    "cenario/cerca": (48, 24, None, "estatico"),
    "cenario/moinho_corpo": (80, 120, B, "estatico"), "cenario/moinho_pas": (96, 96, B, "anim"),
    "cenario/espantalho": (24, 32, B, "anim"),
    "cenario/plantacao_milho": (32, 32, F, "anim"), "cenario/plantacao_repolho": (32, 16, (F, B), "anim"),
    "cenario/plantacao_cenoura": (32, 16, (F, B), "anim"),  # leira de terra (3e2731) na beirada
    "cenario/estandarte": (16, 48, (B, P), "anim"), "cenario/tapete": (16, 8, B, "anim"),
    "cenario/trono": (48, 48, P, "anim"),
    # --- fundos (sem regra de contorno)
    "fundo/sol": (48, 48, None, "anim"), "fundo/tocha": (16, 32, None, "anim"), "cenario/tocha_parede": (8, 16, B, "anim", 16),  # revisao_15_tochas.py
    "cenario/estrada": (16, 16, None, "estatico"),  # revisao_16_estrada.py (topo de terra batida)
    "fundo/bandeira": (20, 44, None, "anim"), "fundo/coluna": (28, 64, None, "estatico"),
    "fundo/janela": (36, 56, None, "estatico"), "fundo/lua": (32, 32, None, "estatico"),
    "fundo/parede": (64, 64, None, "estatico"), "fundo/montanhas": (512, 130, None, "estatico"),
    "fundo/colinas_longe": (512, 90, None, "estatico"),
    "fundo/colinas_perto": (512, 75, None, "estatico"),
    "fundo/nuvem_grande": (96, 32, None, "estatico"), "fundo/nuvem_media": (64, 24, None, "estatico"),
    "fundo/nuvem_pequena": (40, 16, None, "estatico"),
    "fundo/torre_muito_longe": (12, 45, None, "estatico"),
    "fundo/torre_longe": (18, 67, None, "estatico"), "fundo/torre_media": (28, 105, None, "estatico"),
    "fundo/torre_perto": (36, 135, None, "estatico"),
}
# --- revisao de arte (tools/arte/revisao_*.py)
for _n in ("andando", "nadando", "boiando", "carregando_parado", "carregando_correndo",
           "empurrando", "pousando", "pulo_duplo", "susto", "oferece_flor", "pega_flor", "entrega",
           "comemora", "tonto"):
    CATALOGO["pato_" + _n] = (16, 16, H, "anim")
for _b, _t in (("galinha", (16, 16)), ("porco", (24, 16)), ("ovelha", (24, 16)), ("vaca", (32, 24))):
    CATALOGO[_b + "_fala"] = (_t[0], _t[1], B, "anim")
    CATALOGO[_b + "_susto"] = (_t[0], _t[1], B, "anim")
CATALOGO.update({
    "galinha_corre": (16, 16, B, "anim"), "balao_fala": (16, 16, B, "anim"),
    "tontura": (12, 12, None, "anim"), "vida": (16, 16, B, "anim"),
    "coracao_hud": (20, 24, B, "anim"), "estrela_ganha": (16, 16, B, "anim"),
    "brilho_mini": (8, 8, None, "anim"), "fechadura_abrir": (16, 16, B, "anim"),
    "porta_abrir": (16, 48, None, "anim"), "agua_corpo": (16, 16, None, "anim"),
    "casal_final": (36, 16, H, "anim"), "exclamacao": (16, 16, None, "anim"),
    "sombra_gaviao": (48, 8, None, "anim"),
    "ui/logo": (128, 32, P, "anim"), "ui/kit_ui": (24, 24, None, "estatico"),
    "ui/bolha_ar": (8, 8, None, "anim"), "ui/botoes_toque": (16, 16, None, "estatico"),
    "fonte_grande": (792, 54, None, "estatico"),
    "fundo/janela_vista": (24, 46, None, "estatico"),
    "ambiente/borboleta": (8, 8, B, "anim"), "ambiente/libelula": (8, 8, B, "anim"),
    "ambiente/decalques_chao": (8, 8, None, "estatico"), "bolhas": (8, 8, None, "estatico"),
    "particulas": (8, 8, None, "estatico"),
    # revisao_17_caixa.py: caixa de texto (9-slice), seta de ler a placa, seta de passar a fala
    "ui/caixa_texto": (25, 25, None, "estatico"), "ui/fonte_pequena": (414, 10, None, "estatico"),
    "ui/icone_ler": (9, 10, P, "anim", 16), "ui/seta_avancar": (7, 8, P, "anim", 16),
    # revisao_36_icones_fases.py: icones da tela FASES (10 fases e o cadeado), contorno 181425
    "ui/icones_fases": (9, 9, None, "estatico"), "ui/medalha": (9, 9, None, "estatico"),
    # revisao_38_mapa_aventura.py: o mapa do menu e os marcos das fases
    "ui/mapa_aventura": (320, 180, P, "estatico"), "ui/mapa_marcos": (16, 16, P, "estatico"),
    # revisao_40_ideias.py: bichos-dica, inimigos novos, pena dourada e o chapeu do pato
    "sapo": (16, 16, B, "anim"), "sapo_fala": (16, 16, B, "anim"),
    "coruja": (16, 16, B, "anim"), "coruja_fala": (16, 16, B, "anim"),
    "cobra": (23, 17, B, "anim", 48), "corvo": (26, 27, B, "anim", 48),
    "pena_dourada": (16, 16, None, "anim", 16), "chapeu_pato": (10, 6, None, "estatico"),
    # revisao_45_premios.py: chapeus de premio, icones mini e retratos do album de bichos
    "chapeu_corredor": (12, 9, None, "estatico"), "chapeu_cavaleiro": (12, 9, None, "estatico"),
    "chapeu_flores": (12, 9, None, "estatico"),
    "ui/icones_mini": (9, 9, None, "estatico"), "ui/chaves_hud": (7, 10, B, "estatico"),
    "ui/album_bichos": (16, 16, None, "estatico"),
    # revisao_39_ameia.py: ameia do terraco (2 desenhos parados), contorno 262b44
    "cenario/ameia": (16, 24, None, "estatico"),
    "cenario/ameia_fundo": (16, 24, None, "estatico"),  # revisao_62_leitura.py: a de enfeite
})
# tamanho exato da imagem inteira (largura, altura): o jogo recorta estas pecas por posicao fixa
TAMANHO_EXATO = {
    # pedra: linhas 10 (degraus finos) e 11 (piso com tapete) do revisao_13_tiles.py
    "tileset_grama": (64, 160), "tileset_pedra": (64, 192),
}
SUFIXO_POENTE = "_poente"
# --- brejo (revisao_19..24_brejo_*.py)
CATALOGO.update({
    "tileset_brejo": (16, 16, None, "estatico"), "tileset_grama_umida": (16, 16, None, "estatico"),
    "agua_brejo": (16, 16, None, "anim"), "agua_brejo_corpo": (16, 16, None, "anim"),
    "tronco_boiando": (16, 16, (B, F), "anim", 16),
    # aldeia de palafitas (revisao_47_palafitas.py)
    "passarela": (16, 16, None, "estatico"), "tabua_podre": (16, 16, B, "anim"),
    "cenario/casa_palafita": (80, 64, B, "estatico"), "cenario/lampiao": (16, 32, B, "anim", 16),
    "cenario/vagalumes": (32, 24, None, "anim", 16),
    # territorio do jacare gigante (revisao_48_territorio.py)
    "aqueduto": (16, 16, None, "estatico"), "tronco_partido": (16, 16, None, "anim", 16),
    "sombra_jacare": (88, 36, None, "anim", 16),
    "cenario/ossos": (32, 16, B, "estatico"), "cenario/tronco_mordido": (32, 16, B, "estatico"),
    "coluna_bolhas": (16, 16, None, "anim", 16), "canoa": (56, 24, B, "anim", 16),  # revisao_55_brejo.py
    # vento forte (revisao_57_vento.py)
    "veneziana": (32, 40, P, "anim", 16), "respiro": (64, 8, P, "anim", 16), "cesto_vento": (40, 20, B, "anim", 16),
    "arcada": (16, 16, None, "estatico"), "telhado": (16, 16, None, "estatico"),
    # o poco alto (revisao_58_poco.py)
    "bica": (16, 16, P, "estatico"), "jorro": (8, 16, None, "anim", 16), "balde": (32, 24, B, "anim", 16),
    "roda_dagua": (128, 128, B, "anim", 16), "bolsao_ar": (16, 16, None, "anim", 16),
    "cenario/tocha_apagada": (8, 16, P, "estatico"),
    # o topo da torre (revisao_59_topo.py)
    "ave_branca": (16, 16, B, "anim", 16), "ave_azul": (16, 16, B, "anim", 16),
    "gaiola_presa": (24, 32, P, "anim", 16), "gaiola_abrindo": (24, 32, P, "anim", 16),
    "gaiola_larga": (48, 24, P, "anim", 16), "telhado_fraco": (16, 16, P, "anim", 16),
    "viveiro_grade": (16, 16, None, "estatico"), "viveiro_teto": (16, 16, None, "estatico"),
    # o caminho alongado (revisao_56_caminho.py)
    "carroca": (50, 33, B, "anim", 16), "balanco_ponte": (48, 24, B, "anim", 16), "corda_elo": (4, 4, None, "estatico"),
    "cabo_ponte": (16, 16, None, "estatico"), "raizes_toca": (16, 24, B, "estatico"), "arvore_oca": (16, 16, None, "estatico"),
    "facho_sol": (16, 16, None, "anim", 16), "lama_funda": (16, 14, None, "anim", 16),
    "estacada": (16, 16, None, "estatico"), "sono": (16, 16, None, "anim", 16),  # revisao_54_caca.py
    # corredor do rei (revisao_49_corredor.py)
    "lustre": (48, 24, P, "anim", 16), "lustre_elo": (4, 4, P, "estatico"),
    "grade_levadica": (16, 48, P, "anim", 16),
    "portao_ferro": (48, 64, P, "anim", 16), "portao_ferro_cadeado": (48, 64, P, "anim", 16),
    "portao_ferro_torre": (56, 96, P, "anim", 16),
    "estante_deslizante": (48, 48, B, "estatico"), "trilho": (16, 4, None, "estatico"),  # revisao_53_corredor.py
    "alavanca": (16, 24, B, "anim", 16),
    # sala do trono (revisao_50_trono.py)
    "barril_rolando": (16, 16, B, "anim", 16), "parede_fragil": (16, 16, None, "anim", 16),
    "mesa_banquete": (16, 16, None, "estatico"), "cenario/cadeira": (16, 32, B, "estatico"),
    "cenario/fonte": (48, 48, P, "anim", 16),
    "registro": (16, 24, B, "anim", 16),  # comportas do claustro (revisao_52_registro.py)
    # escadaria (revisao_51_escadaria.py)
    "contrapeso_prato": (48, 8, B, "estatico"), "contrapeso_roldana": (16, 16, B, "anim", 16),
    "relogio_estrado": (32, 8, B, "estatico"), "relogio_roda": (136, 136, B, "anim", 16),
    "relogio_roda_pequena": (72, 72, B, "anim", 16), "sino": (40, 32, B, "anim", 16),
    "cenario/mangue_tronco": (48, 16, None, "estatico"), "cenario/mangue_base": (48, 32, None, "anim", 16),
    "cenario/mangue_raizes": (48, 16, None, "estatico"), "cenario/mangue_pontas": (48, 16, None, "anim", 16),
    "cenario/mangue_copa": (80, 44, (F, B), "anim", 16),
    "cenario/arvore_morta": (48, 64, (B, F), "anim", 16), "cenario/taboa": (16, 28, F, "anim", 16),
    "cenario/cogumelos": (16, 10, B, "estatico", 3), "cenario/toco": (24, 16, (B, F), "estatico", 2),
    "cenario/vitoria_regia": (32, 8, (F, B), "anim", 16), "folhas_agua": (16, 6, F, "anim", 16),
    "ambiente/decalques_brejo": (8, 8, None, "estatico"), "ambiente/vagalume": (8, 8, None, "anim", 16),
    "fundo/brejo_perto": (512, 75, None, "estatico"),
    "fundo/nevoa": (128, 16, None, "estatico"),
})
TAMANHO_EXATO.update({"tileset_brejo": (64, 160), "tileset_grama_umida": (64, 160)})
# --- torre (revisao_34_torre_decor.py)
CATALOGO.update({
    "cenario/estante": (32, 48, B, "estatico", 2), "cenario/barril": (16, 18, B, "estatico", 2),
    "cenario/barris_pilha": (40, 32, B, "estatico", 1), "cenario/armadura": (30, 46, P, "anim", 16),
    "cenario/correntes": (24, 48, P, "anim", 16), "cenario/corrente_elo": (24, 16, P, "estatico", 1),
    "cenario/tapecaria": (24, 56, B, "anim", 16), "cenario/caixotes": (32, 32, B, "estatico", 2),
    "cenario/retrato_rei": (24, 30, B, "estatico", 1), "cenario/janela_grade": (24, 32, P, "anim", 16),
    "cenario/teia": (32, 32, None, "anim", 16), "cenario/velas": (16, 16, B, "anim", 16),
    "cenario/candelabro": (18, 40, P, "anim", 16), "cenario/escudo": (28, 28, P, "estatico", 3),
})
# --- andares da torre (revisao_44_torre_andares.py)
for _andar in ("corredor", "trono", "escadaria", "vento", "poco"):
    CATALOGO["fundo/parede_" + _andar] = (64, 64, None, "estatico", 1)
CATALOGO.update({
    "cenario/quadros": (24, 24, B, "estatico", 3), "cenario/janela_quebrada": (24, 32, P, "anim", 16),
    "cenario/vaso": (16, 20, B, "estatico", 2), "cenario/mesa_mapa": (40, 24, B, "estatico", 1),
    "cenario/gaiola": (20, 32, P, "anim", 16),
})
# --- horizontes pintados (tira continua) e o marco, um por fase ao ar livre (revisao_43_horizontes.py)
CATALOGO.update({
    "fundo/%s_%s" % (peca, fase): (480, 190, None, "estatico")
    for peca in ("horizonte", "marco") for fase in ("fazenda", "caminho", "brejo", "pantano", "topo")
})

# --- fundos inteiros e os atlas de 16 px dos tilesets do fundo (revisao_46_tilesets_fundo.py): o tamanho e
# o da peca de origem arredondado para blocos
CATALOGO.update({
    "fundo/ceu_poente": (6, 216, None, "estatico"), "fundo/topo_torre_poente": (384, 480, None, "estatico"),
    "fundo/colinas_perto_estrada": (512, 75, None, "estatico"),
    "fundo/tiles/bandeira": (32, 48, None, "anim", 16), "fundo/tiles/sol": (48, 48, None, "anim", 16),
    "fundo/tiles/nevoa": (128, 16, None, "estatico"), "fundo/tiles/lua": (32, 32, None, "estatico"),
    "fundo/tiles/ceu": (16, 16, None, "estatico", 12), "fundo/tiles/nuvens": (256, 96, None, "estatico"),
    "fundo/tiles/janelas": (48, 64, None, "estatico", 5), "fundo/tiles/friso": (16, 16, None, "estatico"),
    "fundo/tiles/celeiro": (112, 96, None, "estatico"), "fundo/tiles/coluna": (32, 64, None, "estatico"),
    "fundo/tiles/montanhas": (512, 144, None, "estatico"), "fundo/tiles/colinas_longe": (512, 96, None, "estatico"),
    "fundo/tiles/torre_muito_longe": (16, 48, None, "estatico"), "fundo/tiles/torre_longe": (32, 80, None, "estatico"),
    "fundo/tiles/torre_media": (32, 112, None, "estatico"), "fundo/tiles/torre_perto": (48, 144, None, "estatico"),
})
for _peca in ("colinas_perto", "colinas_perto_estrada", "brejo_perto"):
    CATALOGO["fundo/tiles/" + _peca] = (512, 80, None, "estatico")
for _andar in ("corredor", "trono", "escadaria", "vento", "poco"):
    CATALOGO["fundo/tiles/parede_" + _andar] = (64, 64, None, "estatico", 1)
CATALOGO.update({
    "fundo/tiles/%s_%s" % (peca, fase): (480, 192, None, "estatico")
    for peca in ("horizonte", "marco") for fase in ("fazenda", "caminho", "brejo", "pantano", "topo")
})


def deduz_quadro(w, h, n_bloco):
    """Peca sem catalogo: quadro quadrado pela altura se a largura for multipla dela."""
    if w % h == 0 and w > h:
        return (h, h, None, "anim" if w // h >= n_bloco else "estatico")
    return (w, h, None, "estatico")


def spec_da_peca(nome):
    """(spec do catalogo ou None, nome da peca base); <nome>_poente herda o de <nome>."""
    if nome in CATALOGO:
        return CATALOGO[nome], nome
    base = nome[:-len(SUFIXO_POENTE)]
    if nome.endswith(SUFIXO_POENTE) and base in CATALOGO:
        return CATALOGO[base], base
    return None, nome
