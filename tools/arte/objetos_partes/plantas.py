"""Vegetacao animada dos objetos: moita de juncos."""
import math

from estilo import Desenho
from objetos_partes.cores import (E_CONT, E_MAD, E_MAD_L, E_OURO_L, E_VERDE, E_VERDE_ESC,
                                  E_VERDE_L, E_VERM, E_VERM_L)
from objetos_partes.desenho_16 import ponto, x2


JUNCO_FOLHAS = [(2, 17), (6, 25), (11, 18)]   # (x da base, altura)
JUNCO_COM_TABOA = (1, 2)                      # indices das folhas que levam taboa
JUNCO_ALTURA = 28


def junco(q):
    """Moita de 3 folhas de 2 px (luz a esquerda) que balancam juntas (mesma fase) a partir da
    base, o deslocamento crescendo com a altura; 2 taboas presas nas folhas do meio e da direita.
    Bases espacadas (2, 6, 11) e a folha da esquerda mais baixa que a taboa do meio: em nenhum
    quadro uma taboa encosta numa folha vizinha (o contorno dela fica inteiro)."""
    d = Desenho(16, JUNCO_ALTURA)
    s = math.sin(2 * math.pi * q / 16.0)
    for i, (x, h) in enumerate(JUNCO_FOLHAS):
        topo = JUNCO_ALTURA - h

        def ond(y):
            t = (27 - y) / float(h)
            return int(round(s * 2.0 * t ** 1.5))
        _folha_do_junco(d, x, topo, ond)
        if i in JUNCO_COM_TABOA:
            _taboa(d, x + ond(topo + 2) - 1, topo + 1)
    return x2(d.cv)


def _folha_do_junco(d, x, topo, ond):
    for y in range(topo, JUNCO_ALTURA):
        o = ond(y)
        ponto(d, x + o, y, E_VERDE_L)
        ponto(d, x + 1 + o, y, E_VERDE)
    ponto(d, x + 1 + ond(topo), topo, E_VERDE_ESC)  # ponta fina


def _taboa(d, tx, ty):
    # contorno so nas laterais, desenhado direto (sem contorno de silhueta): o miolo
    # 2x6 fica inteiro em todos os quadros, mesmo quando a folha de baixo se desloca
    d.rect(tx, ty, 4, 6, E_CONT, "taboa")
    d.rect(tx + 1, ty, 2, 6, E_MAD, "taboa")
    d.rect(tx + 1, ty + 1, 1, 2, E_MAD_L)
