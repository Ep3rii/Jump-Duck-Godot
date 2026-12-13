"""Revisao de arte, lote 20 (BREJO): agua turva do brejo (variante da agua do lago, lote 7).

Pecas (16x16 por quadro, 16 quadros em tira de 256x16, 1 px do arquivo = 1 px do jogo; o mesmo
formato de agua.png / agua_corpo.png, para scripts/cenario/agua.gd trocar so o nome):
  agua_brejo.png        superficie parada e turva: onda baixa (o topo varia so entre as linhas
                        0 e 1), linha de nata 3e8948 em cima, verde-oliva 265c42 embaixo e a
                        passagem em dither para o 193c3e do corpo nas linhas 10-15 (a linha 15 e
                        toda 193c3e e emenda com o corpo). Boiando: lentilha-d'agua (pontinhos
                        63c74d/3e8948 em ilhas) andando 1 px por quadro para a direita (periodo
                        16: ladrilha e fecha o laco) e uma bolha 8b9bb4 que estoura na superficie
                        (sobe, vira anel, some) com fase propria. As folhas boiando sao outra peca
                        (folhas_agua.png, revisao_23_brejo_decoracao.py), que a agua.gd espalha
                        por cima em alguns tiles (a tira repete em todo tile; folha nela ficava
                        enfileirada).
  agua_brejo_corpo.png  corpo turvo: fundo 193c3e com nuvens de lodo 265c42 que ondulam
                        devagar (ladrilha nos 4 lados), uma bolha subindo (5a6988 com brilho
                        8b9bb4, 1 px por quadro) na metade do laco e grumos de lodo afundando.
Cores so da Endesga 32. Textura que emenda: sem contorno.

Uso: python tools/arte/revisao_20_brejo_agua.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_20_brejo_agua.png
  --salvar: grava os dois PNGs 1:1 com PIL.
"""
import itertools
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.paleta import ENDESGA32  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)

N = 16
Q = 16
TAU = 2 * math.pi


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in ENDESGA32, h
    return t + (255,)


NATA = c("3e8948")     # nata da superficie / lentilha escura
LENTILHA = c("63c74d")  # lentilha clara
OLIVA = c("265c42")    # agua perto da superficie / lodo do corpo
FUNDA = c("193c3e")    # agua funda
FOLHA = c("c28569")
FOLHA_SOMBRA = c("733e39")
BOLHA = c("8b9bb4")
BOLHA_ESC = c("5a6988")
VAZIO = None


def grade(cor=VAZIO):
    return [[cor] * Q for _ in range(Q)]


def topo(x, f):
    """Agua quase parada: o topo fica na linha 0 ou 1 (onda longa e baixa, anda 1 px/quadro)."""
    return 0 if math.sin(TAU * (x - f) / 16.0) > -0.2 else 1


# ilhas de lentilha no tile (x, dy): andam +1 px por quadro (periodo 16)
LENTILHAS = [(0, 0), (1, 0), (2, 1), (3, 0), (7, 1), (8, 0), (9, 0), (12, 0), (13, 1)]


def _bolha_superficie(g, f):
    """Bolha: sobe pelas linhas 9..3 (quadros 0-6), estoura em anel (7-8) e some."""
    k = f % N
    bx = 5
    if k < 7:
        by = 9 - k
        g[by][bx] = BOLHA
        if k > 2:
            g[by][bx + 1] = BOLHA_ESC
    elif k in (7, 8):
        t = topo(bx, f)
        for dx in (-1, 1) if k == 7 else (-2, 2):
            g[t][(bx + dx) % Q] = BOLHA
    elif k == 9:
        g[topo(bx, f)][bx] = BOLHA_ESC


def _passagem_funda(g):
    """Passagem para a agua funda em dither ordenado (fixa: emenda nos lados e no corpo)."""
    for x in range(Q):
        if x % 4 == 1:
            g[10][x] = FUNDA
        if x % 2 == 0:
            g[11][x] = FUNDA
        if x % 4 != 3:
            g[12][x] = FUNDA
        if x % 2 == 1 or x % 4 == 0:
            g[13][x] = FUNDA
        g[14][x] = FUNDA if x % 8 != 6 else OLIVA
        g[15][x] = FUNDA


