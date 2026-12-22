"""Reducao da ave da grade de 32 para o tamanho do jogo e os retoques a mao nesse tamanho (o
contorno refeito na reducao come pecas de 1-2 px): bico e patas desenhados a mao, olho de 1 px
com a cor da cabeca em volta, luz de cima e juntas internas em meio-tom, para
o contorno escuro ficar so na silhueta."""
from itertools import product

from inimigos_partes.ave import POSE_ATAQUE, par
from inimigos_partes.cores import (BICO, BICO_ESC, E_ESC, E_MARROM, E_PRETO, E_VERMELHO, ESC_AVE,
                                   G_CORPO, G_LUZ, G_PONTA)
from inimigos_partes.desenho_16 import mapa
from pixelkit.paleta import na_paleta

VIZINHOS_4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
# bico em gancho (o = contorno laranja, y = miolo amarelo, r = boca vermelha do grito)
BICO_GAV_GRITO = ["ooo.", "yyyo", "r...", "yyo.", "oo.."]
BICO_GAV = ["oo.", "yyo", ".o."]
LADO_DA_CABECA = 5  # px do jogo
GARRA = [".o.", ".o.", "y.y", "k.k"]


def em16(cv):
    """O que o save() faria com o quadro (reducao 2x com o contorno refeito + Endesga 32), para
    retocar pixel a pixel no tamanho do jogo antes de ampliar de volta com amplia2."""
    r = cv.reduz2()
    for y, x in product(range(r.h), range(r.w)):
        if r.px[y][x] is not None:
            r.px[y][x] = na_paleta(r.px[y][x])
    return r


def cauda16(cv):
    """Pixels (no tamanho do jogo) que sao so cauda no desenho da grade de 32: o bloco 2x2 tem
    cauda e nenhuma asa por cima (para a ponta clara nao cair na ponta da asa)."""
    out = set()
    for y, x in product(range(cv.h // 2), range(cv.w // 2)):
        bloco = [cv.part[2 * y + j][2 * x + i] for i in (0, 1) for j in (0, 1)]
        if bloco.count("cauda") >= 2 and not any(b in ("asa", "asa_longe") for b in bloco):
            out.add((x, y))
    return out


def _vazio(c, x, y):
    return not c.inside(x, y) or c.px[y][x] is None


def _pixels(c):
    return product(range(c.h), range(c.w))


def _tira_bico_e_patas(c):
    """Tira o bico e as patas que sobraram da reducao."""
    for y, x in _pixels(c):
        if c.px[y][x] in (BICO, BICO_ESC):
            c.px[y][x] = None


def _juntas_em_meio_tom(c):
    """Juntas internas em meio-tom (o escuro so na borda de fora). Depois some com o pontinho
    escuro solto no miolo."""
    troca = [(x, y) for y, x in _pixels(c)
             if c.px[y][x] == ESC_AVE and not any(_vazio(c, x + dx, y + dy) for dx, dy in VIZINHOS_4)]
    for x, y in troca:
        c.px[y][x] = E_MARROM
    soltos = [(x, y) for y, x in _pixels(c)
              if c.px[y][x] == ESC_AVE and not any(_vazio(c, x + dx, y + dy) or c.px[y + dy][x + dx] == ESC_AVE
                                                   for dx, dy in VIZINHOS_4)]
    for x, y in soltos:
        c.px[y][x] = E_MARROM


def _luz_de_cima(c):
    """1 px mais claro logo abaixo do contorno de cima."""
    for y, x in product(range(1, c.h), range(c.w)):
        if c.px[y][x] == G_CORPO and c.px[y - 1][x] in (ESC_AVE, E_MARROM, None):
            c.px[y][x] = G_LUZ


def _ponta_da_cauda(c, cauda):
    """Ponta clara na cauda (so nos pixels de cauda: a ponta da asa tambem chega ali)."""
    for y, x in product(range(c.h), range(1, 5)):
        if (x, y) not in cauda:
            continue
        if c.px[y][x] in (G_CORPO, G_LUZ) and c.px[y][x - 1] == ESC_AVE:
            c.px[y][x] = G_PONTA


def _miolo_da_cabeca(X, Y):
    return product(range(Y + 1, Y + LADO_DA_CABECA - 1), range(X + 1, X + LADO_DA_CABECA - 1))


def _olho(c, X, Y):
    """Olho de 1 px quase preto no miolo da cabeca, longe do contorno de cima. O rosto e
    3x3: sobrancelha no canto de tras, olho no meio com face clara em volta."""
    for yy, xx in _miolo_da_cabeca(X, Y):
        c.px[yy][xx] = G_LUZ if yy == Y + 1 else G_CORPO
    c.px[Y + 1][X + 1] = E_MARROM
    c.px[Y + 2][X + 2] = E_PRETO


def _bico(c, X, Y, grito):
    """Bico em gancho encostado na cabeca: contorno laranja, miolo amarelo, sem buraco."""
    bx = X + LADO_DA_CABECA
    bico = BICO_GAV_GRITO if grito else BICO_GAV
    mapa(c, bico, {"o": BICO_ESC, "y": BICO, "r": E_VERMELHO}, bx, Y + 1)
    # o amarelo entra 1 px no contorno da cara: o bico pequeno nao parece um pixel solto
    c.px[Y + 2][bx - 1] = BICO
    for yy in range(Y + 1, Y + LADO_DA_CABECA - 1):  # fecha a cabeca do lado do bico (sem buraco)
        if c.px[yy][bx - 1] is None:
            c.px[yy][bx - 1] = ESC_AVE


def _patas(c, ataque):
    """No voo, recolhidas (1 linha laranja); no ataque, perna de 1 px e dois dedos amarelos
    abertos com a garra escura na ponta."""
    base = (par(13) + par(12)) // 2  # 1a linha embaixo do corpo
    if ataque:
        for px_ in (par(19) // 2, par(19) // 2 + 4):
            mapa(c, GARRA, {"o": BICO_ESC, "y": BICO, "k": E_ESC}, px_ - 1, base)
        return
    x0 = par(17) // 2
    for xx in range(x0, x0 + 2):
        if _vazio(c, xx, base) and not _vazio(c, xx, base - 1):
            c.set(xx, base, BICO_ESC)


def retoque_ave(c, pose, cauda, grito=False):
    """Retoques no tamanho do jogo. grito = bico bem aberto (mandibula de cima e de baixo
    separadas pela boca vermelha)."""
    ataque = pose == POSE_ATAQUE
    X = par(27) // 2
    Y = (par(7) + (par(2) if ataque else 0)) // 2
    _tira_bico_e_patas(c)
    _juntas_em_meio_tom(c)
    _luz_de_cima(c)
    _ponta_da_cauda(c, cauda)
    _olho(c, X, Y)
    _bico(c, X, Y, grito)
    _patas(c, ataque)
    return c
