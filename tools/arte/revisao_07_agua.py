"""Revisao de arte, lote 7: agua (superficie do lago e corpo do lago).

Pecas (16x16 por quadro, 16 quadros em tira de 256x16, 1 px do arquivo = 1 px do jogo):
  agua.png        superficie: linha 0 = topo da agua. Onda com perfil de verdade (as linhas 0-2
                  podem ser vazias entre as cristas: o lago mostra o ceu ali), espuma 2ce8f5 com
                  carneirinho ffffff no pico, marola 2ce8f5 andando ao contrario, duas faiscas
                  ffffff embutidas (ponto -> cruz -> ponto) em fases diferentes, bolhinha subindo
                  e a passagem em dither para 124e89 nas linhas 11-15. A linha 15 e toda 124e89 e
                  emenda com o agua_corpo. Periodo horizontal 16 px (ladrilha de lado) e o quadro
                  15 emenda no 0.
  agua_corpo.png  corpo do lago: fundo 124e89 com reflexos 0099db (rede de caustica lenta) que
                  ladrilha na horizontal E na vertical; laco de 16 quadros.

Cores so da Endesga 32: 2ce8f5, 0099db, 124e89 e ffffff. Textura que emenda: sem contorno.
Cada quadro e um desenho diferente (nada de repetir pose): a crista anda +1 px/quadro, a marola
-2 px/quadro com outro periodo, a espuma engrossa e afina, as faiscas e a bolha tem fase propria.

Uso: python tools/arte/revisao_07_agua.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_07.png e GIFs revisao_07_*.gif
  --salvar: grava assets/sprites/arte/agua.png e agua_corpo.png 1:1 com PIL.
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

N = 16  # quadros
Q = 16  # lado do quadro


def c(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


CLARA = c("2ce8f5")   # espuma e marola
AGUA = c("0099db")    # agua perto da superficie / reflexo do corpo
FUNDA = c("124e89")   # agua funda (corpo do lago)
BRANCO = c("ffffff")  # carneirinho e faiscas
VAZIO = None
for _cor in (CLARA, AGUA, FUNDA, BRANCO):
    assert _cor[:3] in ENDESGA32

TAU = 2 * math.pi


def _grade():
    return [[VAZIO] * Q for _ in range(Q)]


# ------------------------------------------------------------------ superficie
def _crista(x, f):
    """Onda grande: periodo 16 px, anda +1 px por quadro (fecha o laco em 16)."""
    return math.sin(TAU * (x - f) / 16.0)


def _espuma(x, f):
    """Onda pequena da espuma: periodo 8 px, anda -1 px por quadro (contra a crista), entao a
    espuma engrossa e afina em lugares diferentes a cada quadro."""
    return math.sin(TAU * (2 * x + 2 * f) / 16.0 + 0.7)


def topo(x, f):
    """Linha onde a agua comeca na coluna x (0 = crista, 1 = meio, 2 = cavado)."""
    a = _crista(x, f)
    return 0 if a > 0.38 else (2 if a < -0.38 else 1)


def _onda(g, f):
    """Agua abaixo do topo de cada coluna, espuma de 1-2 px e carneirinho no pico."""
    for x in range(Q):
        t = topo(x, f)
        for y in range(t, Q):
            g[y][x] = AGUA
        g[t][x] = CLARA                       # espuma: 1 px sempre
        if _espuma(x, f) > 0.0:               # e 2 px onde a onda pequena passa
            g[t + 1][x] = CLARA
        a = _crista(x, f)
        da = math.cos(TAU * (x - f) / 16.0)
        if a > 0.8 and da > -0.45:            # carneirinho no pico (lado da luz, esquerda)
            g[t][x] = BRANCO


def _volume(g, f):
    """No pe do lado de tras da crista (onde o topo desce para a direita), 1 px de agua funda
    logo abaixo da espuma, so na coluna do degrau."""
    for x in range(Q):
        t, t2 = topo(x, f), topo((x + 1) % Q, f)
        if t2 > t and t == 0:
            y = t + 2 if g[t + 1][x] == CLARA else t + 1
            g[y + 1][x] = FUNDA


def _marolas(g, f):
    # marola: tracos curtos 2ce8f5 na linha 5 andando para a esquerda (2 px/quadro, periodo 8)
    # que crescem e encolhem no laco (1..3 px)
    comp = 1 + int(round(1 + math.sin(TAU * f / 16.0)))
    for x in range(Q):
        if (x + 2 * f) % 8 < comp:
            g[5][x] = CLARA
    # segunda marola mais funda (linha 8), devagar e no sentido da crista
    for x in range(Q):
        if (x - f + 5) % 16 < 2:
            g[8][x] = CLARA


def _cruz(g, x0, y0):
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        g[y0 + dy][(x0 + dx) % Q] = BRANCO


def _faiscas(g, f):
    """Faiscas embutidas (ponto -> cruz -> ponto), duas por tile com fase propria."""
    for x0, y0, fase in ((4, 3, 2), (11, 6, 10)):
        k = (f - fase) % N
        if k in (0, 4):
            g[y0][x0] = CLARA
        elif k in (1, 3):
            g[y0][x0] = BRANCO
        elif k == 2:
            _cruz(g, x0, y0)


def _bolha_e_fundo(g, f):
    # bolhinha subindo 1 px a cada 2 quadros pelo corpo, balancando de lado
    by = 12 - f // 2
    bx = 7 + (1 if (f // 4) % 2 else 0)
    if 6 < by < 11:
        g[by][bx] = CLARA
    # passagem para a agua funda em dither ordenado (fixa no tile: emenda nos lados e no corpo)
    for x in range(Q):
        if x % 4 == 2:
            g[11][x] = FUNDA
        if x % 2 == 0:
            g[12][x] = FUNDA
        if x % 2 == 1:
            g[13][x] = FUNDA
        if x % 4 != 0:
            g[14][x] = FUNDA
        g[15][x] = FUNDA


def superficie(f):
    g = _grade()
    _onda(g, f)
    _volume(g, f)
    _marolas(g, f)
    _faiscas(g, f)
    _bolha_e_fundo(g, f)
    return g


# ------------------------------------------------------------------ corpo do lago
# Faixas de reflexo: (linha base, fase, sentido, comprimento base). Duas faixas por tile (a cada
# 8 px) com tracos que ondulam 1 px para cima e para baixo; ladrilha nos 4 lados.
FAIXAS = ((3, 0, 1, 5), (11, 8, -1, 4))


def corpo(f):
    """Corpo do lago: fundo 124e89 com reflexos 0099db em tracos ondulados que andam devagar
    (cada faixa num sentido) e esticam/encolhem no laco; pontinhos soltos piscam entre elas.
    Periodo 16 em x, y e tempo."""
    g = [[FUNDA] * Q for _ in range(Q)]
    for y0, fase, sentido, comp in FAIXAS:
        n = comp + int(round(1.5 * math.sin(TAU * (f + fase) / 16.0)))
        x0 = (sentido * f + fase) % Q
        for i in range(n):
            x = (x0 + i) % Q
            dy = int(round(math.sin(TAU * (x + f) / 8.0 + fase)))
            g[(y0 + dy) % Q][x] = AGUA
        # segundo traco, curto, meio tile adiante
        for i in range(max(1, n - 3)):
            x = (x0 + 8 + i) % Q
            dy = int(round(math.sin(TAU * (x - f) / 8.0)))
            g[(y0 + 1 + dy) % Q][x] = AGUA
    # pontinhos de luz que acendem e apagam (cada um 4 quadros acesos, fases alternadas)
    for x, y, fase in ((6, 7, 0), (14, 1, 4), (2, 14, 8), (10, 15, 12)):
        if (f - fase) % N < 4:
            g[y][x] = AGUA
    return g


# ------------------------------------------------------------------ saida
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


def pecas():
    return {"agua": [superficie(f) for f in range(N)],
            "agua_corpo": [corpo(f) for f in range(N)]}


def lago(p, f, tw=5, th=4, ceu=(139, 155, 180, 255)):
    """Mock do lago no jogo: superficie em cima (com a defasagem de 4 quadros por tile que o
    agua.gd usa) e o corpo embaixo; o ceu aparece nos vaos da onda."""
    im = Image.new("RGBA", (tw * Q, th * Q + 8), ceu)
    for i in range(tw):
        for j in range(1, th):
            im.paste(para_img(p["agua_corpo"][f]), (i * Q, 8 + j * Q))
        sup = para_img(p["agua"][(f + i * 4) % N])
        im.paste(sup, (i * Q, 8), sup)
    return im


def distintos(quadros):
    return len({tuple(tuple(r) for r in g) for g in quadros})


def _ladrilho_3x2(g):
    """Um quadro da tira ladrilhado 3x2 sobre o ceu, ampliado 8x."""
    im = Image.new("RGBA", (3 * Q, 2 * Q), (139, 155, 180, 255))
    t = para_img(g)
    for i, j in itertools.product(range(3), range(2)):
        im.paste(t, (i * Q, j * Q), t)
    return im.resize((im.width * 8, im.height * 8), Image.NEAREST)


def _gifs(p):
    """GIFs: o lago montado (16 fps no jogo) e cada tira ladrilhada 3x2."""
    quadros = [lago(p, f).resize((5 * Q * 6, (4 * Q + 8) * 6), Image.NEAREST) for f in range(N)]
    quadros[0].save(os.path.join(OUT, "revisao_07_lago.gif"), save_all=True,
                    append_images=quadros[1:], duration=62, loop=0, disposal=1)
    for nome, qs in p.items():
        fr = [_ladrilho_3x2(g) for g in qs]
        fr[0].save(os.path.join(OUT, "revisao_07_%s.gif" % nome), save_all=True,
                   append_images=fr[1:], duration=62, loop=0, disposal=1)


def main():
    p = pecas()
    for nome, qs in p.items():
        print("%-11s %d desenhos distintos em %d quadros" % (nome, distintos(qs), len(qs)))
        assert distintos(qs) == N, nome
        # emendas: periodo horizontal (coluna 15 com a 0 e uma onda continua) e vertical do corpo
    # previa: tiras ampliadas 8x + mock do lago em 4 quadros
    E = 8
    tiras = [tira(qs) for qs in p.values()]
    mocks = [lago(p, f) for f in (0, 4, 8, 12)]
    W = max(N * Q * E, sum(m.width * 4 + 16 for m in mocks))
    H = len(tiras) * (Q * E + 16) + mocks[0].height * 4 + 16
    prev = Image.new("RGBA", (W, H), (40, 40, 48, 255))
    y = 0
    for t in tiras:
        prev.paste(t.resize((t.width * E, t.height * E), Image.NEAREST), (0, y))
        y += Q * E + 16
    x = 0
    for m in mocks:
        prev.paste(m.resize((m.width * 4, m.height * 4), Image.NEAREST), (x, y))
        x += m.width * 4 + 16
    prev.save(os.path.join(OUT, "revisao_07.png"))
    _gifs(p)
    if "--salvar" in sys.argv:
        for nome, qs in p.items():
            tira(qs).save(os.path.join(ARTE, nome + ".png"))
        print("salvo em assets/sprites/arte/:", ", ".join(sorted(p)))
    print("previa: tools/arte/saida/revisao_07.png")


if __name__ == "__main__":
    main()