def superficie(f):
    g = grade()
    for x in range(Q):
        t = topo(x, f)
        for y in range(t, Q):
            g[y][x] = OLIVA
        g[t][x] = NATA
    # lentilha-d'agua boiando (por cima da nata, acompanhando o topo)
    for x0, dy in LENTILHAS:
        x = (x0 + f) % Q
        t = topo(x, f)
        g[t + dy][x] = LENTILHA if (x0 + dy) % 3 else NATA
        if dy == 0 and x0 % 4 == 0:
            g[t + 1][x] = NATA  # sombrinha da ilha
    # marola escura curta
    for x in range(Q):
        if (x + 2 * f) % 16 < 3:
            g[4][x] = NATA
    _bolha_superficie(g, f)
    _passagem_funda(g)
    return g


def _nuvem_lodo(g, f, y0, fase, sentido, comp):
    """Traco 265c42 que ondula (periodo 16 em x, y e tempo)."""
    n = comp + int(round(1.4 * math.sin(TAU * (f + fase) / 16.0)))
    x0 = (sentido * f + fase) % Q
    for i in range(n):
        x = (x0 + i) % Q
        dy = int(round(math.sin(TAU * (x + f) / 8.0 + fase)))
        g[(y0 + dy) % Q][x] = OLIVA
        if i % 3 == 1:
            g[(y0 + dy + 1) % Q][x] = OLIVA


def corpo(f):
    g = grade(FUNDA)
    # nuvens de lodo
    for y0, fase, sentido, comp in ((4, 0, 1, 6), (12, 8, -1, 5)):
        _nuvem_lodo(g, f, y0, fase, sentido, comp)
    # uma bolha subindo 1 px por quadro na metade do laco (some na outra metade; os tiles
    # vizinhos estao em outra fase, entao sempre ha alguma subindo pelo brejo)
    if f < 8:
        by = 13 - f
        x = 10 + (1 if (f // 4) % 2 else 0)
        g[by][x] = BOLHA_ESC
        if f >= 4:
            g[by - 1][x] = BOLHA
    # grumos de lodo afundando devagar (1 px a cada 2 quadros: 8 px no laco, dois por tile)
    for gx, fase in ((7, 0), (15, 8)):
        gy = (f // 2 + fase) % Q
        g[gy][gx] = OLIVA
        g[(gy + 8) % Q][(gx + 4) % Q] = OLIVA
    return g


def para_img(g):
    im = Image.new("RGBA", (Q, Q), (0, 0, 0, 0))
    px = im.load()
    for y, x in itertools.product(range(Q), range(Q)):
        if g[y][x] is not VAZIO:
            px[x, y] = g[y][x]
    return im


def tira(quadros):
    im = Image.new("RGBA", (Q * len(quadros), Q), (0, 0, 0, 0))
    for i, g in enumerate(quadros):
        im.paste(para_img(g), (i * Q, 0))
    return im


def distintos(quadros):
    return len({tuple(tuple(r) for r in g) for g in quadros})


def brejo_mock(sup, cor, f, tw=6, th=4, ceu=(90, 105, 136, 255)):
    im = Image.new("RGBA", (tw * Q, th * Q + 8), ceu)
    for i in range(tw):
        for j in range(1, th):
            im.paste(para_img(cor[(f + i * 5 + j * 3) % N]), (i * Q, 8 + j * Q))
        s = para_img(sup[(f + i * 4) % N])
        im.paste(s, (i * Q, 8), s)
    return im


def main():
    sup = [superficie(f) for f in range(N)]
    cor = [corpo(f) for f in range(N)]
    for nome, qs in (("agua_brejo", sup), ("agua_brejo_corpo", cor)):
        d = distintos(qs)
        print("%-17s %d desenhos distintos em %d quadros" % (nome, d, len(qs)))
        assert d == N, nome
    z = 5
    linhas = [tira(sup), tira(cor)] + [brejo_mock(sup, cor, f) for f in (0, 5, 10)]
    w = max(i.width for i in linhas)
    h = sum(i.height + 4 for i in linhas)
    prev = Image.new("RGBA", (w, h), (40, 40, 40, 255))
    y = 0
    for i in linhas:
        prev.paste(i, (0, y), i)
        y += i.height + 4
    prev.resize((w * z, h * z), Image.NEAREST).save(os.path.join(OUT, "revisao_20_brejo_agua.png"))
    if "--salvar" in sys.argv:
        tira(sup).save(os.path.join(ARTE, "agua_brejo.png"))
        tira(cor).save(os.path.join(ARTE, "agua_brejo_corpo.png"))
        print("gravados agua_brejo.png e agua_brejo_corpo.png")


if __name__ == "__main__":
    main()
