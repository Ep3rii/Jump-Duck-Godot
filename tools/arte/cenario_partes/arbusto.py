"""Arbusto do cenario (na frente do morro de perto) e o retoque dele em 16x16."""
from cenario_partes.cores import ARB, ARB_CONTORNO, ARB_LUZ, ARB_SOMBRA
from cenario_partes.retoque16 import amplia2, brilho_solto, em16, ilhas
from estilo import Desenho


def _meia_lua(cv, pontos):
    for x, y in pontos:
        if cv.part[y][x] == "copa" and cv.px[y][x] == ARB:
            cv.px[y][x] = ARB_SOMBRA


def arbusto():
    d = Desenho(96, 56)
    for cx, cy, rx, ry in [(26, 34, 24, 20), (70, 34, 24, 20), (48, 26, 30, 24)]:
        d.elipse(cx, cy, rx, ry, ARB, "copa")
    d.rect(6, 38, 84, 18, ARB, "copa")
    d.sombra("copa", ARB_SOMBRA, dx=7, dy=8)
    d.luz("copa", ARB_LUZ, dx=5, dy=5)
    cv = d.cv
    # meias-luas dos tufos com 2 px de grosso na grade de 32 (inteiras depois da reducao)
    for cx, cy, rx, ry in [(30, 34, 12, 10), (66, 30, 13, 10)]:
        fora = set(cv.mask_ellipse(cx, cy, rx, ry))
        dentro = set(cv.mask_ellipse(cx - 6, cy - 6, rx, ry))
        _meia_lua(cv, fora - dentro)
    for fx, fy in [(20, 22), (50, 12), (58, 24), (64, 42)]:
        d.flor(fx, fy)
    d.contorno({"copa": ARB_CONTORNO})
    return d


def arbusto16():
    """Arbusto em 16x16 sem cacos de sombra soltos no verde (nem de verde solto na sombra)."""
    cv, _ = em16(arbusto().cv)
    flor = [c for c in (cv.get(x, y) for y in range(cv.h) for x in range(cv.w))
            if c is not None and c[:3] not in (ARB[:3], ARB_SOMBRA[:3], ARB_LUZ[:3], ARB_CONTORNO[:3])]
    ilhas(cv, ARB_SOMBRA, 3, [ARB, ARB_LUZ] + flor, ARB)
    ilhas(cv, ARB_LUZ, 3, [ARB] + flor, ARB)
    ilhas(cv, ARB, 3, [ARB_LUZ], ARB_LUZ)
    brilho_solto(cv, ARB_LUZ, ARB_SOMBRA, ARB_CONTORNO)
    return amplia2(cv)
