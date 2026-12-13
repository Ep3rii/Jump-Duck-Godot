"""Dano (flash so no miolo) e morte (susto, rodopio desenhado a mao, cai de costas e para)."""
from revisao_01_pato_partes.arrepio import arrepia
from revisao_01_pato_partes.boneco import pato
from revisao_01_pato_partes.cores import A, B, CINZA, CINZA_ESC, D, E, F, G, ROSA, S, VERM, VERM_ESC
from revisao_01_pato_partes.grade16 import celulas_cheias, contorna, copia, nova_grade, poe, tinge
from revisao_01_pato_partes.pose import BX, FR, P, base
from revisao_01_pato_partes.rosto import bico, olho


def dano():
    # encolhe, joga a cabeca para tras com o olho fechado e o bico aberto, recua e se recupera.
    # O flash (vermelho/rosa) fica so no miolo e so em 3 quadros; o contorno e sempre #262b44.
    seq = [
        # hx hy by sq asa cauda olho bico bx pernas
        (-1, 0, 1, 0, "alta", "cc", "dor", "a", 0, ((5, 4, 14, FR), (8, 8, 14, FR))),
        (-2, 0, 1, 1, "alta2", "cc", "dor", "a", 0, ((5, 4, 14, FR), (8, 8, 14, FR))),
        (-2, 1, 2, 0, "alta3", "c", "dor", "a", 0, ((5, 4, 14, FR), (8, 7, 14, FR))),
        (-2, 1, 2, 0, "alta2", "c", "dor", "m", 0, ((5, 4, 14, FR), (8, 7, 14, FR))),
        (-1, 1, 2, 0, "meia2", "n", "fechado", "m", 0, ((5, 4, 14, FR), (8, 7, 14, FR))),
        (-1, 0, 2, 0, "meia", "n", "fechado", "f", 0, ((5, 4, 14, FR), (8, 7, 14, FR))),
        (-1, 0, 1, 0, "tras", "b", "fechado", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 1, 0, "tras2", "b", "fechado", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 1, 1, 0, "baixa", "n", "meio", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 1, 0, 0, "baixa2", "n", "meio", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f3", "c", "o", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f2", "c", "o", "m", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f1", "n", "p", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f4", "n", "o", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 1, 0, 0, "f4", "b", "o", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f0", "c", "o", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
    ]
    flash = {0: {B: VERM, G: VERM_ESC}, 1: {B: ROSA, G: VERM}, 3: {B: ROSA, G: VERM}}
    out = []
    for i, (hx, hy, by, sq, a, ca, o, bi, bx, pp) in enumerate(seq):
        g = pato(P(hx=hx, hy=hy, by=by, sq=sq, asa=a, cauda=ca, olho=o, bico=bi, bx=bx, pt=pp[0], pf=pp[1]))
        if i in flash:
            g = tinge(g, flash[i])
        out.append(g)
    return out


def deitado(a, b, cinza, quica=0, asa_solta=False):
    """Pato caido de costas, na horizontal: barriga para cima, cabeca encostada no chao a
    direita (olho em X, bico entreaberto), pes para o alto; a e b = altura de cada perna (0-2)."""
    g = nova_grade()
    for y, (x0, x1) in ((10, (3, 9)), (11, (1, 10)), (12, (1, 10)), (13, (1, 10)), (14, (2, 9))):
        for x in range(x0, x1 + 1):
            poe(g, x, y - quica, B)
    for y in range(11, 15):
        for x in range(10, 14):
            poe(g, x, y - quica, B)
    for x in range(4, 9):
        poe(g, x, 10 - quica, G)          # a barriga (agora em cima) na sombra
    for x in range(3, 8):
        poe(g, x, 12 - quica, G)          # dobra da asa
    poe(g, 2, 11 - quica, G)
    if asa_solta:                      # ainda no ar: a asa de cima solta, abanando para o alto
        for x, y in ((2, 10), (2, 9), (1, 9), (1, 8)):
            poe(g, x, y - quica, B)
    for hip, alto, cor in ((4, a, F), (7, b, E)):
        topo = 8 - alto - quica
        for y in range(topo, 10 - quica):
            poe(g, hip, y, cor)
        poe(g, hip + 1, topo, cor)
    contorna(g, A)
    if 0 <= 12 - quica < S:
        g[12 - quica][0] = A           # ponta da cauda
    bico(g, 14, 8 - quica, "m")
    olho(g, 12, 12 - quica, "x")
    return tinge(g, cinza)


GIRO_A = [  # rodopio (a), desenhado a mao: tombado 45 graus para tras
    "................",
    "...........DDD..",
    "......AAAAADYYD.",
    ".....AWWWWWYYFD.",
    ".....AWAWAWFFD..",
    ".....AWWAWWAD...",
    "....AWWAWAWA....",
    "...AWWWWWWGA....",
    "..AWWGGWWWWGA...",
    "..AWGGWWWWWGA...",
    ".AWWWGWWWWGA....",
    ".AWWWWWWGGAEA...",
    ".AWWWWGGAEEEEA..",
    "AWWWGAAOOOAAA...",
    ".AAAA.AOOOOA....",
    "......AAAAA.....",
]


def _giro_inclinado():
    """Rodopio (a): o pato de lado, tombado 45 graus para tras, desenhado a mao (nao e a matriz
    rodada): cabeca no alto com o olho em X, bico apontando para cima e para a frente, corpo em
    diagonal com a cauda embaixo a esquerda e os pes chutados para a frente."""
    cores = {"A": A, "W": B, "G": G, "Y": E, "F": F, "D": D, "E": E, "O": F}
    return [[None if ch == "." else cores[ch] for ch in linha_txt] for linha_txt in GIRO_A]


def _giro_de_ponta_cabeca():
    """Rodopio (b): de ponta-cabeca (espelhado na vertical, nao rodado), pes para cima, cabeca
    embaixo a direita com o bico visivel; a luz continua vindo de cima (a sombra vai para as
    costas, que agora ficam embaixo)."""
    g = pato(P(olho="x", bico="a", cauda="c", asa="f2", pt=(5, 4, 14, FR), pf=(8, 9, 14, FR),
               sombra=False))
    g = [[_troca_laranja(px, x) for x, px in enumerate(r)] for r in g[::-1]]
    # sombra nas costas (embaixo) e no queixo
    for x, y in celulas_cheias(g):
        if g[y][x] == B and y + 1 < S and g[y + 1][x] == A:
            g[y][x] = G
    return g


def _troca_laranja(px, x):
    """De ponta-cabeca o bico (x >= 12) inverte: o claro fica embaixo e o escuro em cima."""
    if x < 12:
        return px
    return {E: F, F: E}.get(px, px)


def morte():
    # susto (olho arregalado, penas arrepiadas), encolhe e salta, rodopia em 3 poses desenhadas
    # a mao (tombado 45 graus, de ponta-cabeca, caindo de costas), cai de costas quicando,
    # pedala e para (os 2 ultimos quadros iguais). O cinza entra aos poucos e so no miolo:
    # branco ate o quadro de ponta-cabeca, cinza claro ao cair de costas, cinza depois.
    cinza1 = {B: G, G: CINZA}
    cinza2 = {B: CINZA, G: CINZA_ESC}
    out = []
    out.append(pato(base(olho="arregalado", bico="a", cauda="cc", asa="alta")))
    out.append(arrepia(pato(base(olho="arregalado", bico="a", cauda="cc", asa="alta2")), 2, 0))
    out.append(pato(base(olho="arregalado", bico="m", cauda="c", asa="alta3", by=1,
                         pt=(5, 4, 14, FR), pf=(8, 9, 14, FR))))
    out.append(pato(P(olho="fechado", bico="a", cauda="cc", asa="tras2", by=1,
                      pt=(5, 4, 13, BX), pf=(8, 8, 13, BX))))
    out.append(_giro_inclinado())
    out.append(_giro_de_ponta_cabeca())
    out.append(deitado(2, 1, cinza1, quica=3, asa_solta=True))
    out.append(deitado(2, 2, cinza1, quica=1))
    for k, (a, b) in enumerate([(2, 0), (1, 2), (0, 2), (2, 1), (1, 0), (0, 1), (1, 1)]):
        out.append(deitado(a, b, cinza1 if k < 2 else cinza2))
    out.append(copia(out[-1]))
    return out
