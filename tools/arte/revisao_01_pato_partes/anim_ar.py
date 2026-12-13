"""Animacoes no ar: pulando, apice, caindo, pulo duplo e pousando."""
from revisao_01_pato_partes.cores import N
from revisao_01_pato_partes.pose import BX, BXF, FR, TR, P


def pulando():
    # sai do chao esticado, a asa sobe e bate uma vez, as pernas recolhem; os ultimos quadros
    # ja sao a pose de subida (que fica segurada), com a cauda e a asa assentando.
    seq = [
        # (by, sq, asa, pernas(t,f), cauda, olho, bico)
        (0, 0, "f0", ((5, 4, 14, BX), (8, 9, 14, BXF)), "b", "o", "f"),
        (0, 0, "meia", ((5, 4, 14, BX), (8, 8, 14, BX)), "b", "o", "f"),
        (0, 0, "alta", ((5, 4, 14, BX), (8, 8, 14, BX)), "n", "o", "m"),
        (0, 0, "alta2", ((5, 4, 14, TR), (8, 8, 14, BX)), "n", "o", "m"),
        (0, 0, "alta3", ((5, 4, 13, TR), (8, 8, 14, BX)), "c", "o", "f"),
        (0, 0, "alta2", ((5, 4, 13, TR), (8, 7, 13, BX)), "c", "o", "f"),
        (0, 0, "tras2", ((5, 4, 13, TR), (8, 7, 13, FR)), "c", "o", "f"),
        (0, 0, "tras", ((5, 4, 13, FR), (8, 7, 13, FR)), "cc", "o", "f"),
        (0, 0, "meia", ((5, 4, 13, FR), (8, 8, 13, FR)), "cc", "o", "f"),
        (0, 0, "f3", ((5, 4, 13, FR), (8, 8, 13, FR)), "c", "o", "f"),
        (0, 0, "baixa", ((5, 5, 13, FR), (8, 8, 13, FR)), "c", "o", "f"),
        (0, 0, "baixa2", ((5, 5, 13, FR), (8, 8, 13, FR)), "n", "o", "f"),
        (0, 0, "f2", ((5, 4, 13, FR), (8, 8, 13, FR)), "n", "o", "f"),
        (0, 0, "f1", ((5, 4, 13, FR), (8, 8, 13, FR)), "c", "o", "f"),
        (0, 0, "meia", ((5, 4, 13, FR), (8, 8, 13, FR)), "c", "o", "f"),
        (0, 0, "meia2", ((5, 4, 13, FR), (8, 8, 13, FR)), "c", "o", "f"),
    ]
    return [P(by=b, sq=s, asa=a, pt=pp[0], pf=pp[1], cauda=ca, olho=o, bico=bi)
            for b, s, a, pp, ca, o, bi in seq]


def apice():
    # no alto: a asa bate de novo (meia -> alta -> tras -> baixa -> meia) e as pernas descem
    # de recolhidas para soltas; termina na pose que a queda comeca.
    pernas = [((5, 4, 13, FR), (8, 8, 13, FR))] * 3 + \
             [((5, 4, 13, FR), (8, 8, 14, FR))] * 3 + \
             [((5, 4, 14, FR), (8, 8, 14, FR))] * 3 + \
             [((5, 5, 14, BX), (8, 8, 14, FR))] * 3 + \
             [((5, 5, 14, BX), (8, 9, 14, FR))] * 4
    asas = ["meia2", "alta", "alta2", "alta3", "alta2", "tras2", "tras", "meia", "f3", "baixa",
            "baixa2", "f2", "meia", "alta", "alta2", "meia2"]
    caud = ["c", "c", "cc", "cc", "c", "c", "n", "n", "b", "b", "n", "n", "c", "c", "n", "n"]
    olh = ["o"] * 16
    olh[8] = "meio"
    bic = ["f"] * 16
    bic[3] = bic[4] = "m"
    return [P(asa=asas[i], pt=pernas[i][0], pf=pernas[i][1], cauda=caud[i], olho=olh[i], bico=bic[i])
            for i in range(N)]


def caindo():
    # asa batendo em 8 posicoes (duas batidas por laco), pernas pedalando soltas num ciclo de 16
    asas = ["alta", "alta2", "alta3", "alta2", "meia2", "meia", "f3", "baixa",
            "alta", "alta2", "alta3", "tras2", "tras", "meia", "f2", "baixa2"]
    pt = [(5, 5, 14, BX), (5, 5, 14, BX), (5, 4, 14, BX), (5, 4, 14, BX), (5, 4, 13, BX), (5, 4, 13, BX),
          (5, 5, 13, BX), (5, 5, 13, BX), (5, 6, 14, BX), (5, 6, 14, BX), (5, 5, 14, BX), (5, 5, 14, FR),
          (5, 4, 14, FR), (5, 4, 13, FR), (5, 5, 13, FR), (5, 5, 14, FR)]
    pf = [pt[(i + 8) % 16] for i in range(16)]
    pf = [(8, 8 + (x - 5), y, t) for _, x, y, t in pf]
    caud = ["c", "c", "cc", "cc", "c", "n", "n", "c", "c", "cc", "cc", "c", "c", "n", "n", "c"]
    bic = ["f"] * 16
    bic[2] = bic[10] = "m"
    return [P(asa=asas[i], pt=pt[i], pf=pf[i], cauda=caud[i], bico=bic[i]) for i in range(N)]


