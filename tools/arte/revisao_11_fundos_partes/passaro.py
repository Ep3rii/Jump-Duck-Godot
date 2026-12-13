"""Passarinho distante (silhueta em 'm') batendo as asas em 16 fases."""
import math
from itertools import product

from revisao_11_fundos_partes.cores import N, TAU, c
from revisao_11_fundos_partes.grade import Grade

P_PERTO, P_LONGE = c("3a4466"), c("181425")
AMOSTRAS_MINIMAS = 5  # de 16 (4x4) para o pixel contar como coberto


def _perto_do_segmento(px, py, segmento, esp):
    (x0, y0), (x1, y1) = segmento
    vx, vy = x1 - x0, y1 - y0
    L2 = vx * vx + vy * vy or 1e-9
    t = max(0.0, min(1.0, ((px - x0) * vx + (py - y0) * vy) / L2))
    return math.hypot(px - x0 - t * vx, py - y0 - t * vy) <= esp


def _amostras_cobertas(x, y, segs, esp):
    n = 0
    for sy, sx in product(range(4), range(4)):
        px, py = x + (sx + 0.5) / 4, y + (sy + 0.5) / 4
        if any(_perto_do_segmento(px, py, s, esp) for s in segs):
            n += 1
    return n


def _segmentos(segs, w=8, h=8, esp=0.42):
    """Pixels cobertos por segmentos de reta (4x4 amostras, meia espessura 'esp')."""
    return {(x, y) for y, x in product(range(h), range(w))
            if _amostras_cobertas(x, y, segs, esp) >= AMOSTRAS_MINIMAS}


def _asa(p, cy, lado, comp):
    """Ombro e ponta da asa (dois segmentos)."""
    ang = math.radians(58.0) * math.cos(p)                       # + = para cima
    dobra = math.radians(70.0) * max(0.0, -math.sin(p))           # subida: ponta cai
    dobra -= math.radians(22.0) * max(0.0, math.sin(p))           # descida: ponta sobe
    ox = 3.5 + lado * 0.5 + 0.5
    oy = cy + 0.5
    braco = comp * 0.55
    wx, wy = ox + lado * braco * math.cos(ang), oy - braco * math.sin(ang)
    a2 = ang - dobra
    mao = comp * 0.5
    tx, ty = wx + lado * mao * math.cos(a2), wy - mao * math.sin(a2)
    return [((ox, oy), (wx, wy)), ((wx, wy), (tx, ty))]


def passaro(f):
    """Visto de frente/longe (silhueta em 'm', como os passaros de longe), voando. Corpo 181425
    de 2 px com cabeca, asas 3a4466 com ombro e ponta (dois segmentos). Descida (f 0-7): asa
    esticada, ponta acompanhando; subida (f 8-15): punho dobrado, ponta caida e atrasada. A asa
    da direita (de longe) e 1 px mais curta. O corpo sobe na descida e desce na subida."""
    g = Grade(8, 8)
    p = TAU * f / N
    cy = 4.0 + 0.85 * math.sin(p + 0.4)
    asas = []
    for lado, comp in ((-1, 3.7), (1, 3.0)):
        asas += _asa(p, cy, lado, comp)
    for q in _segmentos(asas, esp=0.42):
        g.put(q[0], q[1], P_PERTO)
    by = int(math.floor(cy + 0.5))
    for x in (3, 4):
        g.put(x, by, P_LONGE)
    g.put(4, by - 1, P_LONGE)   # cabeca (olhando para a direita, para onde voa)
    return g
