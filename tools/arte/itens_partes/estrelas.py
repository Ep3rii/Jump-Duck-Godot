"""Estrela grande (16x16) e estrela pequena do menu de fases (9x9), cheia e vazia."""
from estilo import Desenho
from itens_partes.cores import celulas
from objetos_partes.desenho_16 import x2
from pixelkit.canvas import Canvas
from pixelkit.paleta import hexc

FORMA_DA_ESTRELA = ["................",
                    ".......OO.......",
                    "......OYYO......",
                    "......OYYO......",
                    ".....OYYYYO.....",
                    "OOOOOOYYYYOOOOOO",
                    "OYYYYYYYYYYYYYYO",
                    ".OYYYYYYYYYYYYO.",
                    "..OYYYYYYYYYYO..",
                    "...OYYYYYYYYO...",
                    "...OYYYYYYYYO...",
                    "..OYYYYOOYYYYO..",
                    "..OYYYO..OYYYO..",
                    ".OYYYO....OYYYO.",
                    ".OOOO......OOOO.",
                    "................"]
ESTRELA_MINI = ["....O....",
                "...OYO...",
                "OOOOYOOOO",
                "OYYYYYYYO",
                ".OYYYYYO.",
                "..OYYYO..",
                ".OYYOYYO.",
                ".OYO.OYO.",
                ".OO...OO."]


def _cores_da_estrela(cheia):
    """(contorno, miolo, brilho, sombra) da estrela cheia ou vazia."""
    if cheia:
        return hexc("733e39"), hexc("fee761"), hexc("ffffff"), hexc("feae34")
    return hexc("3a4466"), hexc("8b9bb4"), hexc("8b9bb4"), hexc("5a6988")


def estrela(cheia=True):
    """Estrela de 16x16 desenhada direto (cores da Endesga 32), com 1 px livre em cima e embaixo.
    O mapa ja traz o contorno (O) de 1 px: as 5 pontas terminam em miolo (Y) com contorno em volta
    (nenhuma ponta e so contorno nem acaba em pixel solto). A cheia tem contorno escuro (#733e39)
    para aparecer tambem sobre fundo amarelo, brilho em cima/esquerda e sombra embaixo/direita; a
    vazia e cinza-azulada (#3a4466 / #8b9bb4 / sombra #5a6988), sem brilho: le bem sobre o painel
    verde-escuro (#193c3e) da tela de resultado, onde a antiga, verde, sumia."""
    forma = FORMA_DA_ESTRELA
    cont, cor, luz, sombra = _cores_da_estrela(cheia)
    d = Desenho(16, 16)
    for x, y, ch in celulas(forma):
        if ch == "O":
            d.cv.set(x, y, cont)
        elif ch == "Y":
            d.cv.set(x, y, cor)
    for (x, y) in ((7, 2), (7, 3), (6, 6)):   # brilho em cima/esquerda
        d.cv.set(x, y, luz)
    for x, y in _sombra_da_estrela(forma):
        d.cv.px[y][x] = sombra
    for (x, y) in ((3, 13), (12, 13)):  # pontas de baixo: o pixel do meio fica no miolo
        d.cv.px[y][x] = cor
    return x2(d.cv)


def _sombra_da_estrela(forma):
    """O miolo logo acima/esquerda do contorno de baixo/direita."""
    return [(x, y) for y in range(7, 16) for x in range(16)
            if forma[y][x] == "Y" and (forma[y][x + 1] == "O" or
                                       (forma[y + 1][x] == "O" and (x >= 7 or y >= 13)))]


def estrela_mini(cheia=True):
    """Estrela pequena do menu de fases: 9x9 no jogo (cabe na linha de 11 px dos botoes), com o
    contorno de 1 px no proprio mapa e as mesmas cores da estrela grande (cheia: #733e39/#fee761,
    brilho branco e sombra #feae34; vazia: #3a4466/#8b9bb4, sombra #5a6988).
    Como 9 e impar, nao da para desenhar na grade de 32 e deixar o reduz2 refazer o contorno: a
    peca e desenhada pixel a pixel em 9x9 e entregue 2x (18x18) com x2(); a tira inteira e entao
    uma ampliacao 2x exata, e o reduz2 so amostra (18x9 final, os 2 quadros de 9x9 lado a lado).
    Por nao estar em AMPLIADOS_4X, ela e gravada sem a ampliacao 4x das outras (ver main())."""
    cont, cor, luz, sombra = _cores_da_estrela(cheia)
    f = ESTRELA_MINI
    cv = Canvas(9, 9)
    for x, y, ch in celulas(f):
        if ch == "O":
            cv.set(x, y, cont)
        elif ch == "Y":
            # sombra: miolo com contorno logo a direita, ou embaixo na metade direita/pernas
            dir_ = x + 1 < 9 and f[y][x + 1] == "O"
            baixo = y + 1 < 9 and f[y + 1][x] == "O"
            cv.set(x, y, sombra if (y >= 4 and (dir_ or (baixo and x >= 4))) else cor)
    cv.set(4, 2, luz)  # brilho no alto da ponta de cima
    cv.set(2, 3, luz)
    return x2(cv)
