"""Na agua: mergulhando (deitado, pernada atras) e nadando / boiando (corte na linha d'agua)."""
from revisao_01_pato_partes.boneco import pato
from revisao_01_pato_partes.cores import A, B, E, F, G, N, S
from revisao_01_pato_partes.grade16 import contorna, dentro, nova_grade, poe, vizinhos_vazios
from revisao_01_pato_partes.pose import P
from revisao_01_pato_partes.rosto import bico, olho


def mergulhando():
    return [_mergulho(i) for i in range(N)]


# mergulhado: deitado na horizontal, cabeca erguida a frente, pes batendo atras (pernada).
# Pecas: cabeca 4x4, corpo comprido, cauda em ponta; a asa e so a dobra (#c0cbdc) remando nas
# costas; cada pe passa por 4 posicoes, o de tras defasado 2 (pernada continua).
MERG_PES = [
    ((0, 0), (-1, 0), (-2, 0)),            # esticado para tras
    ((0, 0), (-1, 1), (-2, 1)),            # descendo
    ((0, 0), (0, 1), (-1, 2), (0, 2)),     # embaixo (empurrao)
    ((0, 0), (1, 0), (1, 1)),              # recolhido para a frente
]
MERG_ASA = [
    {4: (4, "GGGGG")},
    {3: (5, "GGG"), 4: (4, "G")},
    {2: (5, "BB"), 3: (4, "GGGG")},
    {3: (4, "GG"), 4: (6, "GGG")},
    {5: (4, "GGGG"), 6: (3, "G")},
    {4: (3, "G"), 5: (4, "GGGG")},
    {4: (4, "GGGG"), 5: (8, "G")},
    {4: (3, "GGGGG")},
]


# ondulacao do corpo, puxada da cabeca e cauda erguida, quadro a quadro
MERG_ONDA = [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0]
MERG_CABECA = [0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0]
MERG_CAUDA_ALTA = [1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1]


def _corpo_mergulhado(g, y0, hy, cauda_alta):
    for y, (x0, x1) in ((3, (3, 9)), (4, (1, 12)), (5, (1, 12)), (6, (1, 11)), (7, (2, 10))):
        for x in range(x0, x1 + 1):
            poe(g, x, y0 + y, B)
    if cauda_alta:   # cauda em ponta (sobe e desce a cada 4 quadros)
        poe(g, 1, y0 + 3, B)
    for y in range(hy, hy + 4):     # cabeca
        for x in range(10, 14):
            poe(g, x, y, B)
    for y in range(hy + 4, y0 + 4):  # pescoco
        for x in range(10, 13):
            poe(g, x, y, B)
    # sombras: barriga e debaixo do queixo
    for x in range(3, 9):
        poe(g, x, y0 + 7, G)
    poe(g, 11, y0 + 4, G)


def _asa_remando(g, i, y0):
    """Asa remando (8 posicoes: uma por quadro, duas remadas por laco)."""
    for ry, (x0, s) in MERG_ASA[i % 8].items():
        for k, ch in enumerate(s):
            _pixel_da_remada(g, x0 + k, y0 + ry, ch)


def _pixel_da_remada(g, x, y, ch):
    if ch == "G" and g[y][x] is not None:
        g[y][x] = G
        return
    poe(g, x, y, B if ch == "B" else G)


