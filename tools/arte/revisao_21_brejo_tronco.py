"""Revisao de arte, lote 21 (BREJO): tronco boiando (plataforma da arena do jacare e do brejo).

Peca (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255):
  tronco_boiando.png  256x64: 4 linhas de 16 quadros de 16x16 (laco de 16, 16 desenhos
                      distintos). Cada quadro e um PEDACO de 16 px do tronco deitado na agua:
                        linha 0  ponta esquerda (corte do tronco com aneis e marola saindo)
                        linha 1  meio (casca com sulcos)
                        linha 2  ponta direita (espelho da 0)
                        linha 3  meio com musgo, no e uma orelha-de-pau na lateral (variacao)
                      A LINHA D'AGUA fica na linha 10 do quadro (= superficie da Agua): o tronco
                      ocupa as linhas 4..12 (9 px de grossura), as linhas 4..9 ficam fora d'agua
                      (casca c28569/b86f50/733e39 com sulcos 3e2731) e as 10..12 dentro (casca
                      afogada em 265c42 e contorno de baixo 193c3e). Contorno de cima e das pontas
                      3e2731 (madeira). O que mexe: a nata 3e8948 batendo na linha d'agua (anda
                      1 px por quadro, periodo 16), a marola saindo das pontas e o fiapo de musgo.
                      O balanco e o afundar (1-2 px) sao do script (scripts/objetos/tronco_boiando.gd).

Uso: python tools/arte/revisao_21_brejo_tronco.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_21_brejo_tronco.png
  --salvar: grava assets/sprites/arte/tronco_boiando.png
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
W = 10        # linha d'agua no quadro
TOPO = 4      # contorno de cima do tronco
FUNDO = 12    # contorno de baixo


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in ENDESGA32, h
    return t + (255,)


CONT = c("3e2731")
CONT_AGUA = c("193c3e")
LUZ = c("c28569")
CASCA = c("b86f50")
SOMBRA = c("733e39")
AFOGADO = c("265c42")
NATA = c("3e8948")
MUSGO = c("63c74d")
ANEL_CLARO = c("e4a672")
ANEL = c("c28569")
MIOLO = c("733e39")
COGU_PE = c("ead4aa")
COGU = c("c28569")


def grade():
    return [[None] * Q for _ in range(Q)]


def casca(x, y):
    """Cor da casca na linha y (coluna x so muda os sulcos)."""
    if y == TOPO:
        return CONT
    if y == 5:
        return LUZ if (x * 5) % 7 else CASCA
    if y == 6:
        return CASCA
    if y == 7:
        return SOMBRA if x % 6 in (1, 2) else CASCA
    if y == 8:
        return SOMBRA
    if y == 9:
        return CONT if x % 5 == 3 else SOMBRA
    if y == W:
        return AFOGADO
    if y == 11:
        return SOMBRA if (x % 2 == 0) else AFOGADO
    return CONT_AGUA  # y == FUNDO


def nata(g, f, x0, x1, fase=0):
    """Nata batendo na linha d'agua entre as colunas x0..x1 (anda +1 px/quadro)."""
    for x in range(x0, x1 + 1):
        k = (x - f + fase) % 16
        if k in (0, 1, 2, 9, 10):
            g[W][x] = NATA
        if k == 5:
            g[11][x] = NATA


