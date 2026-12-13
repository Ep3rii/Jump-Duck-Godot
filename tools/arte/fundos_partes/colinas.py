"""Morro generico das colinas: corpo, crista de luz, matas de copas redondas e contorno opcional.
Desenhado direto em pixels do jogo (G colunas, emenda nas pontas) e ampliado para a grade de 32
no fim, para o reduz2 so amostrar (nada de contorno refeito nem pixel solto)."""
import math

from pixelkit.canvas import Canvas
from fundos_partes.contorno import V4, contorno_g
from fundos_partes.grade import G, amplia


def perfil(base, ondas):
    """Altura do morro em pixels do jogo (G colunas, emenda nas pontas)."""
    return [int(round(base + sum(a * math.sin(2 * math.pi * n * x / G + f) for a, n, f in ondas)))
            for x in range(G)]


def colinas(H, alt, cor, cor_luz, luz_h, matas, raio, mata, mata_s, mata_luz=None,
            contorno=None, extras=None):
    """H e alt em pixels do jogo. Devolve a peca ja ampliada para a grade de 32."""
    cv = Canvas(G, H)
    topo = [H - a for a in alt]
    morro = _morro(cv, topo, H, cor, cor_luz, luz_h)
    copas, luz, sombra = _matas(cv, topo, H, matas, raio, mata_luz)
    if sombra:
        # ponta de 1 px da meia-lua (sem vizinho de sombra nos 4 lados) vira mata
        sombra = {(px, py) for px, py in sombra
                  if any(((px + dx) % G, py + dy) in sombra for dx, dy in V4)}
    for px, py in copas:
        if (px, py) in luz:
            c = mata_luz
        elif (px, py) in sombra:
            c = mata_s
        else:
            c = mata
        cv.px[py][px] = c
    if extras:
        extras(cv, topo)
    if contorno:
        _contorno_colinas(cv, morro, copas, contorno, cor_luz)
    return amplia(cv)


def _morro(cv, topo, H, cor, cor_luz, luz_h):
    morro = set()
    for x, y in ((x, y) for x in range(G) for y in range(topo[x], H)):
        cv.px[y][x] = cor_luz if y < topo[x] + luz_h else cor
        morro.add((x, y))
    return morro


def _matas(cv, topo, H, matas, raio, mata_luz):
    """Matas: copas redondinhas apoiadas no morro. Devolve (copas, luz, sombra)."""
    copas = set()
    luz = set()
    sombra = set()
    for x0, j in ((x0, j) for x0, n in matas for j in range(n)):
        _copa(cv, topo, H, x0, j, raio, mata_luz, (copas, luz, sombra))
    return copas, luz, sombra


def _copa(cv, topo, H, x0, j, raio, mata_luz, conjuntos):
    copas, luz, sombra = conjuntos
    r = raio + ((x0 * 7 + j * 5) % 3) - 1
    x = (x0 + j * int(round(r * 1.6))) % G
    cy = topo[x] - r + 2
    fora = set((px % G, py) for px, py in cv.mask_ellipse(x + 0.5, cy, r, r) if 0 <= py < H)
    if mata_luz:  # luz: miolo deslocado para cima/esquerda
        luz |= set((px % G, py) for px, py in cv.mask_ellipse(x - 1.5, cy - 2, r - 3, r - 3))
    else:  # sem luz: meia-lua de sombra embaixo/direita
        dentro = set((px % G, py) for px, py in cv.mask_ellipse(x - 1, cy - 1, r, r))
        # a copa seguinte fica na frente: tira dela a meia-lua das anteriores (a sombra
        # de uma mata nao risca a vizinha)
        sombra -= fora
        sombra |= fora - dentro
    copas |= fora


def _contorno_colinas(cv, morro, copas, contorno, cor_luz):
    silhueta = morro | copas
    contorno_g(cv, copas, contorno)               # cada copa com borda propria
    contorno_g(cv, silhueta, contorno)            # e a silhueta toda contra o ceu
    # ponta de crista de 1 px presa entre duas copas (contorno dos dois lados) vira contorno
    ponta = [(x, y) for x, y in morro - copas if cv.px[y][x] == cor_luz
             and cv.px[y][(x - 1) % G] == contorno and cv.px[y][(x + 1) % G] == contorno]
    for x, y in ponta:
        cv.px[y][x] = contorno
