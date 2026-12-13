"""vento.png: linha 0 risco horizontal (aponta para a direita), linha 1 vertical (para cima). O
risco nasce, enrola uma espiral e se desfaz."""
import math
from itertools import product

from revisao_06_mecanismos_partes.cores import BRANCO, N, P_L, P_M
from revisao_06_mecanismos_partes.grade import put, vazio


def _caminho_vento():
    """Pontos do risco (px de 12x12): reta da esquerda e espiral enrolando para cima no fim."""
    pts = []
    for i in range(0, 50):
        pts.append((0.5 + i * 0.12, 7.0))           # reta: x 0.5..6.4
    cx, cy, r0 = 7.6, 4.6, 2.6
    for i in range(0, 120):
        a = math.pi / 2 - i * 0.05                  # comeca embaixo do centro, gira anti-horario
        r = r0 * (1 - i / 170.0)
        pts.append((cx + r * math.cos(a) * 1.25, cy + r * math.sin(a)))
    # rasteriza sem repetir
    ras = []
    for (x, y) in pts:
        p = (int(round(x)), int(round(y)))
        if p not in ras:
            ras.append(p)
    return ras


def vento_h():
    cam = _caminho_vento()
    return [_vento_quadro(cam, q) for q in range(N)]


def _cor_do_risco(t, q):
    if q >= 13:
        return P_M if t < 0.6 else P_L
    return P_M if t < 0.35 else (P_L if t < 0.8 else BRANCO)


def _vento_quadro(cam, q):
    total = len(cam)
    cabeca = min(total, int(round((q + 1) * total / 9.0)))
    cauda = max(0, int(round((q - 6) * total / 9.5)))
    g = vazio(12, 12)
    seg = cam[cauda:cabeca]
    n = len(seg)
    for i, (x, y) in enumerate(seg):
        if q >= 11 and (i + q) % 3 == 0:    # se desfazendo em tracos
            continue
        put(g, x, y, _cor_do_risco(i / max(1, n - 1), q))
    if q == 0:
        put(g, 0, 7, P_M)
        put(g, 1, 7, P_L)
    return g


def vento_v(hs):
    """O mesmo risco girado: a direita vira para cima (x, y) -> (y, 11 - x)."""
    return [_gira_quadro(h) for h in hs]


def _gira_quadro(h):
    g = vazio(12, 12)
    for y, x in product(range(12), range(12)):
        if h[y][x] is not None:
            put(g, y, 11 - x, h[y][x])
    return g
