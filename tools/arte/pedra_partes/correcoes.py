"""Correcoes da revisao de 26/11/2026 na folha de pedra 16x16 (letras da legenda): rachaduras em
zigue-zague, variacoes 21-23 refeitas do tijolo liso, sem pixel claro solto e o volume de cada
pedra (fio de luz em cima/esquerda, sombra embaixo/direita)."""
from itertools import product

BLOCO = 16
COLUNAS_DE_BLOCOS = 4
PEDRA_L = ("e", "f", "g", "d", "b")   # rachadura e musgo contam como pedra no volume
RACHA_DA_LAJE = ((12, 1), (11, 2), (11, 3))  # desce ate o rejunte da linha 4
RACHA_DO_TIJOLO = ((10, 1), (11, 2), (11, 3), (12, 4))
MANCHA_DE_MUSGO = ((2, 4, "d"), (3, 4, "d"), (4, 4, "d"), (1, 5, "d"), (2, 5, "d"), (3, 5, "d"),
                   (4, 5, "d"), (5, 5, "d"), (2, 6, "d"), (3, 6, "d"), (4, 6, "d"), (5, 6, "b"),
                   (3, 7, "d"), (4, 7, "b"))


def _bloco(g, idx):
    x0, y0 = (idx % COLUNAS_DE_BLOCOS) * BLOCO, (idx // COLUNAS_DE_BLOCOS) * BLOCO
    return [g[y0 + y][x0:x0 + BLOCO] for y in range(BLOCO)]


def _poe(g, idx, t):
    x0, y0 = (idx % COLUNAS_DE_BLOCOS) * BLOCO, (idx // COLUNAS_DE_BLOCOS) * BLOCO
    for y in range(BLOCO):
        g[y0 + y][x0:x0 + BLOCO] = t[y]


def _pixels_por_bloco(altura, largura):
    """(x0, y0, x, y) de cada pixel, bloco a bloco (linha de blocos, bloco, linha, coluna)."""
    for ty, tx in product(range(altura // BLOCO), range(largura // BLOCO)):
        x0, y0 = tx * BLOCO, ty * BLOCO
        for y, x in product(range(y0, y0 + BLOCO), range(x0, x0 + BLOCO)):
            yield x0, y0, x, y


def _variacoes(g):
    """Rachaduras (marca provisoria "g", vira rejunte "c" depois do volume) partindo do bloco
    liso (laje 5 / tijolo 13) e as variacoes 21-23 refeitas a partir do tijolo liso 13 (a folha
    em texto tinha sobras soltas)."""
    laje = _bloco(g, 5)
    for (x, y) in RACHA_DA_LAJE:
        laje[y][x] = "g"
    _poe(g, 18, laje)
    tij = _bloco(g, 13)
    for (x, y) in RACHA_DO_TIJOLO:
        tij[y][x] = "g"
    _poe(g, 20, tij)
    _poe(g, 21, _bloco(g, 13))  # tijolo mais escuro: escurecido depois do volume
    musgo = _bloco(g, 13)
    for (x, y, ch) in MANCHA_DE_MUSGO:
        musgo[y][x] = ch
    _poe(g, 22, musgo)
    buraco = _bloco(g, 13)  # tijolo faltando: buraco no rejunte, sombra interna em cima/esquerda
    for y, x in product(range(0, 5), range(7, 15)):
        buraco[y][x] = "a" if (y == 0 or x == 7) else "c"
    _poe(g, 23, buraco)
    g[6 * BLOCO][15] = "a"  # bloco 24: quina de contorno em (15,0), espelho da (0,0) do bloco 11


def _apaga_pixel_claro_solto(g, x0, y0, x, y):
    """Pixel claro solto (sobra do fio de luz que sumiu na reducao): vira a cor dos vizinhos."""
    if g[y][x] != "f":
        return
    viz = [g[yy][xx] for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
           if x0 <= xx < x0 + BLOCO and y0 <= yy < y0 + BLOCO]
    esq = g[y][x - 1] if x > x0 else None
    dir_ = g[y][x + 1] if x < x0 + 15 else None
    if esq in ("a", "b") and dir_ in ("a", "b"):
        g[y][x] = esq  # ponto claro no meio do contorno de cima
        return
    if "f" in viz:
        return
    conta = {}
    for v in viz:
        if v not in (".", "a"):
            conta[v] = conta.get(v, 0) + 1
    g[y][x] = max(conta, key=lambda v: (conta[v], v == "e")) if conta else "e"


def _cor_do_tijolo_escuro(x, y):
    """Bloco 21: luz #8b9bb4 em cima e a esquerda, corpo #5a6988 e sombra de 1 px so na coluna
    da direita (embaixo fica corpo, para o tijolo nao se fundir ao rejunte)."""
    if x == 14 and y > 0:
        return "c"
    if y == 0 or x == 7:
        return "f"
    return "e"


def corrige_pedra(linhas):
    """Correcoes da revisao na folha 16x16; devolve a lista de linhas de letras corrigida."""
    g = [list(r) for r in linhas]
    _variacoes(g)
    for x0, y0, x, y in _pixels_por_bloco(len(g), len(g[0])):
        _apaga_pixel_claro_solto(g, x0, y0, x, y)
    volume(g)
    # bloco 22: o musgo e so uma camada sobre o tijolo liso; fora dele vale o volume do bloco 13
    # (contar musgo como pedra apagava luz/sombra em volta e deixava pixels de corpo soltos)
    for y, x in product(range(BLOCO), range(BLOCO)):
        if g[5 * 16 + y][32 + x] not in ("d", "b"):
            g[5 * 16 + y][32 + x] = g[3 * 16 + y][16 + x]
    # bloco 21: o tijolo de cima a direita (x 7-14, y 0-4) um tom abaixo
    for y, x in product(range(5), range(7, 15)):
        g[5 * 16 + y][16 + x] = _cor_do_tijolo_escuro(x, y)
    return ["".join(r) for r in g]


def _eh_pedra(src, x0, y0, x, y):
    if not (y0 <= y < y0 + BLOCO):
        return False
    xx = x0 + (x - x0) % BLOCO
    ch = src[y][xx]
    if xx != x and ch == "a":
        # a emenda caiu no contorno do lado aberto do PROPRIO bloco: o vizinho real
        # e o tijolo que continua, lido no bloco liso de miolo (13), mesma coluna
        ch = src[48 + y - y0][16 + xx - x0]
    return ch in PEDRA_L


def _tom_da_pedra(src, x0, y0, x, y):
    if not _eh_pedra(src, x0, y0, x, y + 1):
        return "e"
    if not _eh_pedra(src, x0, y0, x, y - 1):
        return "h"
    if not _eh_pedra(src, x0, y0, x + 1, y):
        return "e"
    if not _eh_pedra(src, x0, y0, x - 1, y):
        return "h"
    return "f"


def volume(g):
    """Cada pedra (area de "e"/"f" cercada de rejunte) ganha fio de luz em cima/esquerda e sombra
    embaixo/direita. A vizinhanca e lida dentro do bloco de 16, com a emenda horizontal (o tijolo
    que sai pela direita continua na esquerda do bloco vizinho). Rachadura e musgo contam como
    pedra, para nao criarem luz/sombra em volta deles."""
    lajes = {(x, y) for y, r in enumerate(g) for x, ch in enumerate(r) if ch == "f"}
    src = [r[:] for r in g]
    for x0, y0, x, y in _pixels_por_bloco(len(g), len(g[0])):
        if src[y][x] not in ("e", "f"):
            continue
        c = _tom_da_pedra(src, x0, y0, x, y)
        if (x, y) in lajes and c == "f":
            c = "h"  # laje do topo um tom acima do tijolo
        g[y][x] = c
    for r in g:
        for x in [x for x, ch in enumerate(r) if ch == "g"]:
            r[x] = "c"
