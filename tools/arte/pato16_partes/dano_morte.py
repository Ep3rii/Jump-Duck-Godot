"""Dano e morte: saem do pato parado acabado, tingido ja com cores da Endesga 32 (olho fechado de
dor; de barriga para cima com olho em X e pes pedalando na morte)."""
from itertools import product

from pixelkit.canvas import Canvas
from pato16_partes.acabamento import bico16
from pato16_partes.cores import (BICO, BICO_CONT, BICO_ESC, BRANCO, CONT, N, PE, PE_ESC, SOMBRA,
                                 VIZ4, cor_hex)
from pato16_partes.grade import copia, olhos16, tinge, topo_cabeca
from pato16_partes.parado import base_parado

# dano: o pato parado tingido, ja nas cores da Endesga 32 (nenhuma cor cai fora do lugar)
VERMELHO = {CONT: cor_hex("a22633"), BRANCO: cor_hex("e43b44"), SOMBRA: cor_hex("e43b44"),
            BICO_CONT: cor_hex("a22633")}
DANO = [
    VERMELHO,
    {CONT: cor_hex("f6757a"), BICO_CONT: cor_hex("e43b44")},                       # flash branco
    VERMELHO,
    {CONT: cor_hex("e43b44"), BRANCO: cor_hex("f6757a"), SOMBRA: cor_hex("f6757a"),
     BICO_CONT: cor_hex("a22633")},                                                # rosa medio
]
OLHO_DOR = cor_hex("3e2731")
MORTO = {CONT: cor_hex("3e2731"), BRANCO: cor_hex("8b9bb4"), SOMBRA: cor_hex("c0cbdc"),
         BICO_CONT: cor_hex("3e2731")}


def dano():
    base = base_parado()
    (ex, ey), = olhos16(base)
    fechado = copia(base)
    for x in (ex - 1, ex):  # olho fechado de dor: tracinho de 2 px
        fechado.px[ey][x] = OLHO_DOR
    pal = [tinge(fechado, m) for m in DANO]
    # sem tremor embutido: o pato inteiro ocupa os 16 px e deslocar cortaria a cauda ou o bico
    return [copia(pal[i % 4]) for i in range(N)]


def pe_morto(cv, x0, erguido):
    """Pe de barriga para cima, saindo do contorno da barriga (linha 3): pe de 3 px com o dedo
    para a frente; erguido sobe 1 px e mostra 1 px de perna."""
    fy = 1 if erguido else 2
    pts = {(x, fy) for x in range(x0, x0 + 3)} | ({(x0, 2)} if erguido else set())
    for x, y in pts:
        cv.px[y][x] = PE
    cv.px[fy][x0] = PE_ESC  # calcanhar na sombra
    if erguido:
        cv.px[2][x0] = PE_ESC
    for (x, y), (dx, dy) in product(pts, VIZ4):
        nx, ny = x + dx, y + dy
        if 0 <= nx < 16 and 0 <= ny < 4 and (nx, ny) not in pts and cv.px[ny][nx] is None:
            cv.px[ny][nx] = MORTO[CONT]


def _de_barriga_para_cima(base):
    """Vira na vertical, tira as pernas (linhas 0..2) e fecha a barriga com contorno."""
    vira = Canvas(16, 16)
    for y, x in product(range(16), range(16)):
        vira.px[15 - y][x] = base.px[y][x]
    for y, x in product(range(0, 3), range(16)):
        vira.px[y][x] = None
    for x in range(16):
        if vira.px[3][x] is not None:
            vira.px[3][x] = CONT
    return vira


def morte():
    base = base_parado()
    (ex, ey), = olhos16(base)
    t = topo_cabeca(base)
    hx = max(x for x in range(16) if base.px[t + 1][x] is not None)
    cinza = tinge(_de_barriga_para_cima(base), MORTO)
    # bico laranja de novo (virado: a linha clara fica em cima)
    by = 15 - (t + 5)
    for y, x in product(range(by - 1, by + 3), range(hx + 1, 16)):
        cinza.px[y][x] = None
    bico16(cinza, hx, by, True, (BICO, BICO_ESC, MORTO[CONT]))
    # olho em X de 3x3 (x=ex-1..ex+1), com 1 px de cinza ate o contorno de cima da cabeca
    ey2 = 15 - ey
    cinza.px[ey2][ex] = MORTO[BRANCO]
    for d in range(3):
        cinza.px[ey2 - 1 + d][ex - 1 + d] = MORTO[CONT]
        cinza.px[ey2 - 1 + d][ex + 1 - d] = MORTO[CONT]
    # pes pedalando: um sobe enquanto o outro desce, 4 quadros em cada pose
    out = []
    for i in range(N):
        q = copia(cinza)
        a = (i // 4) % 2 == 0
        pe_morto(q, 3, a)
        pe_morto(q, 7, not a)
        out.append(q)
    return out
