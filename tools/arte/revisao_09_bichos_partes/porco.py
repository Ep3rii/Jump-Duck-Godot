"""Porco (24x16) montado por partes: corpo, rabinho (traco), cabeca (boca, olho, orelha) e pernas."""
from revisao_09_bichos_partes.grade import carimba, fecha, liga, nova, pontos

# b corpo rosa (rampa), p orelha, s focinho, n narina, O risco escuro, c rabo (traco), l perna de
# perto, d perna de longe, h casco, e olho, z palpebra, o branco do olho, m boca
POR_CORES = {
    "b": ("e8b796", "f6757a", "b55088"), "p": "b55088", "P": "e8b796", "s": "e8b796",
    "n": "b55088", "c": "b55088", "l": "f6757a", "d": "b55088", "h": "733e39", "O": "3e2731",
    "e": "181425", "z": "b55088", "o": "ffffff", "m": "68386c", "x": "e8b796",
}
POR_CORPO = [  # origem (3, 4)
    "...bbbbbbbbbb...",
    ".bbbbbbbbbbbbbb.",
    "bbbbbbbbbbbbbbbb",
    "bbbbbbbbbbbbbbbb",
    "bbbbbbbbbbbbbbbb",
    "bbbbbbbbbbbbbbbb",
    "bbbbbbbbbbbbbbbb",
    "bbbbbbbbbbbbbbbb",
    ".bbbbbbbbbbbbbb.",
]


def por_cabeca(boca="f", olho="e", orelha=0):
    rows = [
        ".ppp.....",
        ".ppbb....",
        "bbpbbb...",
        "bbbbbeb..",
        "bbbbbbOss",
        "bbbbbbOns",
        "bbbbbbOss",
        "bbbbbbb..",
    ]
    if olho == "z":
        rows[3] = "bbbbbzb.."
    elif olho == "o":
        rows[2] = "bbpbbo..."
        rows[3] = "bbbbbeb.."
    if orelha == 1:    # orelha em pe
        rows[0] = "...p....."
        rows[1] = ".pppb...."
    elif orelha == 2:  # orelha caida para a frente
        rows[0] = "........."
        rows[1] = ".bbppp..."
        rows[2] = "bbbbpp..."
    elif orelha == 3:  # orelha para tras
        rows[0] = "pp......."
        rows[1] = ".ppbb...."
    if boca == "m":    # meio aberta
        rows[6] = "bbbbbmOss"
        rows[7] = "bbbbbbb.."
    elif boca == "a":  # aberta: queixo desce
        rows[6] = "bbbbbm..."
        rows[7] = "bbbbbbss."
    elif boca == "u":  # focinho franzido (fungando): o disco sobe 1 px
        rows[3] = "bbbbbebss"
        rows[4] = "bbbbbbOns"
        rows[5] = "bbbbbbOss"
        rows[6] = "bbbbbbb.."
    return rows


POR_RABOS = {  # traco de 1 px saindo da anca (x relativo a origem do corpo, y absoluto)
    0: [(-1, 7), (-2, 8), (-1, 9)],
    1: [(-1, 6), (-2, 6), (-2, 7), (-1, 8)],
    2: [(-1, 7), (-2, 7), (-3, 8), (-2, 9)],
    3: [(-1, 8), (-2, 9), (-1, 10)],
    4: [(-1, 6), (-2, 5), (-3, 6), (-2, 7)],
    5: [(-1, 7), (-2, 8), (-3, 9), (-2, 10)],
}


def _por_pernas_pe(g):
    for lt in (5, 13):
        pontos(g, [(lt, 13), (lt + 1, 13), (lt, 14), (lt + 1, 14)], "l")
        pontos(g, [(lt + 2, 13), (lt + 2, 14)], "O")
        pontos(g, [(lt + 3, 13)], "d")
        pontos(g, [(lt + 3, 14)], "h")
        pontos(g, [(lt, 14), (lt + 1, 14)], "h")


def _por_pernas_agacha(g):  # joelhos dobrados: so cascos
    for lx in (5, 13):
        pontos(g, [(lx, 14), (lx + 1, 14), (lx + 3, 14)], "h")
        pontos(g, [(lx + 2, 14)], "O")


def _por_pernas_voo(g, bx, oy):  # no ar: pernas esticadas para baixo, juntas
    fy = oy + 9
    for lx in (5 + bx, 13 + bx):
        pontos(g, [(lx, fy), (lx + 1, fy)], "l")
        pontos(g, [(lx, fy + 1), (lx + 1, fy + 1)], "h")
        pontos(g, [(lx + 2, fy)], "d")


def _por_pernas_abre(g):  # pernas abertas (aterrissando / firmando)
    pontos(g, [(4, 13), (4, 14), (3, 14)], "l")
    pontos(g, [(3, 14), (4, 14)], "h")
    pontos(g, [(7, 13), (8, 14)], "d")
    pontos(g, [(8, 14)], "h")
    pontos(g, [(13, 13), (13, 14), (14, 14)], "l")
    pontos(g, [(13, 14), (14, 14)], "h")
    pontos(g, [(16, 13), (17, 14)], "d")
    pontos(g, [(17, 14)], "h")


def _por_pernas(g, pernas, bx, oy):
    """Pernas nas linhas 13-14 (a 15 e o contorno)."""
    if pernas == "pe":
        _por_pernas_pe(g)
    elif pernas == "agacha":
        _por_pernas_agacha(g)
    elif pernas == "voo":
        _por_pernas_voo(g, bx, oy)
    elif pernas == "abre":
        _por_pernas_abre(g)


def porco(by=0, hx=0, hy=0, boca="f", olho="e", orelha=0, rabo=0, pernas="pe", eric=False, bx=0):
    g = nova(24, 16)
    ox, oy = 3 + bx, 4 + by
    carimba(g, ox, oy, POR_CORPO)
    if eric:  # pelos arrepiados no lombo
        pontos(g, [(ox + 4, oy - 1), (ox + 7, oy - 1), (ox + 10, oy - 1)], "x", True)
    pontos(g, liga([(ox + x, y + by) for x, y in [(0, POR_RABOS[rabo][0][1])] + POR_RABOS[rabo]])[1:], "c", True)
    hxx, hyy = min(14 + bx + hx, 14), 3 + by + hy  # focinho ate a coluna 22
    carimba(g, hxx, hyy, por_cabeca(boca, olho, orelha))
    for y in range(oy, hyy + 2):  # cabeca levantada: enche o cangote
        pontos(g, [(hxx, y), (hxx + 1, y), (hxx + 2, y)], "b", True)
    _por_pernas(g, pernas, bx, oy)
    return fecha(g)
