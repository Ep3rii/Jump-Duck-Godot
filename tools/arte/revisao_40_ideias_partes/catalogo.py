"""As pecas do lote 40 (nome do arquivo -> quadros), os blocos de 16 de cada uma e a entrada que
elas teriam no catalogo do verifica_arte (injetada so na conferencia; o catalogo nao e editado)."""
from revisao_40_ideias_partes.chapeu import chapeu
from revisao_40_ideias_partes.cobra_tiras import cobra_bote, cobra_derrota, cobra_rasteja
from revisao_40_ideias_partes.coruja import coruja_fala, coruja_parado
from revisao_40_ideias_partes.corvo import corvo_tira
from revisao_40_ideias_partes.pena_dourada import pena_giro
from revisao_40_ideias_partes.sapo import sapo_fala, sapo_parado

# sapo e coruja em duas tiras de 16 (parado e _fala), como os bichos da fazenda (animal.gd)
BLOCOS = {
    "sapo": [(0, "parado")], "sapo_fala": [(0, "fala")],
    "coruja": [(0, "parado")], "coruja_fala": [(0, "fala")],
    "cobra": [(0, "rasteja"), (16, "bote"), (32, "derrota")],
    "corvo": [(0, "voo"), (16, "mergulho"), (32, "derrota")],
    "pena_dourada": [(0, "giro")],
    "chapeu_pato": [],
}


def pecas() -> tuple[dict, dict]:
    """({nome: quadros}, {nome: (largura, altura, familia, tipo, quadros por linha)})."""
    corvo, (cw, ch), piv = corvo_tira()
    print("  corvo: quadro %dx%d, pivo do corpo %s" % (cw, ch, piv))
    quadros = {
        "sapo": sapo_parado(), "sapo_fala": sapo_fala(),
        "coruja": coruja_parado(), "coruja_fala": coruja_fala(),
        "cobra": cobra_rasteja() + cobra_bote() + cobra_derrota(),
        "corvo": corvo,
        "pena_dourada": pena_giro(),
        "chapeu_pato": [chapeu()],
    }
    specs = {}
    for nome, qs in quadros.items():
        tipo = "anim" if BLOCOS[nome] else "estatico"
        specs[nome] = (qs[0].w, qs[0].h, "bicho", tipo, len(qs))
    return quadros, specs
