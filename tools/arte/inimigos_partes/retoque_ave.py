"""Reducao da ave da grade de 32 para o tamanho do jogo e os retoques a mao nesse tamanho (o
contorno refeito na reducao come pecas de 1-2 px): bico e patas desenhados a mao, olho de 1 px
com a cor da cabeca em volta, luz de cima e (no gaviaozinho) juntas internas em meio-tom, para
o contorno escuro ficar so na silhueta."""
from itertools import product

from inimigos_partes.ave import POSE_ATAQUE, par
from inimigos_partes.cores import (A_BRANCO, BICO, BICO_ESC, E_CINZA, E_COBRE, E_ESC, E_MARROM,
                                   E_PELE, E_PRETO, E_VERMELHO, ESC_AVE, G_CORPO, G_LUZ, G_PONTA,
                                   OLHO_16)
from inimigos_partes.desenho_16 import mapa
from pixelkit.paleta import na_paleta

VIZINHOS_4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
# bico em gancho (o = contorno laranja, y = miolo amarelo, r = boca vermelha do grito)
BICO_GAV_GRITO = ["ooo.", "yyyo", "r...", "yyo.", "oo.."]
BICO_GAV = ["oo.", "yyo", ".o."]
BICO_AGUIA_GRITO = ["oo...", "yyyo.", "yyyyo", "rr.oo", "yyo..", "oo..."]
BICO_AGUIA = ["oo..", "yyyo", "yyyo", "ooyo", "...o"]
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


def _juntas_em_meio_tom(c, gav):
    """Juntas internas em meio-tom (o escuro so na borda de fora); na aguia so as da asa de
    perto (a asa de longe tem a cor do corpo e precisa da linha para separar). Depois some com
    o pontinho escuro solto no miolo."""
    troca = [(x, y) for y, x in _pixels(c)
             if c.px[y][x] == ESC_AVE and not any(_vazio(c, x + dx, y + dy) for dx, dy in VIZINHOS_4)
             and (gav or any(c.px[y + dy][x + dx] == E_COBRE for dx, dy in VIZINHOS_4))]
    for x, y in troca:
        c.px[y][x] = E_MARROM
    soltos = [(x, y) for y, x in _pixels(c)
              if c.px[y][x] == ESC_AVE and not any(_vazio(c, x + dx, y + dy) or c.px[y + dy][x + dx] == ESC_AVE
                                                   for dx, dy in VIZINHOS_4)]
    for x, y in soltos:
        c.px[y][x] = E_MARROM


def _luz_de_cima(c, meio, luz):
    """1 px mais claro logo abaixo do contorno de cima."""
    for y, x in product(range(1, c.h), range(c.w)):
        if c.px[y][x] == meio and c.px[y - 1][x] in (ESC_AVE, E_MARROM, None):
            c.px[y][x] = luz


def _ponta_da_cauda(c, meio, luz, cauda):
    """Ponta clara na cauda (so nos pixels de cauda: a ponta da asa tambem chega ali)."""
    for y, x in product(range(c.h), range(1, 5)):
        if cauda is not None and (x, y) not in cauda:
            continue
        if c.px[y][x] in (meio, luz) and c.px[y][x - 1] == ESC_AVE:
            c.px[y][x] = G_PONTA


def _miolo_da_cabeca(X, Y, lado):
    return product(range(Y + 1, Y + lado - 1), range(X + 1, X + lado - 1))


def _olho(c, X, Y, lado, gav, meio, luz):
    """Olho de 1 px quase preto no miolo da cabeca, longe do contorno de cima. No gaviaozinho o
    rosto e 3x3: sobrancelha no canto de tras, olho no meio com face clara em volta."""
    cab = c.px[Y + lado // 2][X + lado // 2]
    for yy, xx in _miolo_da_cabeca(X, Y, lado):
        if c.px[yy][xx] in (OLHO_16, E_ESC, E_PRETO):
            c.px[yy][xx] = cab
    if not gav:
        for xx in range(X + 2, X + 5):
            c.px[Y + 2][xx] = E_CINZA
        c.px[Y + 3][X + 4] = E_PRETO
        return
    for yy, xx in _miolo_da_cabeca(X, Y, lado):
        c.px[yy][xx] = luz if yy == Y + 1 else meio
    c.px[Y + 1][X + 1] = E_MARROM
    c.px[Y + 2][X + 2] = E_PRETO


def _bico(c, X, Y, lado, gav, grito):
    """Bico em gancho encostado na cabeca: contorno laranja, miolo amarelo, sem buraco."""
    bx = X + lado
    if gav:
        bico = BICO_GAV_GRITO if grito else BICO_GAV
    else:
        bico = BICO_AGUIA_GRITO if grito else BICO_AGUIA
    mapa(c, bico, {"o": BICO_ESC, "y": BICO, "r": E_VERMELHO}, bx, Y + 1)
    if gav:  # o amarelo entra 1 px no contorno da cara: o bico pequeno nao parece um pixel solto
        c.px[Y + 2][bx - 1] = BICO
    for yy in range(Y + 1, Y + lado - 1):  # fecha a cabeca do lado do bico (sem buraco)
        if c.px[yy][bx - 1] is None:
            c.px[yy][bx - 1] = ESC_AVE


def _patas(c, k, ataque, gav):
    """No voo, recolhidas (1 linha laranja); no ataque, perna de 1 px e dois dedos amarelos
    abertos com a garra escura na ponta."""
    base = (par(13 * k) + par(12 * k)) // 2  # 1a linha embaixo do corpo
    if ataque:
        for px_ in (par(19 * k) // 2, par(19 * k) // 2 + (4 if gav else 5)):
            mapa(c, GARRA, {"o": BICO_ESC, "y": BICO, "k": E_ESC}, px_ - 1, base)
        return
    x0 = par(17 * k) // 2
    for xx in range(x0, x0 + (2 if gav else 3)):
        if _vazio(c, xx, base) and not _vazio(c, xx, base - 1):
            c.set(xx, base, BICO_ESC)


def _fecha_barriga(c):
    """A reducao as vezes perde o contorno de baixo junto da pata (so na aguia)."""
    for yy, xx in product(range(1, c.h), range(c.w)):
        if _vazio(c, xx, yy) and c.px[yy - 1][xx] in (E_MARROM, E_COBRE, E_PELE, A_BRANCO):
            c.set(xx, yy, ESC_AVE)


def retoque_ave(c, k, pose, gav, cauda=None, grito=False):
    """Retoques no tamanho do jogo. grito = bico bem aberto (mandibula de cima e de baixo
    separadas pela boca vermelha)."""
    ataque = pose == POSE_ATAQUE
    meio = G_CORPO if gav else E_COBRE  # cor do miolo que recebe a luz de cima
    luz = G_LUZ if gav else E_PELE
    X = par(27 * k) // 2
    Y = (par(7 * k) + (par(2 * k) if ataque else 0)) // 2
    lado = 5 if gav else 7  # lado da cabeca em px do jogo
    _tira_bico_e_patas(c)
    _juntas_em_meio_tom(c, gav)
    _luz_de_cima(c, meio, luz)
    if gav:
        _ponta_da_cauda(c, meio, luz, cauda)
    _olho(c, X, Y, lado, gav, meio, luz)
    _bico(c, X, Y, lado, gav, grito)
    _patas(c, k, ataque, gav)
    if not gav:
        _fecha_barriga(c)
    return c
