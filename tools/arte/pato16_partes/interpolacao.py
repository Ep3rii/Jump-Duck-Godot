"""Quadros intermediarios: os mesmos numeros das poses aprovadas (posicao e altura de cada pe,
subida do corpo, pose da asa) interpolados na grade de 32 em passos pares (1 px em 16)."""
import math


def arred(v):
    """Arredonda para PAR: na grade de 32, passo par = 1 pixel inteiro em 16 (o desenho so se
    move, sem mudar de forma de um quadro para o outro)."""
    return 2 * int(math.floor(v / 2.0 + 0.5))


def mistura(a, b, t):
    if isinstance(a, tuple):
        return tuple(mistura(x, y, t) for x, y in zip(a, b))
    return arred(a + (b - a) * t)


def _passo(ca, cb, f, em_pose):
    if isinstance(ca[-1], str) or ca[-1] is None:  # (pernas, balanco, asa): a asa nao interpola
        cp = ca if f < 0.5 else cb
        pernas = mistura(cp[0], cp[0], 0) if em_pose else mistura(ca[0], cb[0], f)
        return (pernas, mistura(ca[1], cb[1], f), cp[2])
    return mistura(ca, cb, f)


def interpola(chaves, n, laco, em_pose=False):
    """n passos ao longo das chaves (cada chave = (pernas, balanco, asa) ou 5 numeros).
    Em laco volta da ultima para a primeira; sem laco vai da primeira ate a ultima.
    em_pose: as pernas nao interpolam; trocam de pose junto com a asa (batida regular)."""
    out = []
    k = len(chaves)
    for i in range(n):
        t = i * k / n if laco else i * (k - 1) / (n - 1)
        a = int(t) % k
        b = (a + 1) % k if laco else min(a + 1, k - 1)
        f = t - int(t)
        out.append(_passo(chaves[a], chaves[b], f, em_pose))
    return out
