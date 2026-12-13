"""Coracao desenhado em qualquer tamanho (silhueta, luz, sombra, reflexo) e a vida extra."""
from itertools import product

from revisao_03_itens_partes.cores import BRANCO, CONT, VERM, VERM_L, VERM_S
from torre_rei_partes.mascaras import borda_fora, vazio


def coracao_mask(W, H):
    """Silhueta (com o anel do contorno) de um coracao de W x H px: dois lobos redondos e a
    ponta embaixo. Devolve (miolo, contorno) como conjuntos de (x, y) dentro de W x H."""
    w, h = W - 2, H - 2
    miolo = set()
    for y, x in product(range(h), range(w)):
        if _no_coracao(x + 0.5, y + 0.5, w, h):
            miolo.add((x + 1, y + 1))
    anel = borda_fora(miolo)
    return miolo, anel


def _no_coracao(px, py, w, h):
    r = w / 4.0
    dentro = False
    for cx in (w / 4.0, 3 * w / 4.0):
        if (px - cx) ** 2 + (py - r) ** 2 <= (r + 0.25) ** 2:
            dentro = True
    if py >= r:
        meia = (w / 2.0) * (1 - (py - r) / (h - r + 0.1))
        if abs(px - w / 2.0) <= meia + 0.3:
            dentro = True
    if py < r - 0.4 and abs(px - w / 2.0) < 1.0:
        dentro = False                  # o vao entre os lobos
    return dentro


def coracao_pinta(W, H, ox, oy, variante=0, cores=(VERM_L, VERM, VERM_S), reflexo=None):
    """Coracao W x H com o canto em (ox, oy) num quadro 16x16: luz no lobo esquerdo,
    sombra na beirada de baixo/direita, contorno 3e2731. variante muda o brilho de cima."""
    qd = vazio(16, 16)
    miolo, anel = coracao_mask(W, H)
    L, M, S = cores
    for (x, y) in anel:
        if 0 <= x + ox < 16 and 0 <= y + oy < 16:
            qd[y + oy][x + ox] = CONT
    for (x, y) in miolo:
        cor = M
        if (x + 1, y) not in miolo or ((x, y + 1) not in miolo and x >= W // 2 - 1):
            cor = S
        qd[y + oy][x + ox] = cor
    # brilho no lobo esquerdo (a cor clara) e 1 px branco no alto/esquerda
    lx, ly = 2 + ox, 2 + oy
    blocos = {0: [(0, 0), (1, 0), (0, 1), (1, 1)], 1: [(0, 0), (1, 0), (2, 0), (0, 1)],
              2: [(0, 0), (0, 1), (1, 0)], 3: [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2)]}[variante]
    for (dx, dy) in blocos:
        p = (lx + dx - ox, ly + dy - oy)
        if p in miolo:
            qd[ly + dy][lx + dx] = L
    if variante in (0, 3) and (2, 2) in miolo:
        qd[ly][lx] = BRANCO
    if reflexo is not None:
        _reflexo(qd, miolo, reflexo, (ox, oy), S)
    return qd


def _reflexo(qd, miolo, reflexo, origem, S):
    """Faixa de reflexo diagonal (x + y = k)."""
    ox, oy = origem
    for (x, y) in miolo:
        if reflexo <= x + y <= reflexo + 1 and qd[y + oy][x + ox] != S:
            qd[y + oy][x + ox] = VERM_L if (x + y) == reflexo + 1 else BRANCO


def _coracao_centro(W, H, **kw):
    return coracao_pinta(W, H, (16 - W) // 2, (16 - H) // 2 + 1, **kw)


def vida():
    """Batida dupla (11 -> 14 px e 11 -> 13 px, 1 px por quadro) e 8 quadros de pausa com um
    reflexo descendo pelo coracao. As alturas acompanham a largura (a subida estica 1 px)."""
    seq = [  # (largura, altura, variante do brilho)
        (11, 10, 0), (12, 11, 1), (13, 12, 1), (14, 12, 3), (13, 11, 0), (12, 10, 2),
        (13, 12, 3), (12, 11, 0)]
    qs = [_coracao_centro(W, H, variante=v) for (W, H, v) in seq]
    for i in range(8):                          # pausa: reflexo atravessando de cima/esq.
        qs.append(_coracao_centro(11, 10, variante=2 if i < 4 else 0, reflexo=(3, 4, 6, 7, 8, 10, 11, 12)[i]))
    return qs
