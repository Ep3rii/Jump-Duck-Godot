"""Portais de fim de fase: no lugar da bandeira, cada fase termina numa arte do PROXIMO cenario.
O pato caminha sozinho ate o meio do portal e some ali (a abertura escura no centro, de uns
20 px de largura x 28 de altura a partir do chao).
Desenhado direto em pixels do jogo (1 px do arquivo = 1 px do jogo), so com as 32 cores da
Endesga 32, contorno escuro de 1 px em volta de cada camada e luz vindo de cima/esquerda.
Cada peca e montada por CAMADAS (mascara de pixels -> material). Material com rampa
(claro, medio, escuro) ganha a luz sozinho: borda de cima e da esquerda clara, de baixo e da
direita escura (vizinhos da mesma parte). Depois vem o detalhe pintado por cima (tijolos,
tabuas, folhas) e o que anima.
Todos: 16 quadros de 64x64 (tira 1024x64), origem no centro de baixo (a ultima linha encosta
no chao), laco suave.
  portal_caminho    fim da fazenda: arco de madeira rustico sobre a estradinha, placa de seta
  portal_lago       fim do caminho: entrada do pier entre juncos, agua brilhando, vitorias-regias
  portal_pantano    fim do lago: arvores mortas em arco, musgo pendurado, vaga-lumes
  portal_torre      fim do pantano: base da torre do Rei Gaviao, portao aberto e estandartes
  portal_trono      fim do corredor do rei: porta dupla real entreaberta, tochas
  portal_escadaria  fim da sala do trono: arco de pedra com escada em caracol, tocha
  portal_vento      fim da escadaria: sacada em arco aberta para o ceu, cortinas ao vento
  portal_poco       fim do vento forte: arco escuro para o poco alto, cipos, poeira na luz
  portal_topo       fim do poco: escada final para o arco de luz dourada (raios pulsando)
Uso: python tools/arte/portais.py [--salvar]
  previa: tools/arte/saida/portais.png (folha ampliada) e tools/arte/saida/portais_<nome>.gif
  tiras 1:1: tools/arte/saida/portais/<nome>.png
  --salvar: grava as tiras 1:1 em assets/sprites/arte/cenario/<nome>.png (PIL direto)"""
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.canvas import Canvas  # noqa: E402
from pixelkit.gif import save_gif  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
CENARIO = os.path.join(ROOT, "assets", "sprites", "arte", "cenario")
OUT = os.path.join(HERE, "saida")
OUT_TIRAS = os.path.join(OUT, "portais")
N = 16          # quadros por animacao (a exigencia e 15 ou mais)
W = H = 64      # tamanho de cada quadro
TAU = 2 * math.pi

PALETA = [
    "be4a2f", "d77643", "ead4aa", "e4a672", "b86f50", "733e39", "3e2731", "a22633",
    "e43b44", "f77622", "feae34", "fee761", "63c74d", "3e8948", "265c42", "193c3e",
    "124e89", "0099db", "2ce8f5", "ffffff", "c0cbdc", "8b9bb4", "5a6988", "3a4466",
    "262b44", "181425", "ff0044", "68386c", "b55088", "f6757a", "e8b796", "c28569"]
PAL = set(PALETA)
assert len(PAL) == 32

# ---------------------------------------------------------------- cores (todas da Endesga 32)
PRETO = "181425"                                    # o mais escuro (fundo das aberturas)
NOITE, NOITE_L = "262b44", "3a4466"
PEDRA = ("c0cbdc", "8b9bb4", "5a6988")              # pedra clara (tileset_pedra)
REJUNTE = "3a4466"
PEDRA_ESC = ("8b9bb4", "5a6988", "3a4466")          # pedra na sombra / gasta
CONT = "3e2731"                                     # contorno da madeira / tinta escura
MAD = ("c28569", "b86f50", "733e39")                # a mesma madeira da cerca
MAD_CLARA = ("e4a672", "c28569", "b86f50")
FOLHA_CONT = "193c3e"
VERDE = ("63c74d", "3e8948", "265c42")
VERDE_ESC = ("3e8948", "265c42", "193c3e")
TERRA = ("c28569", "b86f50", "733e39")
AGUA = ("2ce8f5", "0099db", "124e89")
VERM = ("f6757a", "e43b44", "a22633")
OURO = ("fee761", "feae34", "f77622")
FERRO = ("5a6988", "3a4466", "262b44")
MORTO = ("8b9bb4", "5a6988", "3a4466")              # madeira morta acinzentada do pantano


def onda(t, fase=0.0, voltas=1):
    """Seno do laco: t vai de 0 a 1 ao longo dos 16 quadros."""
    return math.sin(TAU * (voltas * t + fase))


# ---------------------------------------------------------------- mascaras (conjuntos de pixels)
def retangulo(x0, y0, x1, y1):
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


def elipse(cx, cy, rx, ry):
    m = set()
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                m.add((x, y))
    return m


def poligono(pts):
    m = set()
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        yc = y + 0.5
        xs = []
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            if (y0 <= yc < y1) or (y1 <= yc < y0):
                xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            for x in range(int(math.ceil(a - 0.5)), int(math.floor(b - 0.5)) + 1):
                m.add((x, y))
    return m


def arco(x0, x1, ytop, ybot, ry=None):
    """Retangulo de x0..x1 com o topo em meia elipse (ry = altura da curva)."""
    rx = (x1 - x0 + 1) / 2.0
    cx = x0 + rx - 0.5
    ry = ry or rx
    cy = ytop + ry - 0.5
    m = set()
    for y in range(ytop, ybot + 1):
        for x in range(x0, x1 + 1):
            if y >= cy or ((x - cx) / rx) ** 2 + ((y - cy) / (ry + 0.3)) ** 2 <= 1.0:
                m.add((x, y))
    return m


def linha(x0, y0, x1, y1):
    m = set()
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        m.add((round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)))
    return m


def grossa(pts, r):
    """Linha grossa ao longo dos pontos (r = meia largura)."""
    m = set()
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for (x, y) in linha(x0, y0, x1, y1):
            m |= elipse(x, y, r + 0.01, r + 0.01) if r >= 1 else {(x, y)}
    return m


def desloca(m, dx, dy=0):
    return {(x + dx, y + dy) for (x, y) in m}


# ---------------------------------------------------------------- quadro e camadas
def vazio():
    return [[None] * W for _ in range(H)]


def put(q, x, y, cor):
    if 0 <= x < W and 0 <= y < H and cor:
        q[y][x] = cor


def put_sobre(q, x, y, cor):
    """So pinta onde ja tem algo (detalhe dentro da silhueta)."""
    if 0 <= x < W and 0 <= y < H and q[y][x] is not None:
        q[y][x] = cor


