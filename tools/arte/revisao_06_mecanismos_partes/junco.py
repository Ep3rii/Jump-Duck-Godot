"""junco.png: 3 hastes com fase de vento propria, 2 com taboa."""
import math

from revisao_06_mecanismos_partes.cores import CONT, FOLHA_C, N, TABOA, TABOA_L, VERDE, VERDE_L
from revisao_06_mecanismos_partes.grade import camada, vazio

JUNCO_HASTES = [  # (x da base, altura, fase, amplitude, taboa?)
    (3, 17, 0.0, 2.0, False),
    (7, 25, 0.37, 2.4, True),
    (11, 19, 0.71, 1.8, True),
]


def junco():
    qs = []
    for q in range(N):
        g = vazio(16, 28)
        for (bx, h, fase, amp, tab) in JUNCO_HASTES:
            _haste(g, q, bx, h, fase, amp, tab)
        qs.append(g)
    return qs


def _ondula(y, h, s, s2, amp):
    t = (27 - y) / float(h)
    return int(round((s * amp + s2 * 0.6) * t ** 1.6))


def _haste(g, q, bx, h, fase, amp, tab):
    s = math.sin(2 * math.pi * (q / N + fase))
    s2 = math.sin(4 * math.pi * (q / N + fase) + 0.8)   # tremida curta do vento
    topo = 28 - h
    haste = {}
    for y in range(topo + 1, 28):
        o = _ondula(y, h, s, s2, amp)
        haste[(bx + o, y)] = VERDE_L
        haste[(bx + 1 + o, y)] = VERDE
    haste[(bx + _ondula(topo, h, s, s2, amp) + (1 if s > 0.3 else 0), topo)] = VERDE   # ponta fina
    camada(g, haste, FOLHA_C, sem_baixo=True)
    if tab:
        yt = topo + 3
        _taboa(g, bx + _ondula(yt + 2, h, s, s2, amp), yt)


def _taboa(g, tx, yt):
    tb = {}
    for y in range(yt, yt + 6):
        tb[(tx, y)] = TABOA
        tb[(tx + 1, y)] = TABOA
    tb[(tx, yt)] = TABOA_L
    tb[(tx, yt + 1)] = TABOA_L
    camada(g, tb, CONT)
