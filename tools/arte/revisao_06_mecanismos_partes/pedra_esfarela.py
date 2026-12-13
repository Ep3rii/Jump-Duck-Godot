"""pedra_cai.png linha 1: o bloco se desfazendo em lascas (tocada ao contrario na volta)."""
from itertools import product

from revisao_06_mecanismos_partes.cores import N, P_L, P_M, P_S, PEDRA_C
from revisao_06_mecanismos_partes.grade import camada, vazio
from revisao_06_mecanismos_partes.pedra_racha import RACHA, pedra_base

LASCA_VEL = {   # (vx, vy) de cada lasca em px por quadro
    (0, 0): (-0.30, -0.30), (0, 1): (-0.12, 0.10),
    (1, 0): (0.30, -0.30), (1, 1): (0.12, 0.05),
    (2, 0): (0.10, -0.10), (2, 1): (0.05, 0.20),
}
# quadro em que cada lasca some (as menores primeiro); as 2 ultimas chegam ao quadro 15
LASCA_SOME = {(2, 0): 10, (0, 0): 11, (1, 0): 13, (2, 1): 14, (0, 1): 16, (1, 1): 16}
# lasquinhas 2x2 que voam do meio da rachadura: (quadro de nascer, x0, y0, vx, vy)
# as 2 lascas de baixo no fim (quadros 11-15): (x0, largura, altura) do miolo, base em y=14
PEDRINHAS = {(0, 1): [(2, 4, 3), (2, 3, 3), (1, 3, 2), (1, 2, 2), None],
             (1, 1): [(9, 5, 3), (10, 4, 3), (11, 4, 2), (11, 3, 2), (12, 2, 2)]}
LASQUINHAS = [(1, 8, 5, -0.9, -0.6), (2, 9, 8, 0.9, -0.5), (4, 7, 9, -0.7, -0.2),
              (6, 10, 4, 0.8, -0.7)]


def _regiao(x, y):
    """Divide o miolo da pedra pela rachadura em 3 lascas grandes e cada uma em 2 (pela junta)."""
    # linha da rachadura principal: x ~ 11.5 - 0.55*y
    lim = 11.5 - 0.55 * y
    if x < lim:
        base = 0
    elif y < 0.9 * (x - 4):
        base = 1
    else:
        base = 2
    sub = 0 if y <= 7 else 1
    return base, sub


def _bloco_cheio(pts, x, y):
    """Pixels dos blocos 2x2 cheios que contem (x, y), na ordem dos 4 cantos possiveis."""
    achados = []
    for ax, ay in product((x - 1, x), (y - 1, y)):
        bl = [(ax, ay), (ax + 1, ay), (ax, ay + 1), (ax + 1, ay + 1)]
        if all(q in pts for q in bl):
            achados += bl
    return achados


def _abre_2x2(pts):
    """Fica so com os pixels que pertencem a algum bloco 2x2 cheio (sem rabiscos de 1 px)."""
    ok = set()
    for (x, y) in pts:
        ok.update(_bloco_cheio(pts, x, y))
    return ok


def _pinta_lasca(pts):
    """Sombreado de pedra solta: luz em cima/esquerda, sombra embaixo/direita, miolo cinza."""
    out = {}
    for (x, y) in pts:
        cor = P_M
        if (x + 1, y) not in pts or (x, y + 1) not in pts:
            cor = P_S
        if (x - 1, y) not in pts or (x, y - 1) not in pts:
            cor = P_L if (x, y - 1) not in pts else P_M
        out[(x, y)] = cor
    if len(pts) >= 9:   # um furinho de textura no meio das lascas grandes
        xs = sorted(pts)
        meio = xs[len(xs) // 2]
        if all((meio[0] + dx, meio[1] + dy) in pts for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            out[meio] = P_S
    return out


def _pecas_da_pedra():
    miolo = {p: cor for p, cor in pedra_base().items() if 0 < p[0] < 15 and 0 < p[1] < 15}
    rach = set(RACHA)
    pecas = {}
    for (x, y), cor in miolo.items():
        if (x, y) in rach:
            continue
        b, s = _regiao(x, y)
        pecas.setdefault((b, s), {})[(x, y)] = cor
    return pecas


def pedra_esfarela():
    pecas = _pecas_da_pedra()
    return [_esfarela_quadro(pecas, q) for q in range(N)]


def _esfarela_quadro(pecas, q):
    g = vazio(16, 16)
    for chave in sorted(pecas, key=lambda kk: (kk[1], kk[0])):
        if q >= LASCA_SOME[chave]:
            continue
        pts = _lasca_no_quadro(set(pecas[chave]), chave, q)
        if not pts:
            continue
        camada(g, _pinta_lasca(pts), PEDRA_C)
    _lasquinhas(g, q)
    return g


def _encolhe(pts, q):
    """A lasca encolhe pela caixa (perde a borda de fora)."""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
    hx = max(1.5, (max(xs) - min(xs) + 1) / 2.0 - 0.5 * q)
    hy = max(1.5, (max(ys) - min(ys) + 1) / 2.0 - 0.5 * q)
    return {p for p in pts if abs(p[0] + 0.5 - (cx + 0.5)) <= hx and abs(p[1] + 0.5 - (cy + 0.5)) <= hy}


def _deslocamento(chave, q):
    vx, vy = LASCA_VEL[chave]
    k = float(q)
    dx = int(round(vx * k * 1.3))
    dy = int(round(vy * k * 1.3 + 0.03 * k * k))
    if q >= 1 and dx == 0:
        dx = 1 if vx > 0 else -1
    if q >= 1 and dy == 0 and vy < 0:
        dy = -1
    return dx, dy


def _lasca_no_quadro(pts, chave, q):
    """Pixels da lasca neste quadro (vazio = sumiu), ja so com blocos 2x2."""
    pts = _encolhe(pts, q)
    dx, dy = _deslocamento(chave, q)
    # a borda que passa do lado ou do topo se esfarela (some); embaixo a lasca assenta
    maxy = max(p[1] for p in pts)
    dy = min(dy, 14 - maxy)
    pts = {(x + dx, y + dy) for (x, y) in pts if 1 <= x + dx <= 14 and y + dy >= 1}
    if q >= 11 and chave in PEDRINHAS:   # assentadas no chao, se gastam ate 2x2
        caixa = PEDRINHAS[chave][q - 11]
        if caixa is None:
            return set()
        bx, bw, bh = caixa
        pts = {(x, y) for x in range(bx, bx + bw) for y in range(15 - bh, 15)}
    return _abre_2x2(pts)


def _lasquinhas(g, q):
    for (q0, x0, y0, vx, vy) in LASQUINHAS:
        t = q - q0
        if t < 0 or t > 7:
            continue
        x = int(round(x0 + vx * t * 1.2))
        y = int(round(y0 + vy * t * 1.2 + 0.12 * t * t))
        if not (1 <= x <= 13 and 1 <= y <= 13):
            continue
        camada(g, {(x, y): P_L, (x + 1, y): P_M, (x, y + 1): P_M, (x + 1, y + 1): P_S}, PEDRA_C)