class Cam:
    """Camada: pixels -> (parte, material). Material = cor fixa ou rampa (claro, medio, escuro).
    pinta(): contorno de 1 px em volta da silhueta inteira (4-vizinhanca) e luz automatica."""

    def __init__(self, contorno=CONT):
        self.px = {}
        self.contorno = contorno

    def add(self, mask, mat, parte=0):
        for p in mask:
            self.px[p] = (parte, mat)
        return self

    def tira(self, mask):
        for p in mask:
            self.px.pop(p, None)
        return self

    def pinta(self, q):
        px = self.px
        if self.contorno:
            for (x, y) in px:
                for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (x + ox, y + oy) not in px:
                        put(q, x + ox, y + oy, self.contorno)
        for (x, y), (parte, mat) in px.items():
            if isinstance(mat, tuple):
                def mesma(ax, ay):
                    v = px.get((ax, ay))
                    return v is not None and v[0] == parte
                if not mesma(x, y - 1):
                    cor = mat[0]
                elif not mesma(x, y + 1) or not mesma(x + 1, y):
                    cor = mat[2]
                elif not mesma(x - 1, y):
                    cor = mat[0]
                else:
                    cor = mat[1]
            else:
                cor = mat
            put(q, x, y, cor)
        return self


def _hash(x, y, s=0):
    return ((x * 73856093) ^ (y * 19349663) ^ (s * 83492791)) & 0xFFFF


