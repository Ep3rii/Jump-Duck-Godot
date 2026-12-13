"""Jacare 32x14 de lado (mesma silhueta e pivo do jacare do inimigos.py): cauda em onda que corre
da base para a ponta, quatro pernas remando, maxila que sobe 'nivel' px na ponta."""
import math

from estilo import Desenho
from revisao_02_inimigos_partes.cores import CREME, J_COR, J_ESC, J_LONGE, VERMELHO
from revisao_02_inimigos_partes.jacare_rosto import (dentes, luz_das_costas, mandibula_aberta,
                                                   pinta_olho, sobe)

J_W, J_H = 32, 14
J_PERNAS = ((8, "perna"), (12, "perna_longe"), (16, "perna"), (20, "perna_longe"))
J_ABRE_MAX = 5


def _cauda_e_corpo(d, fase, cauda_ergue):
    tops = {}
    for x in range(0, 10):
        alt = 3 if x < 3 else (4 if x < 6 else 5)
        onda = math.sin(fase - x * 0.62) * (1.25 - x * 0.1)
        off = int(round(onda - cauda_ergue * (10 - x) / 10.0 * 2.0))
        top = 10 - alt + off
        tops[x] = top
        d.rect(x, top, 1, alt, J_COR, "corpo")
    d.rect(9, 5, 13, 5, J_COR, "corpo")
    for x in (10, 14, 18):
        d.rect(x, 4, 2, 1, J_COR, "corpo")
    d.rect(5, tops[5] - 1, 2, 1, J_COR, "corpo")
    d.rect(20, 8, 11, 2, J_COR, "corpo")


def _maxila(d, nivel, aberta):
    for x in range(20, 32 if not aberta else 31):
        top = (5 if (x <= 28 or aberta) else 6) - sobe(x, nivel)
        fundo = 8 - sobe(x, nivel)
        d.rect(x, top, 1, fundo - top, J_COR, "maxila")
        if not sobe(x, nivel):
            continue
        d.rect(x, 7, 1, 1, J_COR, "corpo")
        if fundo < 7 and x <= 30:
            d.rect(x, fundo, 1, 7 - fundo, VERMELHO, "boca")


def _pernas(d, pernas):
    """lev: 0 = pe embaixo, 1 = remando (sobe 1), -1 = esticada para tras (pe 1 px atras),
    2 = pe 1 px a frente."""
    ps = pernas if pernas is not None else [0, 0, 0, 0]
    for (x, parte), lev in zip(J_PERNAS, ps):
        h = 3 if lev == 1 else 4
        xx = x - 1 if lev == -1 else (x + 1 if lev == 2 else x)
        d.rect(x, 9, 3, 2, J_COR if parte == "perna" else J_LONGE, parte)
        d.rect(xx, 11, 3, h - 2, J_COR if parte == "perna" else J_LONGE, parte)


def jacare_q(fase=0.0, nivel=0.0, pisca=0, cauda_ergue=0.0, pernas=None, olho="normal"):
    d = Desenho(J_W, J_H)
    _cauda_e_corpo(d, fase, cauda_ergue)
    aberta = sobe(29, nivel) > 0
    _maxila(d, nivel, aberta)
    ex, ey = 21, 2 - sobe(23, nivel)
    d.rect(ex, ey, 5, 4, J_COR, "maxila")
    d.apaga([(ex, ey), (ex + 4, ey)])
    d.rect(9, 8, 21, 1, CREME, None, so=["corpo"])
    _pernas(d, pernas)
    d.contorno({"corpo": J_ESC, "maxila": J_ESC, "perna": J_ESC, "perna_longe": J_ESC, "boca": J_ESC},
               juntas=[("maxila", "corpo"), ("perna", "corpo"), ("perna_longe", "corpo"),
                       ("maxila", "boca"), ("corpo", "boca")])
    cv = d.cv
    if aberta:
        mandibula_aberta(cv, nivel)
    luz_das_costas(cv)
    pinta_olho(cv, ex, ey, olho, pisca)
    dentes(cv, nivel, aberta)
    return cv
