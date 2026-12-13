"""Acabamento em 16 (cores Endesga 32). A reducao 2x engole as pecas de 2 px (bico, olho) no
contorno refeito e junta os amarelos dos pes em tons trocados; o acabamento repinta essas pecas
direto na grade de 16, igual em todas as tiras (pato_* e, pela cutscene, a pata)."""
from itertools import product

from pato16_partes.cores import (AMARELO_DA_REDUCAO, BICO, BICO_CONT, BICO_ESC, BRANCO, CONT,
                                 CONT_VELHO, OLHO, PE, PE_ESC, SOMBRA, VIZ4)
from pato16_partes.grade import copia, tapa_furos, topo_cabeca
from pato_partes.cores import YELLOW, YELLOW_BACK, YELLOW_DARK

# amarelos dos pes na grade de 32 (pato_partes) -> ja as cores finais, antes da reducao: o pe da
# frente claro, a perna/calcanhar dele e o pe de tras na sombra (igual em todas as tiras)
PES32 = {YELLOW: PE, YELLOW_DARK: PE_ESC, YELLOW_BACK: PE_ESC, (255, 242, 0, 255): PE_ESC}
PES = (PE, PE_ESC)


def para16(cv32):
    return cv32.reduz2(32, 32, False).paleta()


def bico16(cv, hx, y, claro_em_cima=True, cores=None):
    """Bico 3x2 laranja colado na cabeca: miolo em x=hx..hx+2 nas linhas y e y+1 (linha de cima
    clara, de baixo escura, para a luz vir de cima), contorno de 1 px so por fora."""
    claro, escuro, borda = cores or (BICO, BICO_ESC, BICO_CONT)
    for yy, cor in ((y, claro if claro_em_cima else escuro), (y + 1, escuro if claro_em_cima else claro)):
        for x in range(hx, hx + 3):
            cv.px[yy][x] = cor
    for yy, x, (dx, dy) in product((y, y + 1), range(hx, hx + 3), VIZ4):
        nx, ny = x + dx, yy + dy
        if 0 <= nx < cv.w and 0 <= ny < cv.h and cv.px[ny][nx] is None:
            cv.px[ny][nx] = borda


def _olhos_velhos(cv, t, hx):
    """Contorno velho cercado de cor (3+ vizinhos): o olho que a reducao deixou."""
    olhos = []
    for y, x in product(range(t + 1, t + 6), range(8, hx)):
        if cv.px[y][x] == CONT_VELHO and sum(
                1 for dx, dy in VIZ4 if cv.px[y + dy][x + dx] not in (None, CONT_VELHO)) >= 3:
            olhos.append((x, y))
    return olhos


def _sem_branco_entre_as_pernas(out, barriga):
    """Pes: nada de branco/cinza da barriga entre as pernas (vira contorno)."""
    for y, x in product(range(barriga + 1, 16), range(16)):
        if out.px[y][x] in (BRANCO, SOMBRA) and any(
                0 <= x + dx < 16 and 0 <= y + dy < 16 and out.px[y + dy][x + dx] in PES for dx, dy in VIZ4):
            out.px[y][x] = CONT


def _contorno_dos_pes(out, barriga):
    """Nenhuma cor de pe/perna encostada no transparente: contorno de 1 px por fora."""
    for y, x, (dx, dy) in product(range(barriga + 1, 16), range(16), VIZ4):
        nx, ny = x + dx, y + dy
        if out.px[y][x] in PES and 0 <= nx < 16 and 0 <= ny < 16 and out.px[ny][nx] is None:
            out.px[ny][nx] = CONT


def acabamento(cv):
    """Quadro branco do pato (saida de para16) -> quadro final: contorno #262b44, olho #181425,
    bico 3x2 laranja, pes #feae34/#f77622 sem cinza entre as pernas, sem furo."""
    out = copia(cv)
    t = topo_cabeca(cv)
    hx = max(x for x in range(16) if cv.px[t + 1][x] is not None)  # contorno da frente da cabeca
    olhos = _olhos_velhos(cv, t, hx)
    troca = {CONT_VELHO: CONT, AMARELO_DA_REDUCAO: PE}
    for y, x in product(range(16), range(16)):
        c = out.px[y][x]
        if c is not None:
            out.px[y][x] = troca.get(c, c)
    barriga = max([y for y in range(16) if sum(1 for x in range(16) if out.px[y][x] == SOMBRA) >= 3] or [11])
    _sem_branco_entre_as_pernas(out, barriga)
    # pe de tras escondido atras do da frente que a reducao virou so contorno (duas linhas de
    # contorno empilhadas embaixo de um pe): volta a ser pe, na sombra
    for x in range(16):
        if out.px[15][x] == CONT and out.px[14][x] == CONT and out.px[13][x] in PES:
            out.px[14][x] = PE_ESC
    _contorno_dos_pes(out, barriga)
    # bico: limpa o que a reducao deixou na frente da cabeca e repinta
    for y, x in product(range(t + 3, min(16, t + 7)), range(hx + 1, 16)):
        out.px[y][x] = None
    bico16(out, hx, t + 4)
    for x, y in olhos:
        out.px[y][x] = OLHO
    tapa_furos(out)
    return out


def pes32(cv32):
    out = copia(cv32)
    for y, x in product(range(18, cv32.h), range(cv32.w)):
        c = out.px[y][x]
        if c is not None:
            out.px[y][x] = PES32.get(c, c)
    return out


def branco16(cv32):
    return acabamento(para16(pes32(cv32)))