def tijolos(q, mask, ox=0, oy=0, bw=8, bh=4, cores=PEDRA, rejunte=REJUNTE, sombra_x=None):
    """Pinta tijolos (como o tileset_pedra) dentro da mascara, por cima da camada ja pintada.
    sombra_x: a partir desta coluna os tijolos ficam um tom mais escuros (lado da sombra)."""
    claro, medio, escuro = cores
    for (x, y) in mask:
        r, ry = divmod(y - oy, bh)
        off = (r % 2) * (bw // 2)
        bx, cx = divmod(x - ox + off, bw)
        if ry == bh - 1 or cx == bw - 1:
            cor = rejunte
        elif ry == 0:
            cor = claro
        elif ry == bh - 2 or cx == bw - 2:
            cor = escuro
        else:
            cor = medio
            if _hash(bx, r) % 7 == 0:       # um tijolo ou outro mais gasto
                cor = escuro if (x + y) % 2 else medio
        if sombra_x is not None and x >= sombra_x and cor != rejunte:
            cor = {claro: medio, medio: escuro}.get(cor, cor)
        put(q, x, y, cor)


def aduelas(q, mask, cx, cy, n=11, cores=PEDRA, rejunte=REJUNTE):
    """Pedras em leque de um arco (aduelas) em volta do centro (cx, cy)."""
    dmin = min(math.hypot(x - cx, y - cy) for (x, y) in mask)
    for (x, y) in mask:
        ang = math.atan2(y - cy, x - cx)            # -pi..0 em cima
        k = (ang + math.pi) / math.pi * n
        frac = k - math.floor(k)
        if frac < 1.0 / max(3, 14 - n) and y < cy:
            cor = rejunte
        else:
            d = math.hypot(x - cx, y - cy)
            fora = d > dmin + 1.5
            if x < cx - 2:
                cor = cores[0] if fora or frac < 0.4 else cores[1]
            elif x > cx + 2:
                cor = cores[1] if frac < 0.45 else cores[2]
            else:
                cor = cores[0] if fora else cores[1]
        put(q, x, y, cor)


def chao_grama(q, x0, x1, tufos=True, verde=VERDE, terra=True):
    """Faixa de grama de 4 px na base (y 60..63) com tufos em cima."""
    m = retangulo(x0, 60, x1, 63)
    if tufos:
        for x in range(x0 + 1, x1, 3):
            if _hash(x, 1) % 3:
                m.add((x, 59))
                if _hash(x, 2) % 4 == 0:
                    m.add((x, 58))
    Cam(FOLHA_CONT).add(m, verde).pinta(q)
    if terra:
        for x in range(x0, x1 + 1):
            put(q, x, 63, "733e39")
            if _hash(x, 5) % 3 == 0:
                put(q, x, 62, "733e39")


def chao_pedra(q, x0, x1, y0=61):
    """Laje de pedra na base (degrau de soleira)."""
    m = retangulo(x0, y0, x1, 63)
    Cam(PRETO).add(m, PEDRA).pinta(q)
    for x in range(x0, x1 + 1):
        if (x - x0) % 10 == 9:
            for y in range(y0 + 1, 64):
                put(q, x, y, REJUNTE)


def chama(q, cx, by, t, fase=0.0, alto=6):
    """Chama de tocha tremulando: base em (cx, by), sobe uns 'alto' px."""
    h = alto + round(1.2 * onda(t, fase, 2) + 0.6 * onda(t, fase * 1.7 + 0.3, 3))
    sway = round(0.9 * onda(t, fase + 0.25, 1))
    m, nucleo, miolo = set(), set(), set()
    for i in range(h):
        y = by - i
        frac = i / max(1, h - 1)
        meia = 1.6 * (1 - frac) ** 0.7 + 0.2
        dx = sway * frac
        for x in range(cx - 3, cx + 4):
            d = abs(x + 0.5 - (cx + 0.5 + dx))
            if d <= meia:
                m.add((x, y))
                if d <= meia - 1.0 and frac < 0.65:
                    miolo.add((x, y))
                if d <= 0.5 and frac < 0.35:
                    nucleo.add((x, y))
    Cam(CONT).add(m, "f77622").pinta(q)
    for (x, y) in m:
        if y == min(yy for _, yy in m):
            put(q, x, y, "be4a2f")
    for (x, y) in miolo:
        put(q, x, y, "feae34")
    for (x, y) in nucleo:
        put(q, x, y, "fee761")


def tocha_parede(q, cx, y_suporte, t, fase=0.0):
    """Tocha presa na parede: suporte de ferro, cabo de madeira e chama em cima."""
    Cam(PRETO).add(retangulo(cx - 2, y_suporte, cx + 2, y_suporte + 1), FERRO) \
        .add(retangulo(cx - 1, y_suporte + 2, cx + 1, y_suporte + 2), FERRO).pinta(q)
    Cam(CONT).add(retangulo(cx - 1, y_suporte - 6, cx, y_suporte - 1), MAD).pinta(q)
    Cam(CONT).add(retangulo(cx - 2, y_suporte - 8, cx + 1, y_suporte - 6), ("5a6988", "3a4466", "262b44")).pinta(q)
    chama(q, cx, y_suporte - 9, t, fase)


GAVIAO = [  # emblema do gaviao (asas abertas, cabeca no meio), 7x6
    "#.....#",
    "##.#.##",
    ".#####.",
    "..###..",
    "...#...",
    "..#.#..",
]


def emblema(q, x0, y0, cor, sombra=None, mapa=GAVIAO, dx_linha=None):
    for j, row in enumerate(mapa):
        dx = dx_linha(y0 + j) if dx_linha else 0
        for i, ch in enumerate(row):
            if ch == "#":
                put(q, x0 + i + dx, y0 + j, cor)
                if sombra and (j + 1 >= len(mapa) or mapa[j + 1][i] != "#") and y0 + j + 1 < H:
                    if 0 <= x0 + i + dx < W and q[y0 + j + 1][x0 + i + dx] not in (None, cor):
                        put(q, x0 + i + dx, y0 + j + 1, sombra)


# ---------------------------------------------------------------- 1. caminho (fim da fazenda)
def portal_caminho(f):
    t = f / N
    q = vazio()
    # cena la dentro: a estradinha entrando numa mata escura, uma luzinha la no fim
    cena = retangulo(20, 17, 43, 63)
    Cam(CONT).add(cena, PRETO).pinta(q)
    for (x, y) in cena:
        if y < 29:
            put(q, x, y, "193c3e" if y < 28 or x % 2 else PRETO)
    for cx, cy, r in ((22, 20, 4), (29, 18, 4), (36, 19, 5), (42, 22, 4), (26, 24, 3), (39, 26, 3)):
        for (x, y) in elipse(cx, cy, r, r - 1):
            if (x, y) in cena:
                put(q, x, y, "265c42" if y < cy - 1 and x < cx + 1 else "193c3e")
    for x in (23, 27, 37, 41):                   # troncos la no fundo
        for y in range(26, 44):
            put(q, x, y, "193c3e")
    for y in range(41, 64):                      # estrada em perspectiva
        frac = (y - 41) / 22.0
        meia = 1 + frac * 8.5
        for x in range(20, 44):
            d = abs(x + 0.5 - 32)
            if d <= meia:
                if d > meia - 1.2:
                    cor = CONT
                elif frac < 0.5:
                    cor = "733e39" if frac > 0.15 else CONT
                else:
                    cor = "b86f50" if frac > 0.8 else "733e39"
                    if frac > 0.6 and _hash(x, y, 4) % 9 == 0:
                        cor = CONT
                put(q, x, y, cor)
    luz = "fee761" if onda(t) > -0.3 else "feae34"
    put(q, 31, 40, luz)
    put(q, 32, 40, luz)
    put(q, 31, 39, "feae34")
    put(q, 32, 39, "feae34")
    # grama no pe (com a estrada passando)
    chao_grama(q, 0, 63)
    for y in range(60, 64):
        meia = 11 + (y - 60) * 1.4
        for x in range(64):
            d = abs(x + 0.5 - 32)
            if d <= meia:
                cor = "c28569" if y == 60 else ("b86f50" if (x * 3 + y) % 7 else "e4a672")
                if d > meia - 1:
                    cor = "733e39"
                put(q, x, y, cor)
    # placa de seta apontando para a entrada
    pl = Cam(CONT)
    pl.add(retangulo(6, 46, 7, 59), MAD, 1)
    pl.add(poligono([(1, 41), (10, 41), (14, 44.5), (10, 48), (1, 48)]), MAD_CLARA, 2)
    pl.pinta(q)
    for x in range(3, 11):
        put(q, x, 44, "733e39")
    put(q, 11, 43, "733e39")
    put(q, 11, 45, "733e39")
    put(q, 10, 42, "733e39")
    put(q, 10, 46, "733e39")
    # postes e trave de tronco
    mad = Cam(CONT)
    mad.add(retangulo(15, 15, 19, 61), MAD, 1)
    mad.add(retangulo(44, 15, 48, 61), MAD, 2)
    mad.add(grossa([(20, 24), (25, 18)], 1), MAD, 3)
    mad.add(grossa([(43, 24), (38, 18)], 1), MAD, 4)
    mad.add(retangulo(9, 12, 54, 16), MAD, 5)
    mad.pinta(q)
    for y in range(17, 61):                      # casca dos postes
        if y % 5 != 0:
            put(q, 17, y, "733e39")
            put(q, 46, y, "733e39")
    for x in range(11, 53, 6):                   # veios da trave
        put(q, x, 14, "733e39")
        put(q, x + 1, 14, "733e39")
    for ex in (9, 54):                           # pontas do tronco (aneis)
        put(q, ex, 13, "e4a672")
        put(q, ex, 14, "c28569")
        put(q, ex, 15, "e4a672")
    put(q, 16, 30, "3e2731")
    put(q, 45, 40, "3e2731")
    # folhagem em cima da trave e descendo pelos postes (balanca)
    tufos = [(13, 11, 5, 3, 0.0), (22, 10, 4, 2.5, 0.3), (31, 10, 3, 2, 0.55), (43, 10, 5, 3, 0.15),
             (52, 12, 4, 3.5, 0.7), (15, 19, 3, 3.5, 0.4), (49, 18, 3, 4, 0.85), (18, 25, 2, 2.5, 0.6)]
    for (cx, cy, rx, ry, fs) in tufos:
        dx = round(onda(t, fs))
        m = set()
        for (x, y) in elipse(cx, cy, rx, ry):
            m.add((x + (dx if y <= cy else 0), y))
        cam = Cam(FOLHA_CONT).add(m, VERDE)
        cam.pinta(q)
        for (x, y) in m:
            if _hash(x - (dx if y <= cy else 0), y, 3) % 9 == 0:
                put(q, x, y, "265c42")
    # cipos pendurados com uma folhinha na ponta (balanca)
    for (x0, y0, n, fs) in ((11, 15, 9, 0.2), (51, 16, 11, 0.6), (40, 13, 5, 0.9)):
        for i in range(n):
            dx = round(onda(t, fs) * (i / n))
            put(q, x0 + dx, y0 + i, "3e8948" if i % 3 else "63c74d")
        dx = round(onda(t, fs))
        put(q, x0 + dx - 1, y0 + n, "63c74d")
        put(q, x0 + dx, y0 + n, "3e8948")
    # florzinhas na grama
    for x, cor in ((3, "fee761"), (55, "ffffff"), (60, "f6757a"), (25, "ffffff")):
        put(q, x, 59, cor)
    return q


# ---------------------------------------------------------------- 2. lago (fim do caminho)
def portal_lago(f):
    t = f / N
    q = vazio()
    # agua da lagoa de um lado a outro (atras de tudo), em faixas: clara em cima, funda embaixo
    agua = retangulo(0, 49, 63, 60)
    Cam(NOITE).add(agua, AGUA).pinta(q)
    for (x, y) in agua:
        if y == 54 and x % 2 == 0 or y > 54:
            put(q, x, y, "124e89")
    # juncos com taboa (balancam, cada um com a sua fase)
    juncos = [(2, 36, 0.0), (5, 31, 0.3), (8, 38, 0.6), (55, 37, 0.5), (58, 31, 0.8), (61, 39, 0.35)]
    for (x0, ytop, fs) in juncos:
        h = 60 - ytop
        hastes = set()
        for i in range(h):
            y = 60 - i
            dx = round(onda(t, fs) * 1.4 * (i / h) ** 1.5)
            hastes.add((x0 + dx, y))
            if i == h // 3:
                hastes.add((x0 + 1 + round(onda(t, fs + 0.1) * 0.6), y - 1))
                hastes.add((x0 + 1, y))
        dx = round(onda(t, fs) * 1.4)
        taboa = retangulo(x0 + dx - 1, ytop, x0 + dx, ytop + 4)
        Cam(FOLHA_CONT).add(hastes, ("63c74d", "3e8948", "3e8948")).pinta(q)
        Cam(CONT).add(taboa, ("b86f50", "733e39", "733e39")).pinta(q)
        put(q, x0 + dx, ytop - 1, "3e8948")
    for i, (x0, y0) in enumerate(((1, 51), (10, 53), (49, 52), (56, 50), (12, 57), (52, 57))):
        k = (f + i * 5) % N                       # brilho correndo na agua
        if k < 6:
            put(q, x0 + k // 2, y0, "2ce8f5")
            put(q, x0 + k // 2 + 1, y0, "ffffff" if k == 2 else "2ce8f5")
    # vitorias-regias (boiando: sobem e descem 1 px)
    for (cx, cy, fs, flor) in ((11, 51, 0.0, True), (52, 54, 0.4, False), (5, 56, 0.7, False), (58, 55, 0.2, True)):
        dy = 1 if onda(t, fs) > 0.5 else 0
        m = elipse(cx, cy + dy, 3, 1.2)
        m -= {(cx + 1, cy + dy - 1), (cx + 2, cy + dy - 1), (cx + 1, cy + dy)}
        Cam("193c3e").add(m, VERDE).pinta(q)
        if flor:
            put(q, cx - 1, cy + dy - 1, "f6757a")
            put(q, cx, cy + dy - 2, "f6757a")
            put(q, cx - 2, cy + dy - 2, "b55088")
            put(q, cx - 1, cy + dy - 2, "ffffff")
    # cena la dentro: lago a noite e a passarela sumindo na nevoa
    cena = retangulo(21, 25, 42, 63)
    Cam(CONT).add(cena, NOITE).pinta(q)
    for (x, y) in cena:
        if y == 33 and x % 2 or 34 <= y < 36:
            put(q, x, y, NOITE_L)                  # nevoa no horizonte
        elif y >= 36:
            put(q, x, y, "124e89" if y > 50 or (y == 50 and x % 2) else NOITE)
    for x in range(21, 43):                       # juncos la longe
        if _hash(x, 9) % 3 == 0:
            for y in range(31 - _hash(x, 4) % 3, 36):
                put(q, x, y, "193c3e")
    put(q, 37, 28, "c0cbdc")                      # lua pequena e o reflexo dela tremendo
    put(q, 38, 28, "c0cbdc")
    put(q, 37, 29, "8b9bb4")
    put(q, 38, 29, "c0cbdc")
    k = round(onda(t, 0, 2))
    for y, w in ((39, 2), (42, 3), (46, 2)):
        for i in range(w):
            put(q, 37 + i + (k if y != 42 else -k), y, "5a6988")
    for y in range(36, 64):                       # passarela em perspectiva (tabuas escuras)
        frac = (y - 36) / 27.0
        meia = 1.5 + frac * 8.0
        prof = (frac ** 0.55) * 8
        for x in range(21, 43):
            d = abs(x + 0.5 - 32)
            if d <= meia:
                cor = "733e39" if frac > 0.45 else CONT
                if frac > 0.8:
                    cor = "b86f50"
                if prof - int(prof) < 0.14 and frac > 0.4:
                    cor = CONT
                if d > meia - 1:
                    cor = CONT
                put(q, x, y, cor)
    # estacas da entrada e a placa de cima
    mad = Cam(CONT)
    mad.add(arco(16, 20, 22, 62, 2), MAD, 1)
    mad.add(arco(43, 47, 22, 62, 2), MAD, 2)
    mad.add(retangulo(13, 26, 50, 30), MAD_CLARA, 3)
    mad.pinta(q)
    for x in range(16, 49, 7):
        put(q, x, 28, "b86f50")
    for (cx, cy) in ((15, 28), (48, 28)):          # pregos
        put(q, cx, cy, NOITE_L)
    emblema(q, 29, 27, "0099db", mapa=[".#..#.", "#.##.#"])   # ondinha pintada na placa
    for (x0) in (16, 43):                          # corda enrolada nas estacas
        for y in (34, 36, 48, 50):
            for x in range(x0, x0 + 5):
                put(q, x, y, "e4a672" if (x + y) % 3 else "c28569")
    for (x0) in (17, 44):
        for y in range(39, 47, 3):
            put(q, x0 + 2, y, "733e39")
    # tabuas da passarela no chao (frente)
    tab = Cam(CONT).add(retangulo(19, 61, 44, 63), MAD_CLARA)
    tab.pinta(q)
    for x in range(22, 44, 5):
        put(q, x, 62, "733e39")
        put(q, x, 63, "733e39")
    # margens de grama nas pontas
    chao_grama(q, 0, 15)
    chao_grama(q, 48, 63)
    return q


# ---------------------------------------------------------------- 3. pantano (fim do lago)
def portal_pantano(f):
    t = f / N
    q = vazio()
    # cena la dentro: breu do pantano, agua parada e um par de olhos amarelos piscando
    cena = arco(17, 46, 14, 63, 14)
    Cam(PRETO).add(cena, PRETO).pinta(q)
    for (x, y) in cena:
        if 18 < y < 30 and (y < 27 or (x + y) % 2 == 0):
            put(q, x, y, "193c3e")                 # nevoa verde no alto
        if y >= 55:
            put(q, x, y, "193c3e")
            if y in (57, 59) and _hash(x, y, 2) % 5 == 0:
                put(q, x, y, "265c42")             # brilho fraco na agua parada
    for x in range(17, 47):
        put(q, x, 55, "265c42" if x % 3 else "193c3e")
    for x in (21, 27, 38, 43):                    # troncos la no fundo
        for y in range(24, 55):
            if (y + x) % 7:
                put(q, x, y, "193c3e")
    piscando = f in (9, 10)
    for ox in (34, 37):
        put(q, ox, 49, "193c3e" if piscando else "fee761")
    # chao de lama com grama escura
    chao_grama(q, 0, 63, verde=VERDE_ESC)
    for x in range(14, 50):
        put(q, x, 61, "3e2731" if (x * 5) % 7 else "733e39")
        put(q, x, 62, "3e2731")
    # arvores mortas retorcidas: tronco grosso embaixo, galhos se juntando em arco em cima
    arv = Cam(PRETO)
    esq = [(12, 63), (14, 52), (12, 40), (15, 28), (19, 18), (25, 11), (32, 8)]
    dir_ = [(51, 63), (49, 52), (51, 41), (48, 29), (44, 19), (38, 12), (32, 8)]
    for pts, parte in ((esq, 1), (dir_, 2)):
        for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
            r = max(1.0, 3.2 - i * 0.45)
            arv.add(grossa([(x0, y0), (x1, y1)], r), MORTO, parte)
    arv.add(grossa([(9, 63), (11, 59)], 1.2), MORTO, 1)      # raizes
    arv.add(grossa([(17, 63), (15, 59)], 1.0), MORTO, 1)
    arv.add(grossa([(54, 63), (52, 59)], 1.2), MORTO, 2)
    arv.add(grossa([(46, 63), (48, 59)], 1.0), MORTO, 2)
    galhos = [((13, 36), (5, 30), (3, 24)), ((16, 25), (9, 19), (8, 13)), ((22, 14), (18, 7), (19, 3)),
              ((50, 37), (58, 31), (60, 25)), ((47, 24), (54, 18), (55, 12)), ((40, 12), (45, 6), (44, 2))]
    for g in galhos:
        arv.add(grossa(list(g), 0), MORTO, 3)
        arv.add(grossa(list(g[:2]), 0.6), MORTO, 3)
    arv.pinta(q)
    for (x, y), _ in list(arv.px.items()):       # rachaduras da casca
        if _hash(x, y, 11) % 11 == 0:
            put_sobre(q, x, y, NOITE)
    for (x, y) in ((13, 45), (13, 46), (50, 46), (50, 47), (14, 33), (49, 34)):
        put(q, x, y, NOITE)
    # musgo pendurado dos galhos (balanca)
    musgos = [(20, 16, 9, 0.0), (24, 12, 6, 0.3), (29, 9, 11, 0.55), (35, 9, 7, 0.2), (40, 13, 10, 0.75),
              (44, 18, 6, 0.45), (7, 21, 7, 0.9), (56, 20, 8, 0.1), (5, 31, 5, 0.6), (58, 32, 6, 0.35)]
    for (x0, y0, n, fs) in musgos:
        fio = set()
        for i in range(n):
            dx = round(onda(t, fs) * 1.3 * (i / n) ** 1.3)
            fio.add((x0 + dx, y0 + i))
            if i < n // 2:
                fio.add((x0 + 1 + dx, y0 + i))
        Cam(FOLHA_CONT).add(fio, ("3e8948", "3e8948", "265c42")).pinta(q)
    # vaga-lumes em voltas (brilho pulsando)
    vaga = [(9, 46, 3, 2, 0.0), (55, 48, 2, 3, 0.35), (31, 28, 4, 2, 0.6), (24, 40, 2, 2, 0.15), (41, 36, 3, 2, 0.8)]
    for (cx, cy, ax, ay, fs) in vaga:
        x = cx + round(ax * math.cos(TAU * (t + fs)))
        y = cy + round(ay * math.sin(TAU * (2 * t + fs)))
        forte = onda(t, fs, 2) > -0.2
        put(q, x, y, "fee761" if forte else "feae34")
        if forte:
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if q[y + oy][x + ox] in (None, PRETO, "193c3e", "265c42"):
                    put(q, x + ox, y + oy, "f77622" if q[y + oy][x + ox] is None else "feae34")
    return q


# ---------------------------------------------------------------- 4. torre (fim do pantano)
def estandarte(q, x0, y0, w, h, t, fase):
    """Estandarte vermelho com o gaviao dourado, tremulando (ondas descendo pelo pano)."""
    def dx_linha(y):
        r = y - y0
        return round(1.3 * (r / h) ** 1.2 * onda(t, fase - r * 0.05))
    m = set()
    for r in range(h):
        dx = dx_linha(y0 + r)
        for i in range(w):
            corte = r - (h - 4)                    # rabo de andorinha
            if corte > 0 and abs(i + 0.5 - w / 2) < corte * 0.9:
                continue
            m.add((x0 + i + dx, y0 + r))
    Cam(CONT).add(m, VERM).pinta(q)
    for (x, y) in m:                               # dobras correndo pelo pano
        r = y - y0
        dobra = math.sin((x - dx_linha(y) - x0) * 1.3 + TAU * t * 1 + fase * 6 + r * 0.25)
        if dobra > 0.75 and q[y][x] == "e43b44":
            put(q, x, y, "f6757a")
        elif dobra < -0.8 and q[y][x] == "e43b44":
            put(q, x, y, "a22633")
    for r in range(h - 5):                         # barra dourada na beira
        dx = dx_linha(y0 + r)
        put(q, x0 + dx, y0 + r, "feae34")
        put(q, x0 + w - 1 + dx, y0 + r, "f77622")
    emblema(q, x0 + (w - 7) // 2, y0 + 5, "fee761", "be4a2f", dx_linha=dx_linha)
    Cam(CONT).add(retangulo(x0 - 2, y0 - 2, x0 + w + 1, y0 - 1), MAD).pinta(q)
    put(q, x0 - 2, y0 - 2, "feae34")
    put(q, x0 + w + 1, y0 - 2, "feae34")


def portal_torre(f):
    t = f / N
    q = vazio()
    # paredao da base da torre com ameias em cima
    muro = retangulo(4, 8, 59, 63)
    for i in range(6):
        muro |= retangulo(4 + i * 10, 3, 4 + i * 10 + 5, 7)
    vao = arco(18, 45, 22, 63, 13)
    m = Cam(PRETO).add(muro, PEDRA)
    m.pinta(q)
    tijolos(q, muro - vao, ox=4, oy=3, sombra_x=52)
    for i in range(6):                             # topo das ameias claro
        for x in range(4 + i * 10, 4 + i * 10 + 6):
            put(q, x, 3, "c0cbdc")
    for x in range(4, 60):
        put(q, x, 8, "c0cbdc" if q[7][x] is None or q[7][x] == PRETO else q[8][x])
    # seteira acima do arco
    Cam(PRETO).add(retangulo(31, 11, 32, 17), PRETO).pinta(q)
    # aduelas do arco
    anel = arco(16, 47, 20, 63, 15) - vao
    anel = {(x, y) for (x, y) in anel if y < 40}
    aduelas(q, anel, 31.5, 36.5, n=9)
    for (x, y) in anel:
        for ox, oy in ((1, 0), (-1, 0), (0, -1)):
            if (x + ox, y + oy) not in anel and (x + ox, y + oy) not in vao and y + oy < 40:
                put(q, x + ox, y + oy, REJUNTE)
    # o vao: escuro, grade levantada em cima e as duas folhas do portao abertas para dentro
    Cam(None).add(vao, PRETO).pinta(q)
    for (x, y) in vao:
        put(q, x, y, PRETO)
    for x in range(20, 44, 3):                     # dentes da grade levadica
        for y in range(23, 27 + (x % 2)):
            if (x, y) in vao:
                put(q, x, y, NOITE_L)
        if (x, 27) in vao:
            put(q, x, 27 + (x % 2), "5a6988")
    for (xa, xb) in ((18, 21), (42, 45)):
        folha = {(x, y) for (x, y) in retangulo(xa, 30, xb, 63) if (x, y) in vao}
        Cam(None).add(folha, MAD).pinta(q)
        for (x, y) in folha:
            if x in (xa + 2,):
                put(q, x, y, "733e39")
            if y in (36, 37, 54, 55):
                put(q, x, y, FERRO[1] if y % 2 else FERRO[0])
        for y in range(30, 64):
            put(q, xb + 1 if xa < 30 else xa - 1, y, CONT)
    # degrau de pedra e grama no pe do muro
    for x in range(18, 46):
        put(q, x, 63, "5a6988" if x % 6 else REJUNTE)
    chao_grama(q, 0, 17, terra=False)
    chao_grama(q, 46, 63, terra=False)
    for (x, y) in ((5, 58), (6, 57), (7, 58), (56, 57), (57, 58), (58, 56)):   # heras no pe
        put(q, x, y, "3e8948")
    # estandartes
    estandarte(q, 7, 13, 7, 23, t, 0.0)
    estandarte(q, 50, 13, 7, 23, t, 0.5)
    return q


# ---------------------------------------------------------------- 5. trono (fim do corredor)
def portal_trono(f):
    t = f / N
    q = vazio()
    # moldura de pedra em arco
    fora = arco(11, 52, 8, 63, 21)
    dentro = arco(15, 48, 12, 63, 17)
    Cam(PRETO).add(fora, PEDRA).pinta(q)
    aduelas(q, fora - dentro, 31.5, 29, n=13)
    for y in range(29, 64):                        # ombreiras retas com blocos
        for x in list(range(11, 15)) + list(range(49, 53)):
            cor = REJUNTE if (y - 29) % 6 == 5 else ("c0cbdc" if x in (11, 49) or (y - 29) % 6 == 0 else "8b9bb4")
            if x in (14, 52):
                cor = REJUNTE if (y - 29) % 6 == 5 else "5a6988"
            put(q, x, y, cor)
    # timpano vermelho com o gaviao dourado e a verga de ouro
    timpano = {(x, y) for (x, y) in dentro if y <= 29}
    Cam(PRETO).add(timpano, VERM).pinta(q)
    for (x, y) in timpano:
        if (x, y - 1) not in timpano or (x - 1, y) not in timpano or (x + 1, y) not in timpano:
            put(q, x, y, "feae34")
    emblema(q, 28, 18, "fee761", "be4a2f")
    put(q, 31, 15, "fee761")                       # coroinha
    put(q, 33, 15, "fee761")
    put(q, 32, 16, "fee761")
    for x in range(15, 49):
        put(q, x, 30, "fee761")
        put(q, x, 31, "f77622")
    # a fresta entre as folhas: escura, com o tapete vermelho la dentro
    vao = retangulo(22, 32, 41, 63)
    for (x, y) in vao:
        put(q, x, y, PRETO)
    for y in range(44, 64):
        frac = (y - 44) / 19.0
        meia = 2 + frac * 6
        for x in range(22, 42):
            d = abs(x + 0.5 - 32)
            if d <= meia:
                cor = "a22633" if d < meia - 1 else "feae34"
                if frac < 0.3:
                    cor = "68386c" if d < meia - 1 else "be4a2f"
                put(q, x, y, cor)
    brilho = "feae34" if onda(t, 0.1, 2) > 0 else "f77622"     # velas la longe
    for x in (26, 37):
        put(q, x, 40, brilho)
        put(q, x, 41, "be4a2f")
    # folhas da porta abertas para dentro (trapezios), vermelho com moldura e cravos de ouro
    for lado in (0, 1):
        if lado == 0:
            pts = [(15, 32), (22, 34), (22, 63.9), (15, 63.9)]
        else:
            pts = [(42, 34), (49, 32), (49, 63.9), (42, 63.9)]
        folha = poligono(pts)
        Cam(CONT).add(folha, VERM, lado).pinta(q)
        xs = sorted(set(x for x, _ in folha))
        borda_in = xs[-1] if lado == 0 else xs[0]
        for (x, y) in folha:
            topo = min(yy for xx, yy in folha if xx == x)
            if y == topo or y == 63 or x == borda_in:
                put(q, x, y, "feae34")
            elif x == (xs[0] if lado == 0 else xs[-1]):
                put(q, x, y, "a22633")
            elif y in (topo + 9, topo + 20) and x % 2 == 0:
                put(q, x, y, "fee761")
        for (x, y) in folha:
            if y in (44, 45) and x == (19 if lado == 0 else 44):
                put(q, x, y, "fee761")            # argola
    # soleira e tochas dos lados
    chao_pedra(q, 6, 57)
    tocha_parede(q, 5, 32, t, 0.0)
    tocha_parede(q, 58, 32, t, 0.45)
    return q


# ---------------------------------------------------------------- 6. escadaria (fim do trono)
def portal_escadaria(f):
    t = f / N
    q = vazio()
    fora = arco(9, 54, 6, 63, 22)
    vao = arco(19, 44, 16, 63, 13)
    Cam(PRETO).add(fora, PEDRA).pinta(q)
    tijolos(q, fora - vao, ox=9, oy=6, sombra_x=48)
    anel = arco(15, 48, 12, 63, 17) - vao
    anel = {(x, y) for (x, y) in anel if y < 33}
    aduelas(q, anel, 31.5, 29.5, n=9)
    for (x, y) in anel:
        for ox, oy in ((1, 0), (-1, 0), (0, -1)):
            p = (x + ox, y + oy)
            if p not in anel and p not in vao and y + oy < 33:
                put(q, p[0], p[1], REJUNTE)
    # la dentro: escada em caracol em volta de uma coluna, subindo e sumindo no escuro
    for (x, y) in vao:
        put(q, x, y, PRETO)
    tremor = onda(t, 0.0, 2) + 0.5 * onda(t, 0.3, 3)
    forte = tremor > -0.3
    # coluna do meio
    for y in range(16, 60):
        for x in range(30, 34):
            if (x, y) in vao:
                put(q, x, y, "5a6988" if x == 30 else (NOITE_L if x < 33 else NOITE))
    # degraus em volta da coluna: os da frente cobrem a coluna, os de tras somem atras dela;
    # quanto mais alto, mais escuro (y, x0, x1, tom 0 = mais claro)
    tons = [("c0cbdc", "8b9bb4"), ("8b9bb4", "5a6988"), ("5a6988", NOITE_L), (NOITE_L, NOITE)]
    if not forte:                                  # a tocha baixou: os de perto escurecem um tom
        tons = [("8b9bb4", "8b9bb4"), ("8b9bb4", "5a6988"), ("5a6988", NOITE_L), (NOITE_L, NOITE)]
    degraus = [(55, 19, 37, 0), (51, 19, 31, 1), (47, 19, 28, 1), (43, 19, 25, 2), (39, 37, 44, 2),
               (35, 35, 44, 1), (31, 27, 44, 1), (27, 19, 35, 2), (23, 19, 28, 3), (19, 37, 44, 3)]
    for (y, x0, x1, tom) in degraus:
        topo, face = tons[tom]
        junto_coluna = x1 if x0 <= 19 else x0      # a ponta estreita do degrau (cunha)
        larg = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            longe = abs(x - junto_coluna) / larg   # 0 junto da coluna, 1 na parede
            alto = 1 + round(2.4 * longe)          # espelho mais alto na parede: degrau em cunha
            cols = [(y, topo)] + [(y + i, face) for i in range(1, alto + 1)] + [(y + alto + 1, PRETO)]
            for yy, cor in cols:
                if (x, yy) in vao:
                    put(q, x, yy, cor)
            if abs(x - junto_coluna) <= 1:         # a ponta junto da coluna fica na sombra
                for yy in range(y + 1, y + alto + 1):
                    put(q, x, yy, tons[min(3, tom + 1)][1])
    for y in range(57, 64):                        # primeiro degrau inteiro, na entrada
        for x in range(19, 45):
            cor = tons[0][0] if y == 57 else ("8b9bb4" if y < 60 else "5a6988")
            put(q, x, y, cor)
    # brilho da tocha batendo na parede de dentro (lado direito)
    if forte:
        for y in range(30, 50, 2):
            if (44, y) in vao:
                put(q, 44, y, NOITE_L)
    chao_pedra(q, 4, 59)
    tocha_parede(q, 53, 30, t, 0.2)
    return q


# ---------------------------------------------------------------- 7. vento (fim da escadaria)
def portal_vento(f):
    t = f / N
    q = vazio()
    fora = arco(7, 56, 3, 63, 24)
    vao = arco(16, 47, 12, 60, 16)
    Cam(PRETO).add(fora, PEDRA).pinta(q)
    tijolos(q, fora - vao, ox=7, oy=3, sombra_x=50)
    anel = arco(13, 50, 9, 63, 19) - vao
    anel = {(x, y) for (x, y) in anel if y < 28}
    aduelas(q, anel, 31.5, 28, n=11)
    for (x, y) in anel:
        for ox, oy in ((1, 0), (-1, 0), (0, -1)):
            p = (x + ox, y + oy)
            if p not in anel and p not in vao and y + oy < 28:
                put(q, p[0], p[1], REJUNTE)
    # ceu la fora (azul fundo em cima, mais claro no horizonte) com nuvens passando
    for (x, y) in vao:
        if y < 32 or (y == 32 and x % 2) or (y == 33 and x % 4 == 0):
            cor = "124e89"
        else:
            cor = "0099db"
        put(q, x, y, cor)
    for (x0, y0, wn, vel) in ((0, 24, 9, 1), (20, 42, 7, 2), (10, 50, 11, 1)):
        off = (x0 + f * vel * 32 // N) % 32
        nuv = set()
        for i in range(wn):
            nuv.add((i, 1))
            if 1 < i < wn - 2:
                nuv.add((i, 0))
            if 2 < i < wn - 4:
                nuv.add((i, -1))
        for (i, j) in nuv:
            x = 16 + (off + i) % 32
            y = y0 + j
            if (x, y) in vao:
                put(q, x, y, "ffffff" if j < 1 else "c0cbdc")
    for (y0, comp, fs) in ((19, 5, 0.0), (33, 4, 0.4), (46, 6, 0.7)):   # riscos de vento
        x = 16 + int(((t + fs) % 1.0) * 40) - 6
        for i in range(comp):
            if (x + i, y0) in vao:
                put(q, x + i, y0, "2ce8f5" if i < comp - 1 else "ffffff")
    # varao e cortinas sopradas
    Cam(CONT).add(retangulo(15, 13, 48, 13), OURO).pinta(q)
    put(q, 14, 13, "feae34")
    put(q, 49, 13, "feae34")
    for lado in (0, 1):
        cort = set()
        for y in range(14, 60):
            r = (y - 14) / 46.0
            base = 4 + r * 3
            sopro = (1.6 + 2.2 * r) * (0.55 + 0.45 * onda(t, (0.5 if lado else 0.0) - r * 0.6))
            larg = max(2, round(base + sopro - 3 * max(0, r - 0.8) * 4))
            for i in range(larg):
                cort.add((16 + i, y) if lado == 0 else (47 - i, y))
        Cam(CONT).add(cort, VERM, lado).pinta(q)
        for (x, y) in cort:
            i = (x - 16) if lado == 0 else (47 - x)
            fase = math.sin(i * 1.6 - y * 0.12 + TAU * t * (1 if lado == 0 else -1))
            if fase > 0.6 and q[y][x] == "e43b44":
                put(q, x, y, "f6757a")
            elif fase < -0.7 and q[y][x] == "e43b44":
                put(q, x, y, "a22633")
        for y in range(16, 59, 6):                 # franja dourada na barra
            xs = [x for (x, yy) in cort if yy == y]
            if xs:
                put(q, max(xs) if lado == 0 else min(xs), y, "feae34")
    # parapeito: laje no chao e balaustres so nas pontas
    chao_pedra(q, 4, 59)
    for x0 in (8, 52):
        Cam(PRETO).add(retangulo(x0, 52, x0 + 3, 60), PEDRA).pinta(q)
        put(q, x0 + 1, 55, "5a6988")
    return q


# ---------------------------------------------------------------- 8. poco (fim do vento)
def portal_poco(f):
    t = f / N
    q = vazio()
    fora = arco(9, 54, 2, 63, 22)
    vao = arco(19, 44, 7, 63, 12)
    Cam(PRETO).add(fora, PEDRA_ESC).pinta(q)
    tijolos(q, fora - vao, ox=9, oy=2, bw=7, bh=5, cores=PEDRA_ESC, rejunte=NOITE, sombra_x=48)
    anel = arco(16, 47, 4, 63, 15) - vao
    anel = {(x, y) for (x, y) in anel if y < 22}
    aduelas(q, anel, 31.5, 19, n=9, cores=PEDRA_ESC, rejunte=NOITE)
    # o poco: escuro embaixo, luz fraca caindo de cima (faixas com 1 linha de pontilhado)
    faixas = ((12, "5a6988"), (24, NOITE_L), (38, NOITE), (64, PRETO))
    for (x, y) in vao:
        for i, (ylim, cor) in enumerate(faixas):
            if y < ylim:
                if y == ylim - 1 and i + 1 < len(faixas) and x % 2:
                    cor = faixas[i + 1][1]
                break
        put(q, x, y, cor)
    for (x, y) in vao:                             # pedras do poco la no fundo
        if 8 <= y < 38 and (y % 5 == 0 or (x + (y // 5) * 4) % 8 == 0):
            put(q, x, y, {"5a6988": NOITE_L, NOITE_L: NOITE, NOITE: PRETO}.get(q[y][x], q[y][x]))
    for y in range(7, 44):                         # facho de luz inclinado, largo e fraco
        x0 = 24 + (y - 7) // 7
        larg = 6 + (y - 7) // 6
        for x in range(x0, x0 + larg):
            if (x, y) not in vao:
                continue
            borda = x in (x0, x0 + larg - 1)
            cor = q[y][x]
            clareia = {PRETO: NOITE, NOITE: NOITE_L, NOITE_L: "5a6988", "5a6988": "8b9bb4"}
            if not borda or (x + y) % 2:
                cor = clareia.get(cor, cor) if y < 36 or (x + y) % 2 else cor
            put(q, x, y, cor)
    # poeirinha flutuando no facho
    for i, (x0, y0, fs) in enumerate(((28, 18, 0.0), (31, 26, 0.3), (29, 34, 0.6), (33, 40, 0.15),
                                      (30, 12, 0.8), (34, 22, 0.45))):
        x = x0 + round(1.2 * math.cos(TAU * (t + fs)))
        y = y0 + round(2.5 * math.sin(TAU * (t + fs)))
        brilha = onda(t, fs, 2) > -0.5
        if (x, y) in vao:
            put(q, x, y, "c0cbdc" if brilha else "8b9bb4")
    # cipos descendo pela boca do poco (balancam)
    cipos = [(20, 12, 20, 0.0), (23, 9, 11, 0.4), (41, 9, 16, 0.7), (44, 14, 24, 0.2), (36, 7, 7, 0.55),
             (11, 18, 14, 0.85), (52, 20, 12, 0.3)]
    for (x0, y0, n, fs) in cipos:
        fio, folhas = set(), set()
        for i in range(n):
            dx = round(onda(t, fs) * 1.3 * (i / n) ** 1.4)
            fio.add((x0 + dx, y0 + i))
            if i % 4 == 2:
                lado = 1 if (i // 4) % 2 else -1
                folhas.add((x0 + dx + lado, y0 + i))
                folhas.add((x0 + dx + lado, y0 + i - 1))
        Cam(FOLHA_CONT).add(fio, "3e8948").add(folhas, VERDE, 1).pinta(q)
    # entulho no pe
    pedras = Cam(PRETO)
    for (cx, cy, rx, ry) in ((13, 61, 3, 2), (18, 62, 2, 1.5), (49, 61, 3, 2.2), (54, 62, 2.5, 1.5)):
        pedras.add(elipse(cx, cy, rx, ry), PEDRA_ESC, cx)
    pedras.pinta(q)
    for x in range(19, 45):
        put(q, x, 63, NOITE if x % 5 else NOITE_L)
    return q


# ---------------------------------------------------------------- 9. topo (fim do poco)
def portal_topo(f):
    t = f / N
    q = vazio()
    pulso = onda(t)
    # raios de luz saindo de tras do arco (pulsando, um sim um nao fora de fase)
    cx, cy = 31.5, 26
    for i in range(13):
        ang = math.pi + (i + 0.5) * math.pi / 13
        fase = 0.0 if i % 2 else 0.5
        comp = 33 + round(4 * onda(t, fase))
        for d in range(20, comp):
            x = round(cx + math.cos(ang) * d)
            y = round(cy + math.sin(ang) * d * 0.85)
            if 0 <= x < W and 0 <= y < H:
                cor = "fee761" if d < comp - 5 else "feae34"
                if (d + i) % 2 and d > comp - 8:
                    continue
                put(q, x, y, cor)
    fora = arco(10, 53, 7, 63, 21)
    vao = arco(19, 44, 16, 63, 13)
    Cam(PRETO).add(fora, PEDRA).pinta(q)
    tijolos(q, fora - vao, ox=10, oy=7, sombra_x=47)
    anel = arco(16, 47, 13, 63, 16) - vao
    anel = {(x, y) for (x, y) in anel if y < 32}
    aduelas(q, anel, 31.5, 29.5, n=9, cores=("fee761", "feae34", "f77622"), rejunte="be4a2f")
    for (x, y) in anel:
        for ox, oy in ((1, 0), (-1, 0), (0, -1)):
            p = (x + ox, y + oy)
            if p not in anel and p not in vao and y + oy < 32:
                put(q, p[0], p[1], REJUNTE)
    # a luz la dentro: branco no meio, ouro em volta (o miolo cresce e encolhe)
    raio = 7.5 + 1.5 * pulso
    for (x, y) in vao:
        d = math.hypot((x + 0.5 - 32) * 1.0, (y - 27) * 0.8)
        if d < raio:
            cor = "ffffff"
        elif d < raio + 4:
            cor = "fee761" if (d < raio + 2 or (x + y) % 2) else "feae34"
        elif d < raio + 9:
            cor = "feae34" if (d < raio + 7 or (x + y) % 2) else "f77622"
        else:
            cor = "f77622"
        put(q, x, y, cor)
    # escada de pedra subindo para a luz (degraus mais estreitos e mais claros la em cima)
    for k in range(6):
        y = 58 - k * 5
        meia = 12.5 - k * 1.6
        for x in range(19, 45):
            d = abs(x + 0.5 - 32)
            if d <= meia:
                for yy in range(y, y + 5):
                    if (x, yy) not in vao:
                        continue
                    if yy == y:
                        cor = "ffffff" if k >= 3 else "c0cbdc"
                    elif yy == y + 1:
                        cor = "c0cbdc" if k >= 3 else "8b9bb4"
                    else:
                        cor = "8b9bb4" if k >= 3 else "5a6988"
                    if d > meia - 1:
                        cor = "5a6988" if k < 3 else "8b9bb4"
                    put(q, x, yy, cor)
    # brilhinhos piscando em volta
    for i, (x, y) in enumerate(((7, 20), (56, 18), (4, 40), (59, 42), (14, 4), (49, 5))):
        k = (f + i * 3) % 8
        if k < 3:
            put(q, x, y, "ffffff")
            if k == 1:
                for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    put(q, x + ox, y + oy, "fee761")
    chao_pedra(q, 5, 58)
    return q


# ---------------------------------------------------------------- montagem e saida
PORTAIS = [
    ("portal_caminho", portal_caminho),
    ("portal_lago", portal_lago),
    ("portal_pantano", portal_pantano),
    ("portal_torre", portal_torre),
    ("portal_trono", portal_trono),
    ("portal_escadaria", portal_escadaria),
    ("portal_vento", portal_vento),
    ("portal_poco", portal_poco),
    ("portal_topo", portal_topo),
]


def rgba(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def pecas():
    return {nome: [fn(i) for i in range(N)] for nome, fn in PORTAIS}


def tira_img(qs):
    im = Image.new("RGBA", (W * len(qs), H), (0, 0, 0, 0))
    for i, qd in enumerate(qs):
        for y in range(H):
            for x in range(W):
                if qd[y][x] is not None:
                    im.putpixel((i * W + x, y), rgba(qd[y][x]))
    return im


def canvas(qd):
    cv = Canvas(W, H)
    for y in range(H):
        for x in range(W):
            cv.px[y][x] = rgba(qd[y][x]) if qd[y][x] else None
    return cv


def conferir(nome, qs):
    """Cor fora da paleta e abertura escura no meio (o pato some ali)."""
    probs = []
    for i, qd in enumerate(qs):
        for y in range(H):
            for x in range(W):
                p = qd[y][x]
                if p is not None and p not in PAL:
                    probs.append((i, x, y, "cor fora da paleta %r" % (p,)))
    for p in probs[:8]:
        print("AVISO", nome, p)
    return probs


def folha(p, S=4):
    """Folha de previa: cada portal numa linha (8 dos 16 quadros), sobre ceu e com o chao."""
    tiras = [(nome, tira_img(qs[::2])) for nome, qs in p.items()]
    LW = max(t.width for _, t in tiras) + 8
    LH = sum(t.height + 8 for _, t in tiras) + 4
    im = Image.new("RGBA", (LW, LH), (118, 194, 246, 255))
    y = 4
    for k, (nome, tr) in enumerate(tiras):
        if k >= 4:                                 # de dentro da torre: parede escura atras
            fundo = Image.new("RGBA", (tr.width, tr.height), (38, 43, 68, 255))
            im.alpha_composite(fundo, (4, y))
        im.alpha_composite(tr, (4, y))
        for x in range(4, 4 + tr.width):
            im.putpixel((x, y + tr.height), (99, 199, 77, 255) if k < 4 else (90, 105, 136, 255))
        y += tr.height + 8
    im.resize((LW * S, LH * S), Image.NEAREST).save(os.path.join(OUT, "portais.png"))


# Pecas que hoje sao gravadas por um revisao_*.py: o --salvar daqui pula essas (senao regravaria a
# versao velha por cima da nova). As funcoes deste arquivo continuam valendo (o revisao_04 importa).
OBSOLETOS = {"portal_escadaria": "revisao_04", "portal_topo": "revisao_04"}


def main():
    p = pecas()
    os.makedirs(OUT_TIRAS, exist_ok=True)
    total = 0
    for k, (nome, qs) in enumerate(p.items()):
        assert len(qs) >= 15, nome
        total += len(conferir(nome, qs))
        tira_img(qs).save(os.path.join(OUT_TIRAS, nome + ".png"))
        bg = (118, 194, 246) if k < 4 else (38, 43, 68)
        save_gif(os.path.join(OUT, "portais_%s.gif" % nome), [canvas(q) for q in qs],
                 delay_cs=8, scale=6, bg=bg)
        print("%-18s %2d quadros %dx%d (tira %dx%d)" % (nome, len(qs), W, H, W * len(qs), H))
    folha(p)
    if "--salvar" in sys.argv:
        os.makedirs(CENARIO, exist_ok=True)
        salvos = []
        for nome, qs in p.items():
            if nome in OBSOLETOS:
                print("PULEI %s (agora e do %s)" % (nome, OBSOLETOS[nome]))
                continue
            tira_img(qs).save(os.path.join(CENARIO, nome + ".png"))
            salvos.append(nome)
        print("salvo em assets/sprites/arte/cenario/:", ", ".join(sorted(salvos)))
    print("ok" if total == 0 else "%d avisos" % total)


if __name__ == "__main__":
    main()
