"""Conferencia do lote: so Endesga 32 com alfa 0/255, 16 quadros distintos por linha, tamanho
maximo das particulas, margem dos tufos e borda da libelula sem as cores do ceu."""
from itertools import product

from revisao_12_ambiente_partes.cores import BRANCO, CINZA_L, PALETA
from revisao_12_ambiente_partes.grade import get

# tamanho maximo de cada particula (lado maior, lado menor), contando o contorno
LIMITES = {"folha_verde": (6, 5), "folha_amarela": (6, 5), "pena": (6, 5),
           "pelo_laranja": (4, 4), "pelo_branco": (4, 4), "pedrinha": (4, 4)}
VIZINHOS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def confere(out):
    ok = True
    for arq, (im, linhas) in out.items():
        ok = _confere_cores(arq, im) and ok
        for nome, qs in linhas.items():
            ok = _confere_linha(arq, nome, qs) and ok
    return ok


def _confere_cores(arq, im):
    ok = True
    px = im.load()
    for y, x in product(range(im.size[1]), range(im.size[0])):
        p = px[x, y]
        if p[3] not in (0, 255) or (p[3] == 255 and p[:3] not in PALETA):
            print("  ERRO cor/alfa", arq, x, y, p)
            ok = False
    return ok


def _sem_deslocamento(q):
    """Desenho normalizado no canto: iguala quadros que so foram deslocados."""
    cel = [(x, y, p) for y, l in enumerate(q) for x, p in enumerate(l) if p is not None]
    if not cel:
        return ()
    mx = min(x for x, _, _ in cel)
    my = min(y for _, y, _ in cel)
    return tuple(sorted((x - mx, y - my, p) for x, y, p in cel))


def _confere_linha(arq, nome, qs):
    ok = True
    chaves = [tuple(tuple(l) for l in q) for q in qs]
    dist = len(set(chaves))
    dn = len(set(_sem_deslocamento(q) for q in qs))
    vazios = sum(1 for q in qs if all(p is None for l in q for p in l))
    marca = "ok" if dist == 16 else "REPETE"
    if dist < 16:
        ok = False
        rep = [i for i, k in enumerate(chaves) if chaves.index(k) != i]
        marca += " (quadros %s)" % rep
    print("  %-28s %-14s %2d distintos, %2d sem deslocamento %s%s" % (
        arq, nome, dist, dn, marca, "  VAZIO x%d" % vazios if vazios else ""))
    # tamanhos maximos (contando o contorno) e margens
    lim = LIMITES.get(nome)
    for i, q in enumerate(qs):
        ok = _confere_quadro(nome, i, q, lim) and ok
    return ok


def _confere_quadro(nome, i, q, lim):
    ok = True
    cel = [(x, y) for y, l in enumerate(q) for x, p in enumerate(l) if p is not None]
    if not cel:
        return ok
    w = max(x for x, _ in cel) - min(x for x, _ in cel) + 1
    h = max(y for _, y in cel) - min(y for _, y in cel) + 1
    if lim and (max(w, h) > lim[0] or min(w, h) > lim[1]):
        print("  ERRO tamanho", nome, "quadro", i, "%dx%d" % (w, h), "limite", lim)
        ok = False
    if nome.startswith("tufo") and any(x in (0, 7) for x, _ in cel):
        print("  ERRO margem", nome, "quadro", i, "encosta na coluna 0/7")
        ok = False
    if nome == "libelula":
        ok = _confere_borda_libelula(q, i, cel) and ok
    return ok


def _confere_borda_libelula(q, i, cel):
    """Nenhum pixel da borda (vizinho do vazio) pode ser c0cbdc/ffffff (cor do ceu)."""
    ok = True
    for (x, y) in cel:
        viz = [get(q, x + dx, y + dy) for dx, dy in VIZINHOS]
        if None in viz and q[y][x] in (CINZA_L, BRANCO):
            print("  ERRO libelula: borda clara no quadro", i, (x, y))
            ok = False
    return ok
