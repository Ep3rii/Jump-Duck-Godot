"""Serra das montanhas ao longe: luz chapada, face direita na sombra e neve nos picos altos."""
from pixelkit.canvas import Canvas
from fundos_partes.cores import E
from fundos_partes.grade import L, degrau

SERRA = [(0, 90), (60, 150), (125, 95), (190, 230), (262, 120), (330, 170), (398, 110), (470, 250),
         (545, 125), (610, 190), (672, 100), (730, 140), (790, 105), (850, 220), (910, 115),
         (960, 170), (1024, 90)]
M_LUZ, M_SOMBRA = E["c0cbdc"], E["8b9bb4"]
NEVE, NEVE_SOMBRA = E["ffffff"], E["c0cbdc"]
M_BASE = 12  # faixa lisa no pe da serra (6 px): a sombra termina antes e emenda no preenchimento


def montanhas():
    H = 260
    cv = Canvas(L, H)
    topo = _topo_serra(H)
    for x, y in ((x, y) for x in range(L) for y in range(topo[x], H)):
        cv.px[y][x] = M_LUZ
    for i in range(1, len(SERRA) - 1, 2):
        _pico(cv, topo, H, i)
    return cv


def _topo_serra(H):
    topo = [0] * L
    for (x0, h0), (x1, h1) in zip(SERRA, SERRA[1:]):
        for x in range(x0, x1):
            topo[x] = H - degrau(h0 + (h1 - h0) * (x - x0) / (x1 - x0))
    return topo


def _pico(cv, topo, H, i):
    """Face direita do pico i no tom de sombra (um triangulo que desce ate o vale)."""
    (px, ph), (vx, vh) = SERRA[i], SERRA[i + 1]
    # a sombra para onde comeca a face clara do pico seguinte (a linha dela continua
    # descendo para a esquerda ate a base)
    nx, nh = SERRA[i + 2] if i + 2 < len(SERRA) else (SERRA[1][0] + L, SERRA[1][1])
    ex = vx - (nx - vx) * vh / float(max(1, nh - vh))
    crista = px + (vx - px) * 0.3
    fim = H - M_BASE
    for x, y in cv.mask_poly([(px, H - ph), (vx, H - vh), (max(ex, crista + 8), fim), (crista, fim)]):
        if 0 <= x < L and topo[x] <= y < fim:
            cv.px[y][x] = M_SOMBRA
    # um dente de sombra na face clara (relevo)
    (lx, lh) = SERRA[i - 1]
    mx = (lx + px) // 2
    for x, y in cv.mask_poly([(mx, topo[mx] + 14), (mx + 18, topo[mx] + 60), (mx + 4, topo[mx] + 60)]):
        if 0 <= x < L and topo[x] <= y < fim:
            cv.px[y][x] = M_SOMBRA
    if ph >= 165:
        _neve(cv, topo, H, px, ph)


def _neve(cv, topo, H, px, ph):
    """Neve nos picos altos, com a barra em ziguezague."""
    for x in range(px - 40, px + 40):
        if not 0 <= x < L:
            continue
        zig = abs((x % 16) - 8)
        lim = (H - ph) + 26 + zig + int(abs(x - px) * 0.15)
        for y in range(topo[x], min(lim, H)):
            cv.px[y][x] = NEVE if x <= px else NEVE_SOMBRA
