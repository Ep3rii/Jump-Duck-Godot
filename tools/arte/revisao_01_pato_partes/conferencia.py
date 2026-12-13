"""Conferencia de cada tira: paleta, desenhos distintos e contorno na beirada."""
from PIL import Image

from revisao_01_pato_partes.catalogo import grade
from revisao_01_pato_partes.cores import A, N, PAL, S, V4
from revisao_01_pato_partes.grade16 import celulas_cheias

MINIMO_DISTINTOS = 15
MINIMO_CONTORNO_PCT = 60


def para_img(qs):
    im = Image.new("RGBA", (S * len(qs), S), (0, 0, 0, 0))
    px = im.load()
    for i, q in enumerate(qs):
        for x, y in celulas_cheias(q):
            px[i * S + x, y] = q[y][x]
    return im


def _forma(q):
    """O desenho recortado no seu retangulo (iguais e so deslocados contam como um)."""
    ys = [y for y in range(S) if any(q[y][x] is not None for x in range(S))]
    xs = [x for x in range(S) if any(q[y][x] is not None for y in range(S))]
    return tuple(tuple(q[y][min(xs):max(xs) + 1]) for y in range(min(ys), max(ys) + 1))


def _na_beirada(q, x, y):
    return any(not (0 <= x + dx < S and 0 <= y + dy < S) or q[y + dy][x + dx] is None for dx, dy in V4)


def confere(nome, qs):
    """Paleta, alfa e desenhos distintos (iguais e so deslocados)."""
    prob = ["fora da paleta %s" % (p,) for q in qs for r in q for p in r if p is not None and p not in PAL]
    dist = len({tuple(tuple(r) for r in q) for q in qs})
    formas = len({_forma(q) for q in qs})
    beirada = [q[y][x] for q in qs for x, y in celulas_cheias(q) if _na_beirada(q, x, y)]
    tot = len(beirada)
    na = sum(1 for cor in beirada if cor == A)
    return dist, formas, (100 * na // max(1, tot)), sorted(set(prob))[:3]


def tira_conferida(nome, fn):
    """Gera a tira, imprime a conferencia e devolve (imagem, aprovada)."""
    qs = grade(fn())
    assert len(qs) == N, (nome, len(qs))
    dist, formas, beir, prob = confere(nome, qs)
    aprovada = dist >= MINIMO_DISTINTOS and formas >= MINIMO_DISTINTOS and beir >= MINIMO_CONTORNO_PCT \
        and not prob
    flag = "" if aprovada else "  <-- REVER"
    print("%-26s %2d quadros, %2d distintos, %2d sem deslocamento, contorno %d%% %s%s" % (
        nome, len(qs), dist, formas, beir, " ".join(prob), flag))
    return para_img(qs), aprovada
