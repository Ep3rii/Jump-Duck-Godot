"""Raposa: 23x17 no jogo (46x34 na grade de 32), olhando para a direita, pes na ultima linha.
Corpo, cabeca e peito sao um mapa fixo (nada pisca entre quadros); so a cauda balanca e as
pernas andam. Pernas de perto em marrom (#733e39) e de longe em #3e2731, sempre com 1 px de
vao entre vizinhas; o quase-preto #181425 so no olho e no nariz."""
import math

from inimigos_partes.cores import E_BRANCO, E_ESC, E_LARANJA, E_LARANJA_S, E_MARROM, E_PRETO
from inimigos_partes.desenho_16 import amplia2, mapa
from pixelkit.canvas import Canvas

R_W, R_H = 46, 34
R_QUADROS = 16  # 16 quadros por animacao (exigencia: 15 ou mais)
R_LEG = {"o": E_MARROM, "O": E_LARANJA, "s": E_LARANJA_S, "w": E_BRANCO, "k": E_PRETO}
R_CORPO = [
    "...............o...o...",
    "..............oOo.oOo..",
    "..............oOOoOOo..",
    ".............oOOOOOOOo.",
    ".............oOOOOkOOo.",
    ".............oOOOOOOOoo",
    ".......ooooooOOOOOOOOOk",
    "......oOOOOOOOOOOwwwwo.",
    "......oOOOOOOOOOwwwoo..",
    "......oOOOOOOOOOwwwo...",
    "......osssssssssOwwo...",
    ".......ooooooooooooo...",
]  # linhas 1..12
R_CAUDA = [
    "..ooo.",
    ".oOOOo",
    "owOOOO",
    "owwOOO",
    "owwOOo",
    ".oooo.",
]  # linhas 6..11 (+ balanco)


def _perna_raposa(cv, x, dx, no_ar, meia, pata):
    """Perna de 2 px de largura que sai de baixo do corpo (linha 13) ate o chao (linha 16).
    dx (-1, 0, 1) leva a pata para tras/frente; no ar a pata sobe 1 px."""
    if no_ar:
        trechos = [(13, 0), (14, dx), (15, dx)]
    else:
        trechos = [(13, 0), (14, 0), (15, dx), (16, dx)]
    for i, (y, d) in enumerate(trechos):
        cor = pata if i == len(trechos) - 1 else meia
        cv.set(x + d, y, cor)
        cv.set(x + d + 1, y, cor)


def raposa(quadro):
    cv = Canvas(R_W // 2, R_H // 2)
    fase = 2 * math.pi * quadro / R_QUADROS
    s = math.sin(fase)
    rabo = -1 if s > 0.5 else (1 if s < -0.5 else 0)  # a cauda balanca 1 px
    # pernas: as de perto (2 e 14) andam para frente e para tras; as de longe (10 e 18) so
    # levantam no compasso oposto. Assim o vao de 1 px entre vizinhas nunca fecha.
    for x, f in ((6, fase + math.pi), (14, fase)):
        dx = int(round(math.cos(f)))
        _perna_raposa(cv, x, dx, math.sin(f) < -0.3, E_MARROM, E_ESC)
    for x, f in ((10, fase), (18, fase + math.pi)):
        _perna_raposa(cv, x, 0, math.sin(f) < -0.3, E_ESC, E_ESC)
    mapa(cv, R_CAUDA, R_LEG, 0, 6 + rabo)
    mapa(cv, R_CORPO, R_LEG, 0, 1)
    return amplia2(cv)
