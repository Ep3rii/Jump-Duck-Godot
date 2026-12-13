"""Grade de pixels (lista de linhas, None = vazio) e as camadas com contorno de 1 px."""
from itertools import product

from revisao_08_cutscene_partes.cores import CONT_H

N = 16
V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def vazio(w, h):
    return [[None] * w for _ in range(h)]


def _anel(g, celulas, contorno, modo):
    h, w = len(g), len(g[0])
    for (x, y), (dx, dy) in product(celulas, V4):
        p = (x + dx, y + dy)
        if p in celulas or not (0 <= p[0] < w and 0 <= p[1] < h):
            continue
        if modo == "vazio" and g[p[1]][p[0]] is not None:
            continue
        g[p[1]][p[0]] = contorno


def pinta(g, celulas, contorno=None, modo="sobre"):
    """celulas: {(x, y): cor}. contorno: cor do anel de 1 px (4 vizinhos) em volta da camada.
    modo 'sobre' pinta o anel por cima do que houver (separa a camada da de tras); 'vazio' so
    pinta o anel onde nao ha nada (pernas que saem do corpo)."""
    h, w = len(g), len(g[0])
    if contorno is not None:
        _anel(g, celulas, contorno, modo)
    for (x, y), cor in celulas.items():
        if 0 <= x < w and 0 <= y < h:
            g[y][x] = cor


def mapa(linhas, cores, ox=0, oy=0):
    """Desenho em caracteres -> {(x, y): cor} (os caracteres fora de 'cores' sao vazio)."""
    return {(ox + x, oy + y): cores[ch]
            for y, s in enumerate(linhas) for x, ch in enumerate(s) if ch in cores}


def espelha(g):
    return [list(reversed(r)) for r in g]


def copia(g):
    return [list(r) for r in g]


def chave(g):
    return tuple(tuple(r) for r in g)


def distintos(qs):
    return len({chave(q) for q in qs})


def _componente(g, x0, y0, visto):
    """Vazio ligado a (x0, y0) (4 vizinhos); devolve os pixels e se encosta na borda."""
    h, w = len(g), len(g[0])
    comp, pilha, borda = [], [(x0, y0)], False
    visto.add((x0, y0))
    while pilha:
        x, y = pilha.pop()
        comp.append((x, y))
        if x in (0, w - 1) or y in (0, h - 1):
            borda = True
        novos = [n for n in ((x + dx, y + dy) for dx, dy in V4)
                 if 0 <= n[0] < w and 0 <= n[1] < h and n not in visto and g[n[1]][n[0]] is None]
        visto.update(novos)
        pilha.extend(novos)
    return comp, borda


def _preenche(g, comp):
    h, w = len(g), len(g[0])
    for x, y in comp:
        viz = [g[y + dy][x + dx] for dx, dy in V4 if 0 <= x + dx < w and 0 <= y + dy < h]
        viz = [v for v in viz if v is not None]
        g[y][x] = max(set(viz), key=viz.count) if viz else CONT_H


def tapa_furos(g, maximo=3):
    """Vazio cercado (nao ligado a borda) de ate 'maximo' px leva a cor mais comum dos vizinhos
    (vaos maiores ficam vazios: sao desenho, nao furo)."""
    h, w = len(g), len(g[0])
    visto = set()
    for y0, x0 in product(range(h), range(w)):
        if g[y0][x0] is not None or (x0, y0) in visto:
            continue
        comp, borda = _componente(g, x0, y0, visto)
        if borda or len(comp) > maximo:
            continue
        _preenche(g, comp)
