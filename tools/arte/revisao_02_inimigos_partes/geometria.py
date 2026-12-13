"""Geometria do boneco de ave: giro de ponto, oval em poligono e a asa de dois segmentos."""
import math


def gira_ponto(p, ang, c=(0.0, 0.0)):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)


def oval(cx, cy, rx, ry, n=20):
    return [(cx + math.cos(2 * math.pi * (i + 0.5) / n) * rx, cy + math.sin(2 * math.pi * (i + 0.5) / n) * ry)
            for i in range(n)]


def direcao_da_asa(ang):
    """Vetor da asa: 0 graus = para tras (-x), positivo = para cima."""
    a = math.radians(ang)
    return (-math.cos(a), -math.sin(a))


def _borda_de_tras(S, E, T, n1, n2, w1, w2, penas):
    """Da ponta volta ao cotovelo e ao ombro, com dentes de 1 px (penas)."""
    tras = []
    for i in range(1, penas + 1):
        f = i / float(penas + 1)
        bx = T[0] + (E[0] - T[0]) * f - n2[0] * w2 * f
        by = T[1] + (E[1] - T[1]) * f - n2[1] * w2 * f
        dente = 0.9 if i % 2 else 0.0
        tras.append((bx - n2[0] * dente, by - n2[1] * dente))
    tras.append((E[0] - n2[0] * w2 * 0.9, E[1] - n2[1] * w2 * 0.9))
    tras.append((S[0] - n1[0] * w1 * 0.6, S[1] - n1[1] * w1 * 0.6))
    return tras


def asa_poligono(S, a1, a2, L1, L2, w1, w2, penas):
    """Poligono da asa: braco (S -> cotovelo) e mao (cotovelo -> ponta), borda da frente lisa
    e a de tras em dentes de 1 px (penas). Devolve tambem a ponta."""
    d1 = direcao_da_asa(a1)
    E = (S[0] + d1[0] * L1, S[1] + d1[1] * L1)
    d2 = direcao_da_asa(a1 + a2)
    T = (E[0] + d2[0] * L2, E[1] + d2[1] * L2)
    # normal "da frente" (lado de cima da asa quando ela esta para tras)
    n1 = (d1[1], -d1[0])
    n2 = (d2[1], -d2[0])
    if a1 < -90 or a1 > 90:
        n1, n2 = (-n1[0], -n1[1]), (-n2[0], -n2[1])
    frente = [(S[0] + n1[0] * w1 * 0.5, S[1] + n1[1] * w1 * 0.5),
              (E[0] + (n1[0] + n2[0]) * 0.25 * w2, E[1] + (n1[1] + n2[1]) * 0.25 * w2), T]
    return frente + _borda_de_tras(S, E, T, n1, n2, w1, w2, penas), T
