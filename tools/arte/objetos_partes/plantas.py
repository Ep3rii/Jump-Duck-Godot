"""Vegetacao animada dos objetos: cipo que repete na vertical e moita de juncos."""
import math

from estilo import Desenho
from objetos_partes.cores import (E_CONT, E_MAD, E_MAD_L, E_OURO_L, E_VERDE, E_VERDE_ESC,
                                  E_VERDE_L, E_VERM, E_VERM_L)
from objetos_partes.desenho_16 import ponto, x2


def cipo(q):
    """Trecho de cipo de 16x16 que repete na vertical: caule de 2 px (luz a esquerda) com
    contorno so a direita, 2 folhas e 1 flor presas no caule por um peciolo de 1 px (a ponta das
    folhas balanca 1 px)."""
    d = Desenho(16, 16)
    for y in range(16):
        x = 7 if (y // 4) % 2 == 0 else 8
        ponto(d, x, y, E_VERDE_L)
        ponto(d, x + 1, y, E_VERDE)
        ponto(d, x + 2, y, E_VERDE_ESC)
    dy = int(round(math.sin(2 * math.pi * q / 16.0)))
    # folha da esquerda (linhas 2-3), presa no caule em x=7
    d.rect(4, 2, 3, 1, E_VERDE_L)
    d.rect(4, 3, 3, 1, E_VERDE)
    d.rect(4, 4, 3, 1, E_VERDE_ESC)
    d.rect(3, 2 + dy, 1, 2, E_VERDE)        # ponta que balanca
    ponto(d, 3, 1 + dy, E_VERDE_L)
    # folha da direita (linhas 10-11), presa no caule em x=11 (contorno do caule)
    d.rect(11, 10, 3, 1, E_VERDE_L)
    d.rect(11, 11, 3, 1, E_VERDE)
    d.rect(11, 12, 3, 1, E_VERDE_ESC)
    d.rect(14, 10 - dy, 1, 2, E_VERDE)
    ponto(d, 14, 9 - dy, E_VERDE_L)
    ponto(d, 10, 11, E_VERDE)               # peciolo: prende a folha no caule
    # flor 3x3 encostada no caule, a esquerda
    ponto(d, 5, 6, E_VERM_L)
    d.rect(4, 7, 3, 1, E_VERM_L)
    ponto(d, 5, 8, E_VERM)
    ponto(d, 5, 7, E_OURO_L)
    ponto(d, 7, 7, E_VERDE)                 # peciolo: prende a flor no caule (x=8 nessas linhas)
    return x2(d.cv)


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
