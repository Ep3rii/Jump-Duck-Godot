"""pedra_cai.png linha 0: o bloco de pedra da torre com a rachadura crescendo (0 inteira)."""
from revisao_06_mecanismos_partes.cores import N, P_D, P_DD, P_L, P_M, P_S, PEDRA_C
from revisao_06_mecanismos_partes.grade import put, vazio

PEDRA_MAPA = [
    "################",
    "#llllllldllllll#",
    "#lmmmmmsdlmmmms#",
    "#lmmmmmsdlmmmms#",
    "#lmmmmmsdlmmmms#",
    "#lmmmmmsdlmmmms#",
    "#ssssssddssssss#",
    "#dddddddddddddd#",
    "#llldllllllldll#",
    "#lmsdlmmmmmsdlm#",
    "#lmsdlmmmmmsdlm#",
    "#lmsdlmmmmmsdlm#",
    "#lmsdlmmmmmsdlm#",
    "#sssdsssssssdss#",
    "#dddddddddddddd#",
    "################",
]
PEDRA_CORES = {"#": PEDRA_C, "l": P_L, "m": P_M, "s": P_S, "d": P_D}

# rachadura: ordem em que os pixels aparecem (nasce no meio e corre para as bordas)
RACHA = [(9, 5), (8, 6), (9, 4), (7, 7), (10, 3), (7, 8), (6, 9), (11, 2), (6, 10), (11, 1),
         (5, 11), (10, 8), (11, 9), (5, 12), (12, 10), (4, 13), (12, 11), (4, 14), (13, 12),
         (3, 4), (2, 5), (13, 13)]
RACHA_N = [0, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 14, 15, 17, 19, 22]


def pedra_base():
    return {(x, y): PEDRA_CORES[ch] for y, row in enumerate(PEDRA_MAPA) for x, ch in enumerate(row)}


def pedra_racha():
    return [_racha_quadro(q) for q in range(N)]


def _racha_quadro(q):
    px = pedra_base()
    n = RACHA_N[q]
    _fenda(px, n, q)
    if q >= 10:   # a fenda abre: 2 px no trecho do meio
        _fenda_abre(px, n, q)
    if q >= 12:
        _lascas_da_quina(px, q)
    if q >= 14:
        _lascas_do_pe(px, q)
    g = vazio(16, 16)
    for (x, y), cor in px.items():
        put(g, x, y, cor)
    return g


def _fenda(px, n, q):
    for (x, y) in RACHA[:n]:
        px[(x, y)] = PEDRA_C
        # borda clara embaixo/direita da fenda (profundidade), so nas pecas de pedra
        lado = (x + 1, y)
        if lado in px and px[lado] in (P_M, P_S, P_L) and lado not in RACHA[:n]:
            px[lado] = P_L if q >= 6 else px[lado]


def _fenda_abre(px, n, q):
    for (x, y) in RACHA[:min(n, 4 + (q - 10) * 2)]:
        if (x - 1, y) in px and px[(x - 1, y)] != PEDRA_C:
            px[(x - 1, y)] = P_DD


def _lascas_da_quina(px, q):
    """Lascas da quina de cima se soltam."""
    for p in [(14, 1), (14, 2), (13, 1)][:q - 11]:
        px.pop(p, None)
    px[(13, 2)] = PEDRA_C
    px[(14, 3)] = PEDRA_C
    px[(12, 1)] = PEDRA_C


def _lascas_do_pe(px, q):
    for p in [(1, 14), (2, 14), (1, 13)][:q - 12]:
        px.pop(p, None)
    px[(1, 12)] = PEDRA_C
    px[(2, 13)] = PEDRA_C
    px[(3, 14)] = PEDRA_C
