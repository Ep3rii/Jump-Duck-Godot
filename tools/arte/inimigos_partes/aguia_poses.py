"""Poses da aguia desenhadas direto em pixels do jogo (31x26, o mesmo quadro do voo): o bico
preso no chao e o mergulho."""
from itertools import product

from estilo import Desenho
from inimigos_partes.ave import bloco
from inimigos_partes.cores import (A_ASA, A_ASA_LONGE, A_BRANCO, A_CORPO, BICO, BICO_ESC, E_CINZA,
                                   E_ESC, E_PELE, E_PRETO, ESC_AVE)
from inimigos_partes.desenho_16 import amplia2, mapa

AGUIA_W, AGUIA_H = 31, 26
# bico preso: retangulos relativos ao ombro (12, 5)
PRESA_ASA = [
    [(-3, -5, 7, 6), (-6, -5, 5, 4)],                    # 0 erguida, junto do corpo
    [(-4, -4, 8, 5), (-9, -5, 7, 4), (-13, -5, 5, 3)],   # 1 meio aberta, para tras
    [(-2, -5, 6, 6), (2, -5, 4, 3)],                     # 2 batida para o alto
    [(-4, -2, 8, 5), (-10, -2, 7, 4), (-14, -1, 5, 3)],  # 3 batida esticada para tras
]
PRESA_SEQ = [0, 0, 1, 1, 0, 0, 1, 1, 2, 3, 2, 3, 2, 1, 0, 0]
LEGENDA_BICO = {"o": BICO_ESC, "y": BICO}
LEGENDA_GARRA = {"o": BICO_ESC, "y": BICO, "k": E_ESC}


def _luz_na_asa(c):
    """Luz de cima na asa de perto."""
    for y, x in product(range(1, c.h), range(c.w)):
        if c.px[y][x] == A_ASA and c.px[y - 1][x] in (ESC_AVE, None):
            c.px[y][x] = E_PELE


def _asa_presa(d, asa, sx, sy, dx, dy, cor, parte):
    for (x, y, w, h) in PRESA_ASA[asa]:
        d.rect(sx + dx + x, max(0, sy + dy + y), w, h, cor, parte)


def aguia_presa(i):
    """Bico preso: o corpo inclinado com a frente para baixo, a cabeca baixa e a ponta do bico
    como pixel mais baixo do desenho, FIXA em (19, 18) nos 16 quadros (e ela que esta presa; o
    jogo poe o meio do corpo em (14, 13) e o chao fica 4-7 px abaixo dele). Cauda em leque para
    cima, asas erguidas acima das costas."""
    d = Desenho(AGUIA_W, AGUIA_H)
    puxa = (0, 0, 1, 1, 0, 0, -1, -1)[i % 8]   # o corpo puxa para os lados
    rabo = (0, -1, -1, 0, 0, 1, 1, 0)[(i + 2) % 8]  # a cauda sobe e desce
    asa = PRESA_SEQ[i]
    sx, sy = 12 + puxa, 5
    _asa_presa(d, asa, sx, sy, 2, 1, A_ASA_LONGE, "asa_longe")
    # cauda branca em leque, para cima e para tras, com um corte entre as penas da ponta
    p = puxa
    d.poli([(8 + p, 6), (4 + p, 1 + rabo), (0 + p, 2 + rabo), (0 + p, 7 + rabo), (6 + p, 11)], A_BRANCO, "cauda")
    d.apaga([(p, 4 + rabo), (p + 1, 4 + rabo)])
    # corpo inclinado (a frente desce ate a cabeca) e a cabeca baixa, do tamanho da do voo
    d.poli([(4 + p, 6), (10 + p, 2), (20, 8), (19, 14), (8 + p, 13)], A_CORPO, "corpo")
    bloco(d, 15, 8, 7, 7, A_BRANCO, "cabeca", r=1)
    _asa_presa(d, asa, sx, sy, 0, 0, A_ASA, "asa")
    d.contorno({"corpo": ESC_AVE, "cabeca": ESC_AVE, "cauda": ESC_AVE, "asa": ESC_AVE, "asa_longe": ESC_AVE},
               juntas=[("asa", "corpo"), ("cabeca", "corpo"), ("asa", "cauda"), ("corpo", "cauda"),
                       ("corpo", "asa_longe"), ("asa", "cabeca")])
    c = d.cv
    _luz_na_asa(c)
    # olho bravo olhando para baixo e bico enfiado (a ponta, em (19, 18), e o pixel mais baixo)
    c.px[10][18] = E_CINZA
    c.px[10][19] = E_CINZA
    c.px[11][19] = E_PRETO
    mapa(c, ["oyyo", ".yyo", ".oyo", "..o."], LEGENDA_BICO, 17, 15)
    return amplia2(c)


def aguia_mergulho(i):
    """Mergulho: o corpo inclinado uns 40 graus com a cabeca e o bico a frente e embaixo, a cauda
    em cima e atras, as asas fechadas coladas nas costas (a ponta passa da cauda) e as garras
    abertas a frente, apontando para o alvo. O meio do corpo fica em (14, 13), o PIVO de
    scripts/inimigos/aguia.gd."""
    d = Desenho(AGUIA_W, AGUIA_H)
    rabo = (0, 0, 1, 1, 0, 0, -1, -1)[i % 8]  # as penas da cauda tremem com o vento
    ponta = (0, 1, 1, 0)[(i // 2) % 4]       # e a ponta da asa tambem
    d.poli([(9, 1), (13, 1), (22, 9), (20, 11), (12, 6)], A_ASA_LONGE, "asa_longe")
    d.poli([(9, 8), (4, 2 + rabo), (0, 4 + rabo), (1, 9 + rabo), (7, 13)], A_BRANCO, "cauda")
    d.apaga([(0, 6 + rabo), (1, 6 + rabo)])
    d.poli([(5, 8), (11, 4), (23, 13), (22, 18), (15, 21), (5, 13)], A_CORPO, "corpo")
    bloco(d, 18, 12, 7, 7, A_BRANCO, "cabeca", r=1)
    d.poli([(4 - ponta, 1), (9, 2), (20, 10), (18, 14), (13, 13), (6, 6)], A_ASA, "asa")
    d.contorno({"corpo": ESC_AVE, "cabeca": ESC_AVE, "cauda": ESC_AVE, "asa": ESC_AVE,
                "asa_longe": ESC_AVE},
               juntas=[("asa", "corpo"), ("cabeca", "corpo"), ("asa", "cauda"), ("corpo", "cauda"),
                       ("asa", "asa_longe"), ("asa", "cabeca")])
    c = d.cv
    _luz_na_asa(c)
    # sobrancelha brava, olho para a frente e bico em gancho descendo
    for x in (20, 21, 22):
        c.px[14][x] = E_CINZA
    c.px[15][22] = E_PRETO
    mapa(c, ["oo..", "yyo.", "yyyo", "oyyo", ".oyo", "..oo"], LEGENDA_BICO, 25, 13)
    # garras abertas a frente, embaixo da cabeca (a de longe um pouco mais curta)
    mapa(c, ["o....", ".o...", "..o..", "..yyy", "..k.k"], LEGENDA_GARRA, 14, 20)
    mapa(c, ["o...", ".o..", ".yyy", ".k.k"], LEGENDA_GARRA, 18, 19)
    return amplia2(c)
