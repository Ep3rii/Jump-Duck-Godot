"""Retoque em 16x16 das pecas do cenario.py.

Algumas pecas precisam de retoque DEPOIS da reducao 2x (o contorno refeito cria frestas e
pixels soltos). em16() faz a mesma conversao do save() (reduz2 + paleta) e devolve tambem a
cor final de cada cor de origem; amplia2() devolve a peca retocada na grade de 32 como
ampliacao 2x exata, que o save() so amostra (e a paleta deixa igual: ja e Endesga 32)."""
from itertools import product

from pixelkit.canvas import Canvas
from pixelkit.paleta import mapa_paleta

VIZINHOS_4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def em16(cv, fw=None, fh=None, emenda=False):
    r = cv.reduz2(fw, fh, emenda)
    conta = {}
    for c in (c for row in r.px for c in row if c is not None):
        conta[c[:3]] = conta.get(c[:3], 0) + 1
    m = mapa_paleta(list(conta), conta)
    out = Canvas(r.w, r.h)
    for y, x in product(range(r.h), range(r.w)):
        c = r.px[y][x]
        out.px[y][x] = None if c is None else m[c[:3]]
    return out, (lambda c: m.get(c[:3]))


def amplia2(cv16):
    big = Canvas(cv16.w * 2, cv16.h * 2)
    big.blit(cv16, 0, 0, 2)
    return big


def _vizinhos_8(a, b):
    return [(a + dx, b + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]


def _expande(cv, cor, ponto, visto, pilha, borda):
    """Empilha os vizinhos da mesma cor ainda nao vistos; anota as outras cores (a borda)."""
    for nx, ny in _vizinhos_8(*ponto):
        c = cv.get(nx, ny)
        if c != cor:
            borda.add(c)
        elif (nx, ny) not in visto:
            visto.add((nx, ny))
            pilha.append((nx, ny))


def _componente(cv, cor, inicio, visto):
    comp, pilha, borda = [], [inicio], set()
    visto.add(inicio)
    while pilha:
        ponto = pilha.pop()
        comp.append(ponto)
        _expande(cv, cor, ponto, visto, pilha, borda)
    return comp, borda


def _pinta(cv, pontos, cor):
    for a, b in pontos:
        cv.px[b][a] = cor


def ilhas(cv, cor, max_px, viz_ok, troca):
    """Componentes (8-vizinhanca) da cor 'cor' com ate max_px pixels, cercados so por cores de
    viz_ok, viram 'troca' (cacos que a reducao deixou soltos)."""
    visto = set()
    for y, x in product(range(cv.h), range(cv.w)):
        if cv.px[y][x] != cor or (x, y) in visto:
            continue
        comp, borda = _componente(cv, cor, (x, y), visto)
        if len(comp) <= max_px and borda and borda <= set(viz_ok):
            _pinta(cv, comp, troca)


def _passada_brilho(cv, luz, som, esc):
    mudou = False
    for y, x in product(range(cv.h), range(cv.w)):
        if cv.px[y][x] != luz:
            continue
        viz = [cv.get(x + dx, y + dy) for dx, dy in VIZINHOS_4]
        if viz.count(luz) <= 1 and som in viz and all(v in (luz, som, esc) for v in viz):
            cv.px[y][x] = som
            mudou = True
    return mudou


def brilho_solto(cv, luz, som, esc):
    """Pixel claro com no maximo 1 vizinho claro (4-viz.), encostado na sombra e cercado so
    por sombra/contorno vira sombra; repete ate parar."""
    while _passada_brilho(cv, luz, som, esc):
        pass
