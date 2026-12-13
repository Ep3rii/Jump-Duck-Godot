"""Velas de chao (tres alturas) e o candelabro de ferro, com chamas tremendo cada uma no seu tempo."""
from revisao_34_torre_decor_partes.cores import (
    BRANCO, CONT, CONT_P, CREME, FER, FER_ESC, FER_LUZ, MAD_CLARA, MAD_ESC, N, OURO, OURO_ESC,
    OURO_LUZ)
from revisao_34_torre_decor_partes.grade import G

# 8 desenhos de chama (dx, dy a partir do pavio, cor) e a ordem deles no laco de 16: cada vela
# segue a mesma ordem com a sua fase, e a ordem foi escolhida (busca com semente fixa) para que
# as velas juntas nunca repitam o desenho e a chama nunca fique igual de um quadro para o outro.
CHAMAS = [
    ((0, -1, "o"), (0, -2, "l"), (0, -3, "e")),
    ((0, -1, "o"), (0, -2, "l"), (0, -3, "o"), (0, -4, "e")),
    ((0, -1, "o"), (0, -2, "l"), (1, -3, "e")),
    ((0, -1, "o"), (0, -2, "l"), (-1, -3, "e")),
    ((0, -1, "o"), (0, -2, "l"), (0, -3, "o"), (1, -4, "e")),
    ((0, -1, "o"), (0, -2, "l"), (0, -3, "o"), (-1, -4, "e")),
    ((0, -1, "o"), (-1, -1, "e"), (0, -2, "l"), (0, -3, "e")),
    ((0, -1, "o"), (1, -1, "e"), (0, -2, "o")),
]
ORDEM_CHAMA = [4, 5, 1, 4, 2, 7, 6, 3, 1, 3, 0, 6, 2, 6, 4, 5]
VELAS = [(4, 14, 9, 0), (8, 14, 6, 5), (12, 14, 4, 10)]  # (x, base, altura, fase)
CAND_W, CAND_H = 18, 40
CAND_VELAS = [(3, 14, 5, 0), (9, 11, 7, 6), (14, 14, 5, 11)]  # (x, base, altura, fase)
BRACOS_CANDELABRO = ((7, 17), (6, 17), (5, 17), (4, 16), (3, 15), (11, 17), (12, 17), (13, 17),
                     (14, 16), (15, 15))


def _chama(g, cx, topo, f, fase):
    """Chama pequena em cima do pavio (cx, topo): desenho ORDEM_CHAMA[(f + fase) % 16]."""
    cores = {"o": OURO, "l": OURO_LUZ, "e": OURO_ESC}
    for dx, dy, k in CHAMAS[ORDEM_CHAMA[(f + fase) % N]]:
        g.put(cx + dx, topo + dy, cores[k])


def _vela(g, cx, base, alto, larg=3):
    x0 = cx - larg // 2
    for y in range(base - alto + 1, base + 1):
        for i in range(larg):
            g.put(x0 + i, y, BRANCO if i == 0 else (CREME if i < larg - 1 else MAD_CLARA))
    g.put(x0 + larg - 1, base - alto + 2, CREME)  # cera escorrida
    g.put(x0 + larg - 1, base - alto + 3, CREME)
    g.put(cx, base - alto, MAD_ESC)               # pavio
    return base - alto


def velas_quadro(f):
    g = G(16, 16)
    g.rect(1, 14, 14, 14, CREME)
    g.rect(2, 13, 13, 13, MAD_CLARA)
    for cx, base, alto, fase in VELAS:
        topo = _vela(g, cx, base - 1, alto)
        _chama(g, cx, topo, f, fase)
    return g.contorna(CONT)


def _pe_e_haste(g):
    g.rect(5, 37, 13, 37, FER)                    # pe de tres garras
    g.rect(4, 38, 6, 38, FER_ESC)
    g.rect(12, 38, 14, 38, FER_ESC)
    g.rect(8, 38, 10, 38, FER)
    g.put(5, 37, FER_LUZ)
    for y in range(16, 37):                       # haste com nos
        g.put(8, y, FER_LUZ)
        g.put(9, y, FER)
        g.put(10, y, FER_ESC)
    for y in (22, 30):
        g.rect(7, y, 11, y, FER)
        g.put(7, y, FER_LUZ)
        g.put(11, y, FER_ESC)


def candelabro(f):
    g = G(CAND_W, CAND_H)
    _pe_e_haste(g)
    for x, y in BRACOS_CANDELABRO:                # bracos em curva para os lados
        g.put(x, y, FER if x < 9 else FER_ESC)
    g.put(9, 15, FER_LUZ)
    g.put(9, 14, FER)
    for cx, base, alto, fase in CAND_VELAS:      # pratinhos
        g.rect(cx - 2, base + 1, cx + 2, base + 1, FER_LUZ)
        g.put(cx + 2, base + 1, FER)
    for cx, base, alto, fase in CAND_VELAS:
        topo = _vela(g, cx, base, alto)
        _chama(g, cx, topo, f, fase)
    return g.contorna(CONT_P)
