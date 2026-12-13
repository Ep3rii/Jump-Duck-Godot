"""Pernas da vaca (linhas 17-22; a 23 e o contorno): em pe, agachada, no ar e abertas."""
from revisao_09_bichos_partes.grade import pontos


def _vac_perna_dobrada(g, lx, y_topo):
    """Perna de perto (l), risco (O) e perna de longe (d) ate a linha 21; cascos na 22."""
    for y in range(y_topo, 22):
        pontos(g, [(lx, y), (lx + 1, y)], "l")
        pontos(g, [(lx + 2, y)], "O")
        pontos(g, [(lx + 3, y)], "d")
    pontos(g, [(lx, 22), (lx + 1, 22), (lx + 3, 22)], "h")
    pontos(g, [(lx + 2, 22)], "O")


def _vac_pernas_voo(g, bx, oy):
    fy = oy + 10
    for lx in (7 + bx, 18 + bx):
        for y in range(fy, fy + 4):
            pontos(g, [(lx, y), (lx + 1, y)], "l")
            pontos(g, [(lx + 3, y - 1)], "d")
        pontos(g, [(lx, fy + 4), (lx + 1, fy + 4)], "h")
        pontos(g, [(lx + 3, fy + 3)], "h")


def _vac_perna_aberta(g, lx, d):
    for i, y in enumerate(range(17, 22)):
        xx = lx + (d if i >= 3 else 0)
        pontos(g, [(xx, y), (xx + 1, y)], "l")
        pontos(g, [(xx + 2, y)], "O")
    pontos(g, [(lx + d, 22), (lx + d + 1, 22), (lx + d + 2, 22)], "h")


def vac_pernas(g, pernas, bx, oy):
    if pernas == "pe":
        _vac_perna_dobrada(g, 7, 17)
        _vac_perna_dobrada(g, 18, 17)
    elif pernas == "agacha":
        _vac_perna_dobrada(g, 6, 18)
        _vac_perna_dobrada(g, 17, 18)
    elif pernas == "voo":
        _vac_pernas_voo(g, bx, oy)
    elif pernas == "abre":
        _vac_perna_aberta(g, 6, -1)
        _vac_perna_aberta(g, 19, 1)
