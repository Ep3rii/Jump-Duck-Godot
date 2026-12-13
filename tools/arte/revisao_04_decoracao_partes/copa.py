"""Copa da arvore e arbusto do cenario.py balancando em ondas de 1 px (16 quadros)."""
import math
from itertools import product

from revisao_04_decoracao_partes.cores import C_FOLHA, LUZ, MEIO, SOMBRA, c
from revisao_04_decoracao_partes.grade import de_canvas2
from revisao_04_decoracao_partes.movimento import N, TAU
from revisao_04_decoracao_partes.ondulacao import (carimba, limpa_soltos, ondula, sombreia_copa,
                                                   tira_contorno, tira_enfeites)
from revisao_04_decoracao_partes.pecas_do_cenario import pecas_do_cenario


def _campo_da_copa(ytop, ybot):
    def campo(q, x, y):
        k = 1.0 - (y - ytop) / max(1, ybot - ytop)        # 1 no alto, 0 embaixo
        th = TAU * q / N
        a = 0.75 + 0.55 * k
        dx = a * (math.sin(th - 0.085 * x - 0.06 * y) + 0.35 * math.sin(2 * th - 0.12 * x + 0.9))
        dy = 0.0
        if k > 0.45:                                        # as massas de cima sobem/descem
            dy = 0.9 * (k - 0.2) * math.sin(th - 0.07 * x + 1.4 - 0.05 * y)
        return max(-1, min(1, round(dx))), max(-1, min(1, round(dy)))
    return campo


def arvore_copa():
    base = de_canvas2(pecas_do_cenario()["arvore_copa"])
    miolo = tira_contorno(base, C_FOLHA)
    H, W = len(miolo), len(miolo[0])
    macas = tira_enfeites(miolo, (c("e43b44"), c("be4a2f")))
    ys = [y for y in range(H) for x in range(W) if miolo[y][x] is not None]
    campo = _campo_da_copa(min(ys), max(ys))
    qs = []
    for q in range(N):
        g = ondula(miolo, q, campo, C_FOLHA)
        limpa_soltos(g, (LUZ, MEIO, SOMBRA))
        sombreia_copa(g)
        limpa_soltos(g, (LUZ, MEIO, SOMBRA))
        carimba(g, macas, q, campo)
        qs.append(g)
    return qs


def _campo_do_arbusto(preso):
    def campo(q, x, y):
        if y >= preso:
            return 0, 0
        k = (preso - y) / preso
        th = TAU * q / N
        dx = 1.25 * k * (math.sin(th - 0.13 * x) + 0.4 * math.sin(2 * th - 0.2 * x + 1.0))
        dy = -1 if (k > 0.6 and math.sin(th - 0.1 * x + 2.0) > 0.7) else 0
        return max(-1, min(1, round(dx))), dy
    return campo


def _brilho_do_arbusto(g, preso, W, H):
    """O brilho (63c74d) da beira de cima/esquerda, refeito na silhueta ja deslocada."""
    cheio = {(x, y) for y in range(H) for x in range(W) if g[y][x] not in (None, C_FOLHA)}
    for (x, y) in cheio:
        if y < preso and g[y][x] == MEIO and ((x, y - 1) not in cheio or
                                              ((x - 1, y) not in cheio and x < W // 2)):
            g[y][x] = LUZ


def arbusto():
    base = de_canvas2(pecas_do_cenario()["arbusto"])
    miolo = tira_contorno(base, C_FOLHA)
    H, W = len(miolo), len(miolo[0])
    flores = tira_enfeites(miolo, (c("ffffff"), c("f77622")))
    preso = H - 8                      # as linhas de baixo ficam presas no chao
    # o brilho (63c74d) da beira de cima/esquerda e refeito em cada quadro
    for y, x in product(range(preso), range(W)):
        if miolo[y][x] == LUZ:
            miolo[y][x] = MEIO
    campo = _campo_do_arbusto(preso)
    qs = []
    for q in range(N):
        g = ondula(miolo, q, campo, C_FOLHA)
        _brilho_do_arbusto(g, preso, W, H)
        limpa_soltos(g, (LUZ, MEIO, SOMBRA))
        carimba(g, flores, q, campo)
        qs.append(g)
    return qs
