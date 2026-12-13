"""Balaozinho '...' (16x16): os pontos acendem um a um, o balao estufa e sobe/desce 1 px."""
from revisao_09_bichos_partes.grade import carimba, fecha, nova, pontos

# B miolo branco (rampa), D ponto apagado, M ponto meio aceso, A ponto aceso
BAL_CORES = {"B": ("ffffff", "ffffff", "c0cbdc"), "D": "c0cbdc", "M": "8b9bb4", "A": "262b44"}


def balao(dy=0, d=(0, 0, 0), sobe=(0, 0, 0), largo=False):
    """d: estado de cada ponto (0 apagado, 1 meio, 2 aceso); sobe: ponto 1 px acima;
    largo: o balao estufa 1 px de cada lado (quando os 3 acendem)."""
    g = nova(16, 16)
    y0 = 5 + dy
    m = 1 if largo else 0
    carimba(g, 2 - m, y0, [".".ljust(1) + "B" * (10 + 2 * m) + "."])
    carimba(g, 1 - m, y0 + 1, ["B" * (14 + 2 * m)])
    carimba(g, 1 - m, y0 + 2, ["B" * (14 + 2 * m)])
    carimba(g, 1 - m, y0 + 3, ["B" * (14 + 2 * m)])
    carimba(g, 2 - m, y0 + 4, [".".ljust(1) + "B" * (10 + 2 * m) + "."])
    carimba(g, 6, y0 + 5, ["BBB"])  # bico do balao (centro-baixo)
    carimba(g, 7, y0 + 6, ["B"])
    cor = {0: "D", 1: "M", 2: "A"}
    for i in range(3):
        x = 4 + i * 3
        y = y0 + 2 - sobe[i]
        c = cor[d[i]]
        pontos(g, [(x, y), (x + 1, y)], c)
        if d[i] == 2:
            pontos(g, [(x, y + 1), (x + 1, y + 1)] if not sobe[i] else [(x, y + 1), (x + 1, y + 1)], c)
    return fecha(g)


def balao_quadros():
    # (dy, pontos, sobe, largo): os pontos acendem um a um pulando, os tres acesos, o balao
    # estufa e eles apagam na mesma ordem; o balao sobe e desce 1 px no caminho
    seq = [
        (0, (0, 0, 0), (0, 0, 0), False),
        (0, (1, 0, 0), (0, 0, 0), False),
        (0, (2, 0, 0), (1, 0, 0), False),
        (-1, (2, 1, 0), (0, 0, 0), False),
        (-1, (2, 2, 0), (0, 1, 0), False),
        (-1, (2, 2, 1), (0, 0, 0), False),
        (-1, (2, 2, 2), (0, 0, 1), False),
        (-1, (2, 2, 2), (0, 0, 0), True),
        (0, (2, 2, 2), (0, 0, 0), False),
        (0, (1, 2, 2), (0, 0, 0), False),
        (0, (0, 2, 2), (0, 1, 0), False),
        (0, (0, 1, 2), (0, 0, 0), False),
        (1, (0, 0, 2), (0, 0, 1), False),
        (1, (0, 0, 1), (0, 0, 0), False),
        (1, (0, 0, 0), (0, 0, 0), True),
        (0, (1, 1, 1), (0, 0, 0), False),
    ]
    return [balao(*s) for s in seq]