def _mergulho(i):
    g = nova_grade()
    y0 = 4 + MERG_ONDA[i]          # corpo ondulando 1 px
    hy = y0 + 1 - MERG_CABECA[i]   # cabeca puxa para cima
    cauda_alta = MERG_CAUDA_ALTA[i]
    _corpo_mergulhado(g, y0, hy, cauda_alta)
    _asa_remando(g, i, y0)
    # pes (de tras primeiro)
    f1 = (i // 2) % 4
    f2 = (f1 + 2) % 4
    for cor, fase, hip in ((F, f2, 3), (E, f1, 6)):
        for dx, dy in MERG_PES[fase]:
            poe(g, hip + dx, y0 + 8 + dy, cor)
    contorna(g, A)
    if not cauda_alta:
        g[y0 + 3][0] = A  # cauda baixa: so a ponta do contorno
    bico(g, 14, hy - 3, "f" if i % 8 != 5 else "m")
    olho(g, 12, hy + 1, "o" if i != 12 else "p")
    return g


def nadando():
    return [_boia(i, nadando=True) for i in range(N)]


def boiando():
    return [_boia(i, nadando=False) for i in range(N)]


AGUA_Y = 10  # primeira linha debaixo d'agua
# pes remando debaixo d'agua: 4 posicoes (pixels a partir do quadril)
PES_BOIA = [((0, 0), (0, 1), (1, 1), (2, 1)), ((0, 0), (-1, 1), (-2, 1), (-3, 2)),
            ((0, 0), (-1, 1), (-2, 2), (-2, 3)), ((0, 0), (0, 1), (1, 2), (2, 2))]


def _pose_nadando(i):
    # fases defasadas de verdade em 16 passos: o corpo ondula 1 px num periodo de 16 (no alto
    # nos quadros 0-7, embaixo nos 8-15), a cabeca acompanha 2 quadros atrasada, os pes remam
    # em 4 posicoes (2 quadros cada, periodo 8) e a asa rema em 4 posicoes fora de fase com
    # os pes (periodo 4); a cauda sacode num periodo de 8 defasado. O quadro i+8 tem sempre
    # o corpo em outra altura.
    bob = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1][i]
    hb = [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1][i]
    asa = ["f0", "f3", "f2", "f4"] * 4
    cau = ["c", "cc", "c", "n", "b", "b", "n", "c", "c", "n", "b", "c", "cc", "cc", "c", "n"]
    return P(by=bob, hy=hb - bob, asa=asa[i], cauda=cau[i], olho="o", pt=None, pf=None)


def _pose_boiando(i):
    bob = [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0][i]
    hb = [0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0][i]
    asa = ["f0", "f0", "f1", "f1", "f2", "f2", "f3", "f3", "f2", "f2", "f1", "f1", "f0", "f4", "f4", "f0"]
    cau = ["n", "n", "c", "c", "cc", "c", "n", "n", "b", "b", "n", "n", "c", "c", "n", "n"]
    olh = ["o"] * 16
    olh[10], olh[11] = "meio", "p"
    return P(by=bob, hy=max(0, hb - bob), asa=asa[i], cauda=cau[i], olho=olh[i], pt=None, pf=None)


def _corta_na_agua(g):
    """A linha AGUA_Y vira contorno (embaixo do corpo) e o resto some."""
    for y in range(AGUA_Y, S):
        for x in range(S):
            g[y][x] = None
    for x in range(S):
        if g[AGUA_Y - 1][x] in (B, G):
            g[AGUA_Y][x] = A


def _pes_na_agua(g, fases):
    pes = [(hx + dx, AGUA_Y + 1 + dy, cor) for cor, k, hx in ((F, fases[0], 4), (E, fases[1], 8))
           for dx, dy in PES_BOIA[k]]
    cheio = set()
    for x, y, cor in pes:
        if dentro(x, y):
            g[y][x] = cor
            cheio.add((x, y))
    # o contorno dos pes fica todo debaixo d'agua (abaixo da linha do corte)
    for x, y in cheio:
        for nx, ny in [(nx, ny) for nx, ny in vizinhos_vazios(g, x, y) if ny > AGUA_Y]:
            g[ny][nx] = A


def _ondinha_boiando(g, i):
    """Ondinha parada na linha d'agua, atras e na frente do corpo, afastando de 4 em 4 quadros."""
    xs = [x for x in range(S) if g[AGUA_Y][x] == A]
    if not xs:
        return
    rip = [0, 0, 1, 1][(i // 4) % 4]
    for x in (min(xs) - 1 - rip, max(xs) + 1 + rip):
        if 0 <= x < S and g[AGUA_Y][x] is None:
            g[AGUA_Y][x] = B


def _ondinha_nadando(g, i):
    """Esteira: respingos atras (quadros 0-1 de cada 4) e na frente (quadros 1-2)."""
    xs = [x for x in range(S) if g[AGUA_Y][x] == A]
    if not xs:
        return
    k = i % 4
    for x in (min(xs) - 1 - (k % 2), min(xs) - 2 - (k % 2)):
        if 0 <= x < S and g[AGUA_Y][x] is None and (k < 2):
            g[AGUA_Y][x] = B
    xb = max(xs) + 1
    if xb < S and k in (1, 2):
        g[AGUA_Y][xb] = B


def _boia(i, nadando):
    """Pato boiando: corpo ate a linha d'agua; embaixo dela so os pes remando."""
    g = pato(_pose_nadando(i) if nadando else _pose_boiando(i))
    _corta_na_agua(g)
    if nadando:
        _pes_na_agua(g, [(i // 2 + k) % 4 for k in (0, 2)])
        _ondinha_nadando(g, i)
    else:
        _pes_na_agua(g, [(i + k) % 4 for k in (0, 2)])
        _ondinha_boiando(g, i)
    return g
