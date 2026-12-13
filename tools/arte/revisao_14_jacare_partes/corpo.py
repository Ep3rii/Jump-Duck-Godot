"""Transformacoes do corpo inteiro (ou so da cabeca) do jacare nos blocos novos e a leitura do
topo do desenho e do olho."""
from itertools import product

from chefes_partes.desenho import inclina as inclina_colunas
from chefes_partes.jacare_cores import OLHO, PUPILA
from pixelkit.canvas import Canvas
from pixelkit.contorno import contorna
from revisao_05_chefes_partes.cores import JB, JV, JV_ESC, JW
from revisao_05_chefes_partes.grade import escala_v
from revisao_14_jacare_partes.medidas import EFEITOS, H


def topo(cv, x, ignora=EFEITOS):
    """1a linha com desenho (que nao seja efeito) na coluna x."""
    for y in range(cv.h):
        c = cv.px[y][x] if 0 <= x < cv.w else None
        if c is not None and c not in ignora:
            return y
    return cv.h


def escala(cv, sy, ym=JB + 1.5):
    """Escala vertical em volta da linha da barriga (os pes ficam no lugar) e refaz o contorno."""
    if abs(sy - 1.0) < 1e-3:
        return cv
    out = escala_v(cv, ym, sy)
    contorna(out, JV_ESC, modo="dentro")
    return out


def inclina(cv, s):
    if abs(s) < 1e-3:
        return cv
    return inclina_colunas(cv, s, JW // 2)


def so_cabeca(cv, dy, x0=H - 2):
    """Desloca so as colunas da cabeca (x >= x0) dy px na vertical (cabeca tombando/sacudindo);
    as 4 colunas antes dela descem a metade."""
    if dy == 0:
        return cv
    out = Canvas(cv.w, cv.h)
    for x, y in product(range(cv.w), range(cv.h)):
        d = dy if x >= x0 else (dy // 2 if x >= x0 - 4 else 0)
        c = cv.px[y][x]
        if c is not None and 0 <= y + d < cv.h:
            out.px[y + d][x] = c
    contorna(out, JV_ESC, modo="dentro")
    return out


def olho_apertado(cv):
    """Olho fechado com forca (dor): troca a iris/pupila por um ">" escuro de 3x3."""
    pos = [(x, y) for y in range(cv.h) for x in range(H, JW) if cv.px[y][x] in (OLHO, PUPILA)]
    if not pos:
        return None
    x0 = min(p[0] for p in pos)
    y0 = min(p[1] for p in pos)
    for x, y in pos:
        cv.px[y][x] = JV
    for x, y in ((x0 - 1, y0 - 1), (x0, y0), (x0 + 1, y0 + 1), (x0, y0 + 1), (x0 - 1, y0 + 2)):
        if cv.inside(x, y) and cv.px[y][x] is not None:
            cv.px[y][x] = JV_ESC
    return x0, y0


def olho_pos(cv):
    pos = [(x, y) for y in range(cv.h) for x in range(H - 2, JW) if cv.px[y][x] in (OLHO, PUPILA)]
    if not pos:
        return (H + 3, JB - 15)
    return min(p[0] for p in pos), min(p[1] for p in pos)
