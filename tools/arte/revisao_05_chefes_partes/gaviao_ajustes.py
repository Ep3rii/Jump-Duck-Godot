"""Ajustes do lote 5 sobre o gaviao de chefes_partes: contorno externo das aves menores, pernas
desenhadas depois da pose e o fundo do corpo numa coluna."""
from chefes_partes.desenho import CRUZ, vazio
from chefes_partes.gaviao_cores import G_CONT, G_PATA, G_PATA_CONT
from revisao_05_chefes_partes.cores import C_BICHO
from revisao_05_chefes_partes.grade import pixels

G_CONT_VELHO = G_CONT        # 181425: contorno antigo (vira miolo escuro)


def _vira_contorno(cv, x, y):
    c = cv.px[y][x]
    if c is None:
        return False
    if not (c == G_CONT_VELHO or (c == G_PATA_CONT and cv.part[y][x] == "pata")):
        return False
    return any(vazio(cv, x + dx, y + dy) for dx, dy in CRUZ)


def contorno_ave(cv):
    """Borda de fora do desenho (vizinho vazio em cruz) em 3e2731: o 181425 antigo do contorno e
    o be4a2f da borda das patas viram o contorno das aves menores; 181425 fica so no miolo."""
    mud = [(x, y) for y, x in pixels(cv) if _vira_contorno(cv, x, y)]
    for x, y in mud:
        cv.px[y][x] = C_BICHO
    return cv


def perna(pts, x_quadril, y_quadril, x_pe, y_pe, dedos_frente=2):
    """Canela de 2 px do quadril ate o tornozelo e garra: dedos para a frente e 1 para tras."""
    n = max(1, y_pe - y_quadril)
    for s in range(n + 1):
        x = int(round(x_quadril + (x_pe - x_quadril) * s / n))
        y = y_quadril + s
        pts[(x, y)] = G_PATA
        pts[(x + 1, y)] = G_PATA
    for t in range(dedos_frente):
        pts[(x_pe + 2 + t, y_pe)] = G_PATA
    pts[(x_pe - 1, y_pe)] = G_PATA


def fundo_corpo(cv, x):
    ys = [y for y in range(cv.h) if cv.px[y][x] is not None]
    return max(ys) if ys else None
