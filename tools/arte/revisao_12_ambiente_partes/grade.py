"""Grade de pixels (lista de linhas, None = vazio) e arredondamentos usados pelas pecas."""
import math

from pixelkit.contorno import contorna

N = 16
TAU = 2 * math.pi


def vazio(w=8, h=8):
    return [[None] * w for _ in range(h)]


def put(g, x, y, cor):
    if 0 <= y < len(g) and 0 <= x < len(g[0]):
        g[y][x] = cor


def get(g, x, y):
    if 0 <= y < len(g) and 0 <= x < len(g[0]):
        return g[y][x]
    return None


def contorno(g, cor, sem_baixo=False, sem_cima=False):
    if sem_cima:
        g.reverse()
        contorna(g, cor, sem_baixo=True)
        g.reverse()
        return g
    return contorna(g, cor, sem_baixo=sem_baixo)


def rd(v):
    """Arredonda para o pixel (meio para cima, igual nos dois sentidos)."""
    return int(math.floor(v + 0.5))


def degrau(s, limiares):
    """Deslocamento inteiro em degraus: conta quantos limiares |s| passou, com o sinal de s.
    Ex.: limiar 0.5 -> so a ponta anda 1 px; serve para varios pixels de um caule andarem em
    momentos diferentes (mais desenhos distintos com o mesmo balanco de 1 px)."""
    return (1 if s > 0 else -1) * (1 if abs(s) > limiares else 0)
