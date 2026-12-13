"""Correcoes da revisao de 26/11/2026 aplicadas na folha de grama aprovada (letras da legenda):
base sem fresta, laterais encostadas na borda do bloco, sem contorno duplo, e as cores finais
de cada letra (terra menos saturada, florzinhas brancas, pedrinhas cinza, corda da ponte)."""
from itertools import product

from tileset_novos_partes.folha_aprovada import (LEGENDA_GRAMA, PEDRA16, TERRA16, TERRA16_BORDA,
                                                 TERRA16_SOMBRA)

BLOCO = 16
LINHAS_DE_BLOCOS_CORRIGIDAS = 8   # a linha 8 (tronco e ponte) e colocada a mao: nao mexe no formato
LINHAS_DE_BLOCOS = 9
COLUNAS_DE_BLOCOS = 4


def _vizinhos8(g, x0, y0, x, y):
    for dy, dx in product((-1, 0, 1), (-1, 0, 1)):
        xx, yy = x + dx, y + dy
        if (dx or dy) and x0 <= xx < x0 + BLOCO and y0 <= yy < y0 + BLOCO:
            yield g[yy][xx]


def _desce_base(t):
    """Se a ultima linha esta vazia, desce o fundo 1 px (repete a linha 11)."""
    if all(c == "." for c in t[15]) and any(c != "." for c in t[14]):
        for y in range(15, 11, -1):
            t[y] = t[y - 1][:]


def _encosta_linha(t, novo, y):
    """O contorno da linha y encosta na borda do bloco (sem fresta de 1 px)."""
    cheios = [x for x in range(BLOCO) if t[y][x] != "."]
    if not cheios:
        return
    prox = [x for x in range(BLOCO) if y + 1 < BLOCO and t[y + 1][x] != "."]
    topo = y == 0 or not any(c != "." for c in t[y - 1])
    xl, xr = cheios[0], cheios[-1]
    if xl > 0 and not (topo and prox and prox[0] < xl):
        for k in range(xl - 1, 8):
            novo[y][k] = t[y][k + 1]
    if xr < 15 and not (topo and prox and prox[-1] > xr):
        for k in range(xr + 1, 7, -1):
            novo[y][k] = t[y][k - 1]


def _tira_sombra_lateral(t, y, xs, passo):
    """Tira a faixa de sombra colada no contorno lateral (era o "contorno duplo")."""
    r = t[y]
    if r[xs] != "a" or any(t[yy][xx] in "cd" for yy in (y - 1, y, y + 1)
                           for xx in (xs - 1, xs, xs + 1)
                           if 0 <= yy < BLOCO and 0 <= xx < BLOCO):
        return  # contorno da grama (ex.: curva do canto interno): fica
    run = []
    x = xs + passo
    while 0 <= x < BLOCO and r[x] in "jg" and len(run) < 2:
        run.append(x)
        x += passo
    if run and 0 <= x < BLOCO and r[x] == "n":
        for k in run:
            r[k] = "n"


def _corrige_bloco(g, tx, ty):
    x0, y0 = tx * BLOCO, ty * BLOCO
    t = [g[y0 + y][x0:x0 + BLOCO] for y in range(BLOCO)]
    _desce_base(t)
    novo = [r[:] for r in t]
    for y in range(BLOCO):
        _encosta_linha(t, novo, y)
    t = novo
    for y in range(BLOCO):
        cheios = [x for x in range(BLOCO) if t[y][x] != "."]
        if not cheios:
            continue
        for xs, passo in ((cheios[0], 1), (cheios[-1], -1)):
            _tira_sombra_lateral(t, y, xs, passo)
    for y in range(BLOCO):
        g[y0 + y][x0:x0 + BLOCO] = t[y]


def _cor_final(g, x0, y0, x, y):
    """Cor 'rrggbb' (ou None) do pixel (x, y) do bloco de canto (x0, y0)."""
    tx, ty = x0 // BLOCO, y0 // BLOCO
    idx = ty * COLUNAS_DE_BLOCOS + tx
    c = g[y][x]
    nova = LEGENDA_GRAMA[c]
    if idx == 0 or ty == 8 or c == ".":
        return nova
    if idx == 18 and c in "elm":      # pedrinha em cima da grama: cinza
        return {"e": PEDRA16[3], "l": PEDRA16[1], "m": PEDRA16[2]}[c]
    if idx == 20 and c in "glm":      # pedrinhas na terra: cinza
        return {"g": PEDRA16[0], "l": PEDRA16[1], "m": PEDRA16[2]}[c]
    if c in "hm":                      # petalas: branco
        return "ffffff"
    if c == "j" and any(v in "hm" for v in _vizinhos8(g, x0, y0, x, y)):
        return "feae34"                  # miolo da florzinha branca
    if c == "j" and any(v == "o" for v in _vizinhos8(g, x0, y0, x, y)):
        return nova                      # miolo da florzinha amarela
    if c == "n":
        return TERRA16
    if c in "jg":
        return TERRA16_SOMBRA
    if c == "a" and not any(v in "cdhmp" for v in _vizinhos8(g, x0, y0, x, y)):
        return TERRA16_BORDA             # contorno que so encosta em terra
    return nova


def _ponte(cor):
    """Ponte (bloco 35): contorno de cima liso e corda pendurada, presa nas pontas."""
    x0, y0 = 48, 128
    for x in range(x0, x0 + BLOCO):
        cor[(x, y0)] = "3e2731"
        cor[(x, y0 + 6)] = None
    for dx in range(BLOCO):
        dy = 5 if dx in (0, 15) else (6 if dx in (1, 2, 13, 14) else 7)
        cor[(x0 + dx, y0 + dy)] = TERRA16_SOMBRA


def corrige_grama(linhas):
    """Aplica as correcoes da revisao na folha aprovada; devolve {(x, y): 'rrggbb' ou None}."""
    g = [list(r) for r in linhas]
    for ty, tx in product(range(LINHAS_DE_BLOCOS_CORRIGIDAS), range(COLUNAS_DE_BLOCOS)):
        if (tx, ty) != (0, 0):  # bloco 0 (xadrez) nao e usado
            _corrige_bloco(g, tx, ty)
    cor = {}
    for ty, tx in product(range(LINHAS_DE_BLOCOS), range(COLUNAS_DE_BLOCOS)):
        x0, y0 = tx * BLOCO, ty * BLOCO
        for y, x in product(range(y0, y0 + BLOCO), range(x0, x0 + BLOCO)):
            cor[(x, y)] = _cor_final(g, x0, y0, x, y)
    _ponte(cor)
    return cor
