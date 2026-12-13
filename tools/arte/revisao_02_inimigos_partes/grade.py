"""Utilidades de grade (1 px = 1 px do jogo): copiar, deslocar, sumir em quadriculado, achatar,
escurecer a borda, montar a tira e gravar o PNG."""
import math
from itertools import product

from pixelkit.canvas import Canvas
from pixelkit.contorno import contorna

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
CRUZ = ((1, 0), (-1, 0), (0, 1), (0, -1))


def vazio(cv, x, y):
    return not cv.inside(x, y) or cv.px[y][x] is None


def encosta_no_vazio(cv, x, y):
    return any(vazio(cv, x + dx, y + dy) for dx, dy in CRUZ)


def pixels(cv):
    """(y, x) de todo o quadro, linha por linha."""
    return product(range(cv.h), range(cv.w))


def copia(cv):
    out = Canvas(cv.w, cv.h)
    for y in range(cv.h):
        out.px[y] = list(cv.px[y])
        out.part[y] = list(cv.part[y])
    return out


def desloca(cv, dx, dy):
    out = Canvas(cv.w, cv.h)
    for y, x in pixels(cv):
        if cv.px[y][x] is not None and out.inside(x + dx, y + dy):
            out.px[y + dy][x + dx] = cv.px[y][x]
    return out


def dissolve(cv, frac, semente=0):
    """Some em quadriculado (Bayer 4x4): frac 0 = inteiro, 1 = nada. Alfa sempre 0 ou 255."""
    out = copia(cv)
    lim = frac * 16.0
    for y, x in pixels(cv):
        if out.px[y][x] is not None and BAYER[(y + semente) % 4][(x + semente) % 4] < lim:
            out.px[y][x] = None
    return out


def tira_contorno(cv, cores):
    """Tira o anel de fora (pixels de 'cores' na beirada da silhueta)."""
    out = copia(cv)
    for y, x in pixels(cv):
        if cv.px[y][x] in cores and encosta_no_vazio(cv, x, y):
            out.px[y][x] = None
    return out


def _espelha_y(cv, ay):
    out = Canvas(cv.w, cv.h)
    for y in range(cv.h):
        ys = int(math.floor(2 * ay - y - 0.5))
        if 0 <= ys < cv.h:
            out.px[y] = list(cv.px[ys])
    return out


def escala_y(cv, sy, ay, cores_contorno, contorno):
    """Achata/estica na vertical em volta da linha ay (sy < 0 = de cabeca para baixo), pelo
    vizinho mais proximo, refazendo o contorno de 1 px depois (sy = -1 so espelha: pernas
    finas de 2 px nao perdem nada)."""
    if abs(sy + 1.0) < 1e-6:
        return _espelha_y(cv, ay)
    base = tira_contorno(cv, cores_contorno)
    out = Canvas(cv.w, cv.h)
    if abs(sy) < 1e-3:
        return out
    for y in range(cv.h):
        ys = int(math.floor(ay + (y + 0.5 - ay) / sy))
        if 0 <= ys < cv.h:
            out.px[y][:] = base.px[ys][:cv.w]
    contorna(out, contorno)
    return out


def borda_escura(cv, clara, escura):
    """Os pixels 'clara' que encostam no vazio viram 'escura' (contorno externo da familia)."""
    troca = [(x, y) for y, x in pixels(cv) if cv.px[y][x] == clara and encosta_no_vazio(cv, x, y)]
    for x, y in troca:
        cv.px[y][x] = escura


def tira(quadros):
    w, h = quadros[0].w, quadros[0].h
    cv = Canvas(w * len(quadros), h)
    for i, q in enumerate(quadros):
        cv.blit(q, i * w, 0)
    return cv


def salva_png(cv, path):
    from PIL import Image
    img = Image.new("RGBA", (cv.w, cv.h), (0, 0, 0, 0))
    px = img.load()
    for y, x in pixels(cv):
        c = cv.px[y][x]
        if c is not None:
            px[x, y] = (c[0], c[1], c[2], 255)
    img.save(path)
