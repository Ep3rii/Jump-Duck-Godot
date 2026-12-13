"""Galinha (16x16) montada por partes: corpo, rabo, cabeca (bico, olho, crista), asa e pernas."""
from revisao_09_bichos_partes.grade import carimba, fecha, nova, pontos

# b corpo (rampa), w asa, W risco da asa, t rabo, r crista, y/q bico, k barbela, e olho,
# z palpebra, o branco do olho arregalado, f perna de perto, g perna de longe, x pena eriçada
GAL_CORES = {
    "b": ("e4a672", "d77643", "b86f50"), "w": "b86f50", "W": "733e39",
    "t": ("b86f50", "733e39", "733e39"), "r": ("e43b44", "e43b44", "a22633"),
    "y": "feae34", "q": "f77622", "k": "a22633", "e": "181425", "z": "b86f50",
    "o": "ffffff", "f": "f77622", "g": "be4a2f", "x": "e4a672",
}
GAL_CORPO = [
    "....b.......",
    "...bbb.bb...",
    "..bbbbbbbbb.",
    "..bbbbbbbbbb",
    "..bbbbbbbbb.",
    "...bbbbbbbb.",
]
GAL_ASAS = {
    0: [(0, 3, "....Wwww"), (0, 4, ".....Wwww")],
    1: [(0, 2, ".....ww"), (0, 3, "....Wwww"), (0, 4, ".....Www")],
    2: [(0, -1, "...ww"), (0, 0, "...www"), (0, 1, "....www"), (0, 2, "....Wwww"), (0, 3, ".....Www")],
    3: [(0, -3, "..w"), (0, -2, "..ww"), (0, -1, "...www"), (0, 0, "...wwww"), (0, 1, "....Wwww"),
        (0, 2, ".....Ww")],
    4: [(0, 3, "....wwww"), (0, 4, "....Wwwww"), (0, 5, ".....www"), (0, 6, "......w")],
    5: [(0, 3, "...wwwww"), (0, 4, "...Wwwwww"), (0, 5, "...wwwww"), (0, 6, "....www"), (0, 7, ".....w")],
}
GAL_RABOS = {  # linhas relativas a origem do corpo (r0 = linha do alto do corpo)
    0: [(0, -2, "..t"), (0, -1, ".ttt"), (0, 0, ".ttt"), (0, 1, ".tt")],
    1: [(0, -3, "t"), (0, -2, ".t"), (0, -1, "ttt"), (0, 0, "tttt"), (0, 1, ".tt")],
    2: [(0, -3, "..t"), (0, -2, ".tt"), (0, -1, ".ttt"), (0, 0, ".ttt"), (0, 1, "..t")],
    3: [(0, -1, "..t"), (0, 0, "tttt"), (0, 1, "ttt")],
    4: [(0, -3, "...t"), (0, -2, "..tt"), (0, -1, ".ttt"), (0, 0, ".ttt"), (0, 1, ".tt")],
    5: [(0, -4, ".t.t"), (0, -3, ".ttt"), (0, -2, "tttt"), (0, -1, ".ttt"), (0, 0, ".ttt"), (0, 1, ".tt")],
}


def gal_cabeca(bico="f", olho="e", crista="n"):
    """Cabeca de 7x7 (com o pescoco embaixo); origem = canto de cima/esquerda."""
    e = {"e": "e", "z": "z", "o": "e"}[olho]
    rows = [
        "..r.r..",
        ".rrrr..",
        ".bb" + ("o" if olho == "o" else "b") + "b..",
        "bbb" + e + "byy",
        "bbbbbq.",
        "bbbbk..",
        ".bbbk..",
    ]
    if bico == "m":   # meio aberto
        rows[3] = "bbb" + e + "byy"
        rows[4] = "bbbbb.q"
    elif bico == "a":  # aberto
        rows[4] = "bbbbb.."
        rows[5] = "bbbbkqq"
    elif bico == "g":  # grito (bem aberto, bico de cima levantado)
        rows[2] = ".bb" + ("o" if olho == "o" else "b") + "byy"
        rows[3] = "bbb" + e + "b.."
        rows[4] = "bbbbb.."
        rows[5] = "bbbbkqq"
    if crista == "s":  # crista arrepiada
        rows[0] = ".r.r.r."
    elif crista == "d":  # crista caida para tras
        rows[0] = "r.r...."
        rows[1] = "rrrr..."
    return rows


