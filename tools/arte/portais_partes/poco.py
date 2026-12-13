"""8. portal_poco (fim do vento forte): arco escuro para o poco alto, cipos, poeira na luz."""
import math

from portais_partes.camada import Cam
from portais_partes.cores import FOLHA_CONT, NOITE, NOITE_L, PEDRA_ESC, PRETO, VERDE
from portais_partes.detalhes import aduelas, tijolos
from portais_partes.mascaras import arco, elipse
from portais_partes.medidas import N, TAU, onda
from portais_partes.quadro import put, vazio

# luz fraca caindo de cima: (y limite, cor), com 1 linha de pontilhado entre as faixas
FAIXAS = ((12, "5a6988"), (24, NOITE_L), (38, NOITE), (64, PRETO))
ESCURECE = {"5a6988": NOITE_L, NOITE_L: NOITE, NOITE: PRETO}
CLAREIA = {PRETO: NOITE, NOITE: NOITE_L, NOITE_L: "5a6988", "5a6988": "8b9bb4"}
POEIRA = ((28, 18, 0.0), (31, 26, 0.3), (29, 34, 0.6), (33, 40, 0.15), (30, 12, 0.8), (34, 22, 0.45))
CIPOS = [(20, 12, 20, 0.0), (23, 9, 11, 0.4), (41, 9, 16, 0.7), (44, 14, 24, 0.2), (36, 7, 7, 0.55),
         (11, 18, 14, 0.85), (52, 20, 12, 0.3)]
ENTULHO = ((13, 61, 3, 2), (18, 62, 2, 1.5), (49, 61, 3, 2.2), (54, 62, 2.5, 1.5))


def _arco_escuro(q):
    fora = arco(9, 54, 2, 63, 22)
    vao = arco(19, 44, 7, 63, 12)
    Cam(PRETO).add(fora, PEDRA_ESC).pinta(q)
    tijolos(q, fora - vao, ox=9, oy=2, bw=7, bh=5, cores=PEDRA_ESC, rejunte=NOITE, sombra_x=48)
    anel = arco(16, 47, 4, 63, 15) - vao
    anel = {(x, y) for (x, y) in anel if y < 22}
    aduelas(q, anel, 31.5, 19, n=9, cores=PEDRA_ESC, rejunte=NOITE)
    return vao


def _cor_da_faixa(x, y):
    for i, (ylim, cor) in enumerate(FAIXAS):
        if y >= ylim:
            continue
        if y == ylim - 1 and i + 1 < len(FAIXAS) and x % 2:
            return FAIXAS[i + 1][1]
        return cor
    return FAIXAS[-1][1]


def _linha_do_facho(q, vao, y):
    x0 = 24 + (y - 7) // 7
    larg = 6 + (y - 7) // 6
    for x in range(x0, x0 + larg):
        if (x, y) not in vao:
            continue
        borda = x in (x0, x0 + larg - 1)
        cor = q[y][x]
        if not borda or (x + y) % 2:
            cor = CLAREIA.get(cor, cor) if y < 36 or (x + y) % 2 else cor
        put(q, x, y, cor)


def _fundo_do_poco(q, vao, t):
    """Escuro embaixo, pedras la no fundo, facho de luz inclinado e poeirinha flutuando."""
    for (x, y) in vao:
        put(q, x, y, _cor_da_faixa(x, y))
    for (x, y) in vao:                             # pedras do poco la no fundo
        if 8 <= y < 38 and (y % 5 == 0 or (x + (y // 5) * 4) % 8 == 0):
            put(q, x, y, ESCURECE.get(q[y][x], q[y][x]))
    for y in range(7, 44):                         # facho de luz inclinado, largo e fraco
        _linha_do_facho(q, vao, y)
    for (x0, y0, fs) in POEIRA:
        x = x0 + round(1.2 * math.cos(TAU * (t + fs)))
        y = y0 + round(2.5 * math.sin(TAU * (t + fs)))
        brilha = onda(t, fs, 2) > -0.5
        if (x, y) in vao:
            put(q, x, y, "c0cbdc" if brilha else "8b9bb4")


def _cipo(q, t, x0, y0, n, fs):
    """Cipo descendo pela boca do poco (balanca), com folhinhas alternando de lado."""
    fio, folhas = set(), set()
    for i in range(n):
        dx = round(onda(t, fs) * 1.3 * (i / n) ** 1.4)
        fio.add((x0 + dx, y0 + i))
        if i % 4 != 2:
            continue
        lado = 1 if (i // 4) % 2 else -1
        folhas.add((x0 + dx + lado, y0 + i))
        folhas.add((x0 + dx + lado, y0 + i - 1))
    Cam(FOLHA_CONT).add(fio, "3e8948").add(folhas, VERDE, 1).pinta(q)


def portal_poco(f):
    t = f / N
    q = vazio()
    vao = _arco_escuro(q)
    _fundo_do_poco(q, vao, t)
    for (x0, y0, n, fs) in CIPOS:
        _cipo(q, t, x0, y0, n, fs)
    pedras = Cam(PRETO)                            # entulho no pe
    for (cx, cy, rx, ry) in ENTULHO:
        pedras.add(elipse(cx, cy, rx, ry), PEDRA_ESC, cx)
    pedras.pinta(q)
    for x in range(19, 45):
        put(q, x, 63, NOITE if x % 5 else NOITE_L)
    return q