def pulo_duplo():
    # batida forte: corpo encolhido (pernas recolhidas), asa em 4 posicoes duas vezes (a 2a mais
    # ampla), cabeca baixa no esforco e terminando na pose de subida.
    seq = [
        ("meia", 1, 0, "b", "esforco", "f", ((5, 4, 12, FR), (8, 8, 12, FR))),
        ("alta2", 1, 0, "b", "esforco", "f", ((5, 4, 12, FR), (8, 8, 12, FR))),
        ("alta3", 1, 0, "n", "esforco", "m", ((5, 4, 12, FR), (8, 7, 12, FR))),
        ("tras2", 1, 1, "n", "esforco", "m", ((5, 4, 12, FR), (8, 7, 12, FR))),
        ("tras", 1, 1, "c", "esforco", "f", ((5, 4, 12, FR), (8, 8, 12, FR))),
        ("baixa_c", 1, 1, "cc", "o", "f", ((5, 5, 12, FR), (8, 8, 12, FR))),
        ("baixa_c2", 1, 0, "cc", "o", "f", ((5, 5, 12, FR), (8, 8, 12, FR))),
        ("f2", 1, 0, "cc", "o", "f", ((5, 5, 12, FR), (8, 9, 12, FR))),
        ("meia2", 1, 0, "c", "esforco", "f", ((5, 4, 12, FR), (8, 9, 12, FR))),
        ("alta3", 1, 0, "c", "esforco", "a", ((5, 4, 12, FR), (8, 8, 12, FR))),
        ("tras2", 0, 0, "n", "o", "a", ((5, 4, 13, FR), (8, 8, 12, FR))),
        ("baixa", 0, 0, "n", "o", "m", ((5, 5, 13, FR), (8, 8, 13, FR))),
        ("baixa2", 0, 0, "c", "o", "f", ((5, 5, 13, FR), (8, 8, 13, FR))),
        ("f3", 0, 0, "c", "o", "f", ((5, 4, 13, FR), (8, 8, 13, FR))),
        ("meia", 0, 0, "cc", "o", "f", ((5, 4, 13, FR), (8, 8, 13, FR))),
        ("meia2", 0, 0, "c", "o", "f", ((5, 4, 13, FR), (8, 8, 13, FR))),
    ]
    return [P(asa=a, by=b, hy=h, cauda=ca, olho=o, bico=bi, pt=pp[0], pf=pp[1])
            for a, b, h, ca, o, bi, pp in seq]


def pousando():
    # impacto em pixels inteiros: achata 2 px e alarga, asas abrem, a cabeca chega atrasada
    # (desce 1 px a mais que o corpo: o "overshoot") e tudo volta ao pato parado.
    seq = [
        # by sq larg hy asa cauda olho pernas
        (1, 0, 0, 0, "alta", "c", "o", ((5, 4, 14, FR), (8, 9, 14, FR))),
        (2, 0, 1, 0, "alta2", "cc", "fechado", ((5, 4, 14, FR), (8, 9, 14, FR))),
        (2, 1, 1, 0, "tras2", "cc", "fechado", ((5, 4, 14, FR), (8, 10, 14, FR))),
        (2, 1, 1, 1, "tras", "c", "fechado", ((5, 4, 14, FR), (8, 10, 14, FR))),
        (2, 0, 1, 1, "meia", "c", "meio", ((5, 4, 14, FR), (8, 9, 14, FR))),
        (2, 0, 0, 1, "meia2", "n", "o", ((5, 4, 14, FR), (8, 9, 14, FR))),
        (1, 0, 0, 1, "f3", "n", "o", ((5, 4, 14, FR), (8, 9, 14, FR))),
        (1, 0, 0, 0, "f2", "b", "o", ((5, 4, 14, FR), (8, 9, 14, FR))),
        (0, 0, 0, 1, "f2", "b", "o", ((5, 5, 14, FR), (8, 9, 14, FR))),
        (0, 0, 0, 1, "f1", "n", "o", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f1", "cc", "o", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f3", "c", "o", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f4", "n", "meio", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f2", "b", "p", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f4", "c", "o", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f0", "n", "o", ((5, 5, 14, FR), (8, 8, 14, FR))),
    ]
    return [P(by=b, sq=s, larg=l, hy=h, asa=a, cauda=ca, olho=o, pt=pp[0], pf=pp[1])
            for b, s, l, h, a, ca, o, pp in seq]