def meio(f, musgo=False):
    g = grade()
    for x in range(Q):
        for y in range(TOPO, FUNDO + 1):
            g[y][x] = casca(x, y)
    nata(g, f, 0, Q - 1)
    if musgo:
        # tufo de musgo NO topo (nada acima da linha TOPO: o tronco fica na frente do pato, z -475,
        # e um pixel acima do solido cobriria os pes dele) e um fiapo que balanca
        for x in (6, 7, 8, 9):
            g[TOPO][x] = MUSGO if x != 8 else NATA
        for x in range(5, 11):
            g[TOPO + 1][x] = NATA
        sx = 9 + (1 if (f // 4) % 2 else 0)
        g[TOPO + 2][sx] = NATA
        g[TOPO + 3][sx] = AFOGADO
        g[TOPO + 2][6] = NATA
        # no da madeira
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            g[7 + dy][2 + dx] = CONT if (dx + dy) % 2 == 0 else SOMBRA
        g[7][3] = CASCA
        # orelha-de-pau (cogumelo de prateleira) na lateral do tronco, perto da ponta direita:
        # cresce de lado, dentro da silhueta, sem passar do topo
        g[6][11] = CONT
        g[6][12] = ANEL_CLARO
        g[6][13] = COGU
        g[6][14] = CONT
        g[7][11] = CONT
        g[7][12] = COGU_PE
        g[7][13] = COGU
        g[7][14] = CONT
        g[8][12] = CONT
        g[8][13] = CONT
    return g


# elipse do corte da ponta (centro e raios, em px do quadro)
PONTA_CX, PONTA_CY, PONTA_RX, PONTA_RY = 5.0, 8.0, 2.6, 4.6


def _cor_aneis(x, y, d):
    """Cor do corte (aneis da madeira) a distancia d do centro; abaixo da agua, afogado."""
    if d > 0.82:
        cor = CONT if y < W + 1 else CONT_AGUA
    elif d > 0.55:
        cor = ANEL_CLARO
    elif d > 0.28:
        cor = ANEL
    else:
        cor = MIOLO
    if y >= W and cor not in (CONT, CONT_AGUA):
        cor = AFOGADO if (x + y) % 2 else SOMBRA
    return cor


def _cor_ponta(x, y):
    """Cor do pixel (x, y) da ponta esquerda, ou None fora da silhueta do corte."""
    dx, dy = (x - PONTA_CX) / PONTA_RX, (y - PONTA_CY) / PONTA_RY
    d = math.sqrt(dx * dx + dy * dy)
    if x <= PONTA_CX:
        return None if d > 1.12 else _cor_aneis(x, y, d)
    if d <= 1.12 and d > 0.82 and y in (TOPO + 1, FUNDO - 1):
        return CONT if y < W else CONT_AGUA
    return casca(x, y)


def _marola_ponta(g, f):
    """Marola saindo da ponta para a esquerda: dois aneis que andam e somem (fases opostas)."""
    for fase in (0, 8):
        k = (f + fase) % 16
        x = 2 - k // 4
        if x >= 0:
            g[W][x] = NATA
        if x >= 0 and k < 8 and x - 1 >= 0:
            g[W][x - 1] = NATA
        if k in (2, 3, 10, 11):
            g[W + 1][max(0, x)] = NATA


def ponta_esquerda(f):
    g = grade()
    for y, x in itertools.product(range(TOPO, FUNDO + 1), range(3, Q)):
        cor = _cor_ponta(x, y)
        if cor is not None:
            g[y][x] = cor
    nata(g, f, 6, Q - 1)
    _marola_ponta(g, f)
    return g


def espelha(g):
    return [list(reversed(r)) for r in g]


def tira(quadros):
    im = Image.new("RGBA", (Q * len(quadros), Q), (0, 0, 0, 0))
    px = im.load()
    for (i, g), y, x in itertools.product(enumerate(quadros), range(Q), range(Q)):
        if g[y][x] is not None:
            px[i * Q + x, y] = g[y][x]
    return im


def pecas():
    linhas = [
        [ponta_esquerda(f) for f in range(N)],
        [meio(f) for f in range(N)],
        [espelha(ponta_esquerda((f + 5) % N)) for f in range(N)],
        [meio(f, musgo=True) for f in range(N)],
    ]
    return linhas


def distintos(qs):
    return len({tuple(tuple(r) for r in g) for g in qs})


def main():
    linhas = pecas()
    for i, qs in enumerate(linhas):
        d = distintos(qs)
        print("linha %d: %d desenhos distintos" % (i, d))
        assert d == N
    folha = Image.new("RGBA", (Q * N, Q * 4), (0, 0, 0, 0))
    for i, qs in enumerate(linhas):
        folha.paste(tira(qs), (0, i * Q))
    # previa: troncos de 2, 3 e 4 blocos em cima de uma faixa de agua do brejo
    agua = os.path.join(ARTE, "agua_brejo.png")
    cena = Image.new("RGBA", (Q * 16, Q * 3), (90, 105, 136, 255))
    if os.path.exists(agua):
        sup = Image.open(agua).convert("RGBA")
        for i in range(16):
            q = sup.crop(((i * 4 % 16) * Q, 0, (i * 4 % 16) * Q + Q, Q))
            cena.alpha_composite(q, (i * Q, Q + W))
            cena.paste((25, 60, 62, 255), (i * Q, 2 * Q + W, i * Q + Q, 3 * Q))
    x = 1
    for n, f in ((2, 0), (3, 4), (4, 9)):
        for k in range(n):
            lin = 0 if k == 0 else (2 if k == n - 1 else (3 if (k == 1 and n == 4) else 1))
            q = folha.crop((((f + k * 5) % N) * Q, lin * Q, ((f + k * 5) % N) * Q + Q, lin * Q + Q))
            cena.alpha_composite(q, ((x + k) * Q, Q))
        x += n + 1
    z = 5
    prev = Image.new("RGBA", (max(folha.width, cena.width), folha.height + cena.height + 8), (40, 40, 40, 255))
    prev.alpha_composite(folha, (0, 0))
    prev.alpha_composite(cena, (0, folha.height + 8))
    prev.resize((prev.width * z, prev.height * z), Image.NEAREST).save(
        os.path.join(OUT, "revisao_21_brejo_tronco.png"))
    if "--salvar" in sys.argv:
        folha.save(os.path.join(ARTE, "tronco_boiando.png"))
        print("gravado tronco_boiando.png")


if __name__ == "__main__":
    main()
