"""Ovelha (24x16) montada por partes: corpo de la com cachinhos, rabinho, cabeca e pernas."""
from revisao_09_bichos_partes.grade import carimba, fecha, nova, pontos

# w la (rampa), W cachinho, f cara bege (rampa), k orelha, m boca, e olho, z palpebra,
# o branco do olho, l/d pernas, h casco, O risco
OVE_CORES = {
    "w": ("ffffff", "ffffff", "c0cbdc"), "W": "c0cbdc", "f": ("ead4aa", "e8b796", "c28569"),
    "k": "c28569", "m": "733e39", "l": ("e8b796", "c28569", "c28569"), "d": "733e39",
    "h": "3e2731", "O": "3e2731", "e": "181425", "z": "c28569", "o": "ffffff", "x": "ffffff",
    "g": ("63c74d", "3e8948", "265c42"),
}
OVE_CORPO = [  # origem (2, 3)
    "..ww..ww..ww...",
    "..wwwwwwwwwwwww",
    ".wwwwwwwwwwwwww",
    "wwwwwwwWWwwwwww",
    "wwwwwwwwwwwwwww",
    "wwwWWwwwwwwwWWw",
    "wwwwwwwwwwwwwww",
    ".wwwwwwwwWWwwww",
    "..ww.wwwwwww.ww",
]
OVE_CACHOS = [  # cachinhos da la mudam de lugar (a la "mexe" com a respiracao)
    [(9, 3), (10, 3), (3, 5), (4, 5), (12, 5), (13, 5), (9, 7), (10, 7)],
    [(8, 3), (9, 3), (4, 5), (5, 5), (11, 5), (12, 5), (10, 7), (11, 7)],
]


def ove_cabeca(boca="f", olho="e", orelha=0, topete=0):
    rows = [
        "..ww...",
        "kkfff..",
        ".ffeff.",
        ".ffffff",
        ".fffmf.",
        "..fff..",
    ]
    if olho == "z":
        rows[2] = ".ffzff."
    elif olho == "o":
        rows[1] = "kkfof.."
        rows[2] = ".ffeff."
    if orelha == 1:   # orelha levantada
        rows[0] = "k.ww..."
        rows[1] = "kffff.."
    elif orelha == 2:  # orelha caida
        rows[1] = ".kfff.."
        rows[2] = "kffeff."
        if olho == "z":
            rows[2] = "kffzff."
    if topete == 1:
        rows[0] = ".www..."
    elif topete == 2:
        rows[0] = "w.w.w.."
    if boca == "m":
        rows[4] = ".ffff.."
        rows[5] = "..ffmf."
    elif boca == "a":
        rows[4] = ".ffm..."
        rows[5] = "..fff.."
    elif boca == "c":  # mastigando (queixo de lado)
        rows[4] = ".fffmf."
        rows[5] = "...fff."
    return rows


def _ove_pernas_pe(g):
    for lx in (5, 13):
        pontos(g, [(lx, 12), (lx + 1, 12), (lx, 13), (lx + 1, 13)], "l")
        pontos(g, [(lx + 2, 12), (lx + 2, 13), (lx + 2, 14)], "O")
        pontos(g, [(lx + 3, 12), (lx + 3, 13)], "d")
        pontos(g, [(lx, 14), (lx + 1, 14), (lx + 3, 14)], "h")


def _ove_pernas_agacha(g):
    for lx in (5, 13):
        pontos(g, [(lx, 13), (lx + 1, 13), (lx + 3, 13)], "l")
        pontos(g, [(lx, 14), (lx + 1, 14), (lx + 3, 14)], "h")
        pontos(g, [(lx + 2, 13), (lx + 2, 14)], "O")


def _ove_pernas_voo(g, bx, oy):  # pernas esticadas (pulo duro de ovelha, 'pronking')
    fy = oy + 9
    for lx in (5 + bx, 13 + bx):
        pontos(g, [(lx, fy), (lx, fy + 1), (lx + 3, fy), (lx + 3, fy + 1)], "l")
        pontos(g, [(lx, fy + 2), (lx + 3, fy + 2)], "h")


def _ove_pernas_abre(g):
    pontos(g, [(4, 12), (4, 13), (3, 13)], "l")
    pontos(g, [(3, 14), (4, 14)], "h")
    pontos(g, [(8, 12), (8, 13), (9, 13)], "d")
    pontos(g, [(9, 14)], "h")
    pontos(g, [(13, 12), (13, 13), (12, 13)], "l")
    pontos(g, [(12, 14), (13, 14)], "h")
    pontos(g, [(17, 12), (17, 13), (18, 13)], "d")
    pontos(g, [(18, 14)], "h")


def _ove_pernas(g, pernas, bx, oy):
    if pernas == "pe":
        _ove_pernas_pe(g)
    elif pernas == "agacha":
        _ove_pernas_agacha(g)
    elif pernas == "voo":
        _ove_pernas_voo(g, bx, oy)
    elif pernas == "abre":
        _ove_pernas_abre(g)


def _ove_pescoco(g, ox, oy, hxx, hyy, hy):
    if hy < 0:  # pescoco quando a cabeca sobe
        for y in range(hyy + 2, oy + 3):
            pontos(g, [(hxx, y), (hxx + 1, y)], "w", True)
    for y in range(oy + 3, hyy + 1):  # pescoco de la quando a cabeca desce (pastando)
        pontos(g, [(x, y) for x in range(ox + 13, hxx + 3)], "w", True)


def ovelha(by=0, hx=0, hy=0, boca="f", olho="e", orelha=0, topete=0, cacho=0, pernas="pe",
           eric=False, bx=0, rabo=0, capim=False):
    g = nova(24, 16)
    ox, oy = 2 + bx, 3 + by
    carimba(g, ox, oy, OVE_CORPO)
    for x, y in OVE_CACHOS[cacho]:
        if g[oy + y][ox + x] == "w":
            g[oy + y][ox + x] = "W"
    # rabinho
    pontos(g, [(ox - 1, oy + 3 + rabo), (ox - 1, oy + 4 + rabo)], "w", True)
    if eric:  # la arrepiada: tufos por cima
        pontos(g, [(ox + 1, oy), (ox + 5, oy - 1), (ox + 9, oy - 1), (ox + 13, oy)], "x", True)
    hxx, hyy = min(16 + bx + hx, 16), 4 + by + hy  # nariz ate a coluna 22
    carimba(g, hxx, hyy, ove_cabeca(boca, olho, orelha, topete))
    _ove_pescoco(g, ox, oy, hxx, hyy, hy)
    if capim:  # tufinho de capim na boca
        pontos(g, [(hxx + 5, hyy + 4), (hxx + 6, hyy + 5)], "g")
    _ove_pernas(g, pernas, bx, oy)
    return fecha(g)
