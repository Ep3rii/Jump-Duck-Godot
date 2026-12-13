"""Derrota do gaviao chefe: rodopio com olhos em X e penas soltando."""
import math

from chefes_partes.desenho import remendo, vazio
from chefes_partes.gaviao_cores import G_CORPO, G_LADO, G_LUZ
from chefes_partes.gaviao_pose import gaviao_pose
from pixelkit.canvas import Canvas
from revisao_05_chefes_partes.cores import C_BICHO
from revisao_05_chefes_partes.grade import pixels

GL = G_LADO
LADO_DO_RODOPIO = 64


def _recorta_no_meio(big):
    """Recorta GLxGL com o desenho centrado."""
    xs = [x for y in range(big.h) for x in range(big.w) if big.px[y][x] is not None]
    ys = [y for y in range(big.h) for x in range(big.w) if big.px[y][x] is not None]
    assert max(xs) - min(xs) < GL and max(ys) - min(ys) < GL, "rodopio maior que o quadro"
    ox = max(0, min(big.w - GL, (min(xs) + max(xs) + 1) // 2 - GL // 2))
    oy = max(0, min(big.h - GL, (min(ys) + max(ys) + 1) // 2 - GL // 2))
    cv = Canvas(GL, GL)
    for y, x in pixels(cv):
        cv.px[y][x] = big.px[y + oy][x + ox]
        cv.part[y][x] = big.part[y + oy][x + ox]
    return cv


def _cabe(cv, pts):
    return all(cv.inside(px, py) and cv.inside(px + 1, py + 1) and cv.inside(px - 1, py - 1)
               for px, py in pts) and all(vazio(cv, px, py) for px, py in pts)


def _penas_soltas(cv, i):
    """Penas: 3 px marrons com a ponta clara, se afastando do centro."""
    for n in range(4):
        an = n * math.pi / 2 + i * 0.25
        r = 12 + (i * 1.2 + n * 3) % 10
        x = int(round(24 + r * math.cos(an)))
        y = int(round(24 + r * math.sin(an)))
        pts = {(x, y): G_CORPO, (x + 1, y): G_CORPO, (x + 2, y): G_LUZ} if n % 2 == 0 else \
            {(x, y): G_CORPO, (x, y + 1): G_CORPO, (x, y + 2): G_LUZ}
        if _cabe(cv, pts):
            remendo(cv, pts, C_BICHO, por_cima=False)


def g_derrota(i, nivel):
    """O corpo gira uma volta inteira em 16 quadros, asas moles, olhos em X, bico aberto e penas
    soltas se afastando. Desenhado num quadro maior (64x64, sem cortar nada no giro) e recortado
    em 48x48 com o desenho centrado: o rodopio nunca perde a cauda nem a cabeca na borda."""
    big = gaviao_pose(nivel, 8 + 6 * math.sin(2 * math.pi * i / 16.0), k_asa=0.8,
                      k_longe=0.7, patas="recolhidas", rot=i * 22.5, giro=(8, 6),
                      tonto=True, bico_aberto=True, lado=LADO_DO_RODOPIO)
    cv = _recorta_no_meio(big)
    _penas_soltas(cv, i)
    return cv
