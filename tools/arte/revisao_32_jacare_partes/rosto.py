"""Rosto do jacare: olho (por expressao), boca fechada ou aberta com dentes, narina e lingua."""
from itertools import product

from revisao_32_jacare_partes.cores import (DENTE, JV_ESC, JV_S, LINGUA, LINGUA_ESC, OLHO, PUPILA,
                                            ROXO, ROXO_L, VERDES)
from revisao_32_jacare_partes.medidas import B, H, HX, PONTA, W
from revisao_32_jacare_partes.pixels import pinta, topo

OLHO_X0 = 61           # olho na bossa (colunas 61..63)
COLUNA_DO_OLHO = 62    # o olho e medido pelo topo desenhado desta coluna
DENTE_DE_FORA = 74     # 4o dente de baixo, por fora da maxila (o jeito do jacare)
DENTES_FECHADA = (64, 67, 70, 77, 80, 83)
DENTES_CERRADOS = (64, 66, 68, 70, 76, 78, 80, 82)
COLUNA_NARINA = 82
COLUNA_LINGUA = 78


def olho(cv, p):
    """Desenha o olho da expressao p.olho e devolve a 1a linha dentro do contorno."""
    ey = topo(cv, COLUNA_DO_OLHO, ("cabeca",)) + 1
    desenha = _OLHOS.get(p.olho)
    if desenha is not None:
        desenha(cv, OLHO_X0, ey, p)
    if p.dano >= 3 and p.olho != "x":
        _olho_roxo(cv, OLHO_X0, ey)
    return ey


def _olho_aberto(cv, x0, ey, p):
    for y in (ey, ey + 1):
        pinta(cv, x0, y, OLHO)
        pinta(cv, x0 + 1, y, PUPILA)
        pinta(cv, x0 + 2, y, OLHO)
    if p.olho == "bravo":  # sobrancelha descendo para o focinho
        pinta(cv, x0, ey, JV_ESC)
        pinta(cv, x0 + 1, ey, JV_ESC)


def _olho_fechado(cv, x0, ey, p):
    for x in range(x0, x0 + 3):
        pinta(cv, x, ey + 1, JV_ESC)


def _olho_apertado(cv, x0, ey, p):
    """">" bem fechado (dor), com ruga em cima e embaixo."""
    for x, y in ((x0, ey + 1), (x0 + 1, ey + 2), (x0 + 2, ey + 2), (x0, ey + 3),
                 (x0 - 1, ey + 1), (x0 - 1, ey + 3)):
        pinta(cv, x, y, PUPILA)
    pinta(cv, x0 + 2, ey + 1, JV_S)
    pinta(cv, x0 + 2, ey + 3, JV_S)


def _olho_x(cv, x0, ey, p):
    for x, y in ((x0, ey + 1), (x0 + 2, ey + 1), (x0 + 1, ey + 2), (x0, ey + 3), (x0 + 2, ey + 3)):
        pinta(cv, x, y, PUPILA)


def _olho_tonto(cv, x0, ey, p):
    """Olho todo amarelo e a pupila dando a volta."""
    for y, x in product((ey, ey + 1), range(x0, x0 + 3)):
        pinta(cv, x, y, OLHO)
    dx, dy = ((0, 0), (1, 0), (2, 0), (2, 1), (1, 1), (0, 1))[p.giro % 6]
    pinta(cv, x0 + dx, ey + dy, PUPILA)


_OLHOS = {"normal": _olho_aberto, "bravo": _olho_aberto, "fechado": _olho_fechado,
          "apertado": _olho_apertado, "x": _olho_x, "tonto": _olho_tonto}


def _olho_roxo(cv, x0, ey):
    for x, y in ((x0 - 1, ey), (x0 - 1, ey + 1), (x0, ey + 2), (x0 + 1, ey + 2),
                 (x0 + 2, ey + 2), (x0 + 3, ey + 1)):
        if cv.px[y][x] in VERDES:
            cv.px[y][x] = ROXO if y < ey + 2 else ROXO_L


def boca_fechada(cv, p):
    """Labio (linha escura) e dentes de fora com a boca fechada."""
    sem = {DENTE_DE_FORA} if p.dano >= 2 else set()
    for x in range(HX - 1, PONTA):
        y = B - 7 + p.cab_dy - p.sobe(x) + p.sh(x)
        if x <= HX:
            y -= 1  # canto da boca sobe (sorriso de jacare)
        pinta(cv, x, y, JV_ESC)
    dentes = DENTES_FECHADA if not p.dentes_cerrados else DENTES_CERRADOS
    for x in dentes:
        if x not in sem:
            pinta(cv, x, B - 6 + p.cab_dy + p.sh(x), DENTE)
    x = DENTE_DE_FORA
    if x not in sem:
        y = B - 7 + p.cab_dy + p.sh(x)
        pinta(cv, x, y, DENTE)
        pinta(cv, x, y - 1, DENTE)


def boca_aberta_dentes(cv, p):
    sem = {74, 75} if p.dano >= 2 else set()
    for x in range(HX + 3, PONTA):
        y0 = B - 7 + p.cab_dy - p.sobe(x) + p.sh(x)   # ultima linha da maxila
        y1 = B - 6 + p.cab_dy + p.desce(x) + p.sh(x)  # primeira da mandibula
        vao = y1 - y0 - 1
        if vao < 2:
            continue
        comp = 2 if vao >= 6 else 1
        if x % 3 == 2 and x not in sem:  # de cima
            _dente_de_cima(cv, x, y0, comp)
        if x % 3 == 0 and x not in sem and (p.vao_desde is None or x < p.vao_desde):
            _dente_de_baixo(cv, x, y1, comp)


def _dente_de_cima(cv, x, y0, comp):
    for k in range(comp):
        y = y0 + 1 + k
        if cv.px[y][x] is None or cv.part[y][x] == "boca":
            cv.px[y][x] = DENTE


def _dente_de_baixo(cv, x, y1, comp):
    # na frente da boca o vao e vazado (sem garganta): o dente fica sobre o vazio
    for k in range(comp):
        y = y1 - 1 - k
        if cv.px[y][x] is None or cv.part[y][x] == "boca":
            cv.px[y][x] = DENTE


def narina(cv, p):
    t = topo(cv, COLUNA_NARINA, ("cabeca",))
    pinta(cv, COLUNA_NARINA, t + 1, JV_S)


def lingua(cv, p):
    if p.lingua <= 0:
        return
    x = COLUNA_LINGUA + p.lingua_dx
    y0 = B - 6 + p.cab_dy + p.sh(x)
    pts = []
    for k in range(p.lingua):
        pts.append((x, y0 + k))
        pts.append((x + 1, y0 + k))
    pts.append((x + (1 if p.lingua_dx >= 0 else 0), y0 + p.lingua))
    for (xx, yy) in pts:
        if 0 <= yy < H:
            cv.px[yy][xx] = LINGUA
    for (xx, yy), (ex, ey) in product(pts, ((1, 0), (-1, 0), (0, 1))):
        nx, ny = xx + ex, yy + ey
        if (nx, ny) not in pts and 0 <= nx < W and 0 <= ny < H and cv.px[ny][nx] is None:
            cv.px[ny][nx] = LINGUA_ESC
