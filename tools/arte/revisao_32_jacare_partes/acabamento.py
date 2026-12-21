"""Luz, contorno e escamas do jacare (depois das partes, antes do rosto)."""
from itertools import product

from revisao_32_jacare_partes.cores import GARGANTA, JV, JV_ESC, JV_L, JV_S, PARTES_VERDES
from revisao_32_jacare_partes.medidas import H, W
from revisao_32_jacare_partes.pixels import pinta_se, topo

_V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
# linhas claras da faixa do dorso (sem contar o contorno), por coluna do corpo: degraus de 2 a 3
# colunas e periodo comprido, para a borda de baixo sair irregular e nao parecer um serrilhado
FAIXA_DO_DORSO = (3, 3, 3, 4, 4, 3, 3, 2, 2, 3, 3, 3, 4, 4, 4, 3, 3, 2, 3)
FAIXA_DA_CABECA = (2, 2, 2, 3, 3, 2, 2, 2, 3)
FAIXA_DA_MANDIBULA = 2
PARTE_DO_VERDE = 3    # na cauda fina a faixa fica com no maximo 1/3 da altura verde
# escamas esparsas do flanco: (linhas abaixo da faixa clara, fase em PASSO_ESCAMAS colunas)
FILEIRAS_FLANCO = ((0, 0), (1, 3), (3, 1))
PASSO_ESCAMAS = 5


def luz(cv, p):
    """Luz de cima: faixa clara continua no dorso e na cabeca, logo abaixo do contorno."""
    for x in range(W):
        _faixa_do_topo(cv, p, x)
        _luz_da_mandibula(cv, x)


def _faixa_do_topo(cv, p, x):
    """A faixa conta do topo do corpo, sem as cristas (ja claras): elas ondulam, a faixa nao."""
    y0 = topo(cv, x)
    while y0 < H and cv.px[y0][x] == JV_L:
        y0 += 1
    if y0 >= H:
        return
    altura = _altura_verde(cv, x, y0)
    if cv.part[y0][x] == "cabeca":
        linhas = FAIXA_DA_CABECA[x % len(FAIXA_DA_CABECA)]
    else:
        # presa ao corpo: anda junto quando ele recua (corpo_dx)
        linhas = FAIXA_DO_DORSO[(x + p.corpo_dx) % len(FAIXA_DO_DORSO)]
    linhas = max(1, min(linhas, altura // PARTE_DO_VERDE))
    for y in range(y0, min(y0 + 1 + linhas, y0 + altura)):  # a 1a linha vira contorno
        cv.px[y][x] = JV_L


def _altura_verde(cv, x, y0):
    y = y0
    while y < H and cv.px[y][x] == JV:
        y += 1
    return y - y0


def _luz_da_mandibula(cv, x):
    """Depois do vao da boca (escuro ou vazado) a mandibula tambem ganha luz."""
    y0 = topo(cv, x)
    y = next((k for k in range(y0, H) if cv.part[k][x] == "boca" or cv.px[k][x] is None), H)
    while y < H and cv.part[y][x] != "cabeca":
        y += 1
    for k in range(y + 1, min(y + 1 + FAIXA_DA_MANDIBULA, H)):
        if cv.part[k][x] == "cabeca":
            pinta_se(cv, x, k, JV_L, (JV,))


def contorno(cv):
    borda = [(x, y) for y, x in product(range(H), range(W))
             if cv.px[y][x] is not None and _na_borda(cv, x, y)]
    for x, y in borda:
        cv.px[y][x] = GARGANTA if cv.part[y][x] == "boca" else JV_ESC


def _cheio(cv, x, y):
    return 0 <= x < W and 0 <= y < H and cv.px[y][x] is not None


def _na_borda(cv, x, y):
    if not all(_cheio(cv, x + dx, y + dy) for dx, dy in _V4):
        return True
    p = cv.part[y][x]
    viz = [cv.part[y + dy][x + dx] for dx, dy in _V4]
    if p in PARTES_VERDES and "boca" in viz:
        return True  # labio
    return p == "pata" and "corpo" in viz[2:3] + viz[0:2]  # pata separada do corpo


def escamas(cv, p):
    """Escamas escuras esparsas no flanco e na cauda, sempre abaixo da faixa clara."""
    colunas = range(8 - p.corpo_dx, 56 - p.corpo_dx)
    pontos = [(x, dy) for x, (dy, fase) in product(colunas, FILEIRAS_FLANCO)
              if (x + p.corpo_dx + fase) % PASSO_ESCAMAS == 0]
    for x, dy in pontos:
        pinta_se(cv, x, _abaixo_da_faixa(cv, x) + dy, JV_S, (JV,))


def _abaixo_da_faixa(cv, x):
    """Primeira linha do flanco: a que vem logo depois do verde-claro (H se nao tem)."""
    claras = [y for y in range(H) if cv.px[y][x] == JV_L and cv.part[y][x] == "corpo"]
    return claras[-1] + 1 if claras else H
