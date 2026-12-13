"""Pecas de desenho dos chefes no tamanho do jogo (1 px = 1 px do jogo): estrela de tontura,
laco e remendo com contorno proprio, inclinacao em degraus e a ampliacao 2x para a grade."""
import math
from itertools import product

from chefes_partes.jacare_cores import DENTE, ESTRELA
from pixelkit.canvas import Canvas

CRUZ = ((1, 0), (-1, 0), (0, 1), (0, -1))
BRACOS_DA_ESTRELA = ((0, -1), (-1, 0), (1, 0), (0, 1))


def amplia2(cv):
    """Quadro desenhado em pixels do jogo -> grade (blocos 2x2 de uma cor so)."""
    out = Canvas(cv.w * 2, cv.h * 2)
    out.blit(cv, 0, 0, 2)
    return out


def vazio(cv, x, y):
    return not cv.inside(x, y) or cv.px[y][x] is None


def _contorno_da_estrela(cv, cx, cy, contorno):
    volta = [(cx + dx + ex, cy + dy + ey) for dx, dy in BRACOS_DA_ESTRELA + ((0, 0),) for ex, ey in CRUZ]
    for x, y in volta:
        if cv.inside(x, y) and cv.px[y][x] is None:
            cv.px[y][x] = contorno


def estrela(cv, cx, cy, cor=None, miolo=None, contorno=None):
    """Estrela de tontura em "+" de 3x3 (forma fixa), opcionalmente com contorno de 1 px."""
    cor, miolo = cor or ESTRELA, miolo or DENTE
    if contorno is not None:
        _contorno_da_estrela(cv, cx, cy, contorno)
    for dx, dy in BRACOS_DA_ESTRELA:
        cv.set(cx + dx, cy + dy, cor)
    cv.set(cx, cy, miolo)


def laco(cv, x0, y0, linhas, cores, contorno):
    """Desenha um mapa de caracteres (cores = {char: cor}) e poe contorno de 1 px nas casas
    vazias em volta (nao pinta por cima do que ja esta desenhado)."""
    pts = []
    celulas = ((i, j, ch) for j, r in enumerate(linhas) for i, ch in enumerate(r))
    for i, j, ch in celulas:
        if ch in cores:
            cv.set(x0 + i, y0 + j, cores[ch])
            pts.append((x0 + i, y0 + j))
    for (x, y), (ex, ey) in product(pts, CRUZ):
        if cv.inside(x + ex, y + ey) and cv.px[y + ey][x + ex] is None:
            cv.px[y + ey][x + ex] = contorno


def remendo(cv, pts, contorno, por_cima=True):
    """Pinta pts = {(x, y): cor} e poe contorno de 1 px (vizinhos em cruz) em volta. por_cima:
    o contorno cobre o que ja esta desenhado (curativo sobre o corpo, mas so dentro da silhueta);
    senao so ocupa casas vazias (gota no ar)."""
    for (x, y), (ex, ey) in product(list(pts), CRUZ):
        nx, ny = x + ex, y + ey
        if (nx, ny) in pts or not cv.inside(nx, ny):
            continue
        if (por_cima and cv.px[ny][nx] is not None) or (not por_cima and cv.px[ny][nx] is None):
            cv.px[ny][nx] = contorno
    for (x, y), c in pts.items():
        if cv.inside(x, y) and (por_cima or cv.px[y][x] is None):
            cv.px[y][x] = c


def inclina(cv, s, cx):
    """Desloca cada coluna x em round((x - cx) * s) px na vertical (degraus de 1 px)."""
    out = Canvas(cv.w, cv.h)
    for x, y in product(range(cv.w), range(cv.h)):
        dy = int(round((x - cx) * s))
        c = cv.px[y][x]
        if c is not None and 0 <= y + dy < cv.h:
            out.px[y + dy][x] = c
    return out


def gira(cv, rot, cx, cy, tx=0, ty=0):
    """Gira o desenho (cores e partes, ainda sem luz nem contorno) rot graus em volta de
    (cx, cy) e desloca (tx, ty). Positivo = sentido horario (bico para baixo). Vizinho mais
    proximo: depois o contorno de 1 px e refeito em cima do resultado."""
    a = math.radians(rot)
    c, s = math.cos(a), math.sin(a)
    out = Canvas(cv.w, cv.h)
    for y, x in product(range(cv.h), range(cv.w)):
        rx, ry = x + 0.5 - cx - tx, y + 0.5 - cy - ty
        ix = int(math.floor(cx + rx * c + ry * s))
        iy = int(math.floor(cy - rx * s + ry * c))
        if 0 <= ix < cv.w and 0 <= iy < cv.h and cv.px[iy][ix] is not None:
            out.px[y][x] = cv.px[iy][ix]
            out.part[y][x] = cv.part[iy][ix]
    return out