# uma perna em 8 fases de passada (x relativo ao corpo, y absoluto); chao na linha 14
CORRE_PERNA = [
    [(8, 13), (9, 14), (10, 14)],   # 0 estica na frente e pisa
    [(7, 13), (8, 14), (9, 14)],    # 1 apoio
    [(7, 13), (7, 14), (8, 14)],    # 2 passa por baixo
    [(6, 13), (5, 14), (6, 14)],    # 3 empurra
    [(5, 13), (4, 14), (3, 14)],    # 4 empurra la atras
    [(5, 13), (4, 13), (3, 13)],    # 5 levanta o pe atras
    [(6, 13), (7, 13)],             # 6 encolhe e vem para a frente
    [(7, 13), (8, 13), (9, 13)],    # 7 estica no ar
]

# pernas paradas: (perna de longe 'g', perna de perto 'f'); x relativo ao corpo, y absoluto
# (chao na linha 14, o contorno dos pes fica na 15)
GAL_PERNAS = {
    "pe": ([(5, 13), (5, 14), (6, 14)], [(8, 13), (8, 14), (9, 14)]),
    "cisca1": ([(4, 13), (3, 14), (4, 14)], [(8, 13), (8, 14), (9, 14)]),   # perna de tras raspando
    "cisca2": ([(5, 13), (4, 13), (3, 13)], [(8, 13), (8, 14), (9, 14)]),   # erguida, dedos para tras
    "agacha": ([(4, 14), (5, 14), (6, 14)], [(8, 14), (9, 14), (10, 14)]),  # so os pes no chao
    "aterrissa": ([(5, 13), (4, 14), (6, 14)], [(8, 13), (7, 14), (9, 14), (10, 14)]),  # dedos abertos
    "bica": ([(4, 13), (4, 14), (5, 14)], [(7, 13), (7, 14), (8, 14)]),     # firme, inclinada
}


def _gal_pernas(oy, pernas):
    """(pontos da perna de longe, da de perto), x relativo ao corpo; None = sem pernas."""
    if isinstance(pernas, tuple) and pernas[0] == "corre":
        return CORRE_PERNA[pernas[2]], CORRE_PERNA[pernas[1]]
    if pernas == "voo":  # no ar: pernas penduradas, dedos para baixo
        fy = oy + 6
        return [(5, fy), (5, fy + 1), (4, fy + 1)], [(8, fy), (8, fy + 1), (9, fy + 1)]
    return GAL_PERNAS.get(pernas) if isinstance(pernas, str) else None


def galinha(bx=0, by=0, hx=0, hy=0, bico="f", olho="e", crista="n", rabo=0, asa=0,
            pernas="pe", eric=False):
    """pernas: 'pe', 'cisca1', 'cisca2', 'agacha', 'voo', ('corre', fase_perto, fase_longe)."""
    g = nova(16, 16)
    oy = 7 + by
    for dx, dy, row in GAL_RABOS[rabo]:
        carimba(g, bx + dx, oy + dy, [row])
    carimba(g, bx, oy, GAL_CORPO)
    if eric:  # penas eriçadas no lombo
        pontos(g, [(bx + 3, oy - 1), (bx + 5, oy - 1), (bx + 2, oy + 1)], "x", True)
    hxx, hyy = min(bx + 7 + hx, 8), oy - 4 + hy  # bico ate a coluna 14 (o contorno na 15)
    carimba(g, hxx, hyy, gal_cabeca(bico, olho, crista))
    for y in range(hyy + 7, oy + 2):  # pescoco esticado: enche ate o corpo
        pontos(g, [(hxx + 1, y), (hxx + 2, y), (hxx + 3, y)], "b", True)
    for dx, dy, row in GAL_ASAS[asa]:
        carimba(g, bx + dx, oy + dy, [row])
    par = _gal_pernas(oy, pernas)
    if par is not None:
        pontos(g, [(bx + x, y) for x, y in par[0]], "g")
        pontos(g, [(bx + x, y) for x, y in par[1]], "f")
    g[15] = ["."] * 16  # a ultima linha e so do contorno dos pes
    return fecha(g)
