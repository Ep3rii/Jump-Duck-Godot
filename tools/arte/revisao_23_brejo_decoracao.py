"""Revisao de arte, lote 23 (BREJO): decoracao do brejo e detalhes do ambiente.

Pecas (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255; laco de 16 quadros distintos
nas animadas). Origem de cada uma em scripts/cenario/decoracao.gd (tipos novos 17..23):
  cenario/arvore_morta.png   48x64 x16  arvore seca retorcida (madeira 3e2731/733e39/b86f50) com
                             barba-de-velho (musgo pendurado 3e8948/265c42) balancando nos galhos.
                             Pe no meio da base do quadro.
  cenario/taboa.png          16x28 x16  moita de taboa (folhas finas e as espigas marrons c28569/
                             733e39) balancando com o vento; contorno de folha 193c3e.
  cenario/cogumelos.png      16x10 x3   tres grupinhos de cogumelos do brejo (estaticos, escolhidos
                             pela posicao): pardos, claros e um com chapeu verde-musgo.
  cenario/toco.png           24x16 x2   toco cortado com aneis e musgo (2 variacoes, estaticas).
  cenario/vitoria_regia.png  32x8  x16  folha redonda boiando com borda virada e uma flor rosa que
                             abre e fecha; a linha 5 do quadro e a linha d'agua (origem na
                             superficie, scripts/cenario/decoracao.gd).
  folhas_agua.png            16x6  x16  duas folhinhas boiando que giram devagar e balancam com a
                             agua (scripts/cenario/agua.gd espalha em alguns tiles do brejo; a linha 3 do
                             quadro e a linha d'agua).
  ambiente/decalques_brejo.png  8x8, 16 por linha (como decalques_chao.png):
                             linha 0 capim ralo do brejo (base em (4,7)), linha 1 broto de junco,
                             linha 2 estaticos: 0 cogumelinho, 1 pocinha, 2 raiz saindo do chao,
                             3 pedra molhada com musgo.
  ambiente/vagalume.png      8x8 x16  vaga-lume: corpo escuro e a luz fee761/feae34 pulsando
                             (acende, brilha com a auréola de 1 px, apaga). Centro (4,4).

Uso: python tools/arte/revisao_23_brejo_decoracao.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_23_brejo_decoracao.png
"""
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.contorno import CONTORNO, CONTORNO_FOLHA, contorna  # noqa: E402
from pixelkit.paleta import ENDESGA32  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)

N = 16
TAU = 2 * math.pi


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in ENDESGA32, h
    return t + (255,)


CONT = c(CONTORNO)
FOLHA_CONT = c(CONTORNO_FOLHA)
MADEIRA_ESC = c("3e2731")
MADEIRA = c("733e39")
MADEIRA_LUZ = c("b86f50")
MADEIRA_CLARA = c("c28569")
VERDE_CLARO = c("63c74d")
VERDE = c("3e8948")
VERDE_ESC = c("265c42")
ROSA = c("f6757a")
ROSA_ESC = c("b55088")
AMARELO = c("fee761")
LARANJA = c("feae34")
CREME = c("ead4aa")
AGUA_ESC = c("3a4466")
AGUA = c("5a6988")
AGUA_LUZ = c("8b9bb4")


class G:
    """Grade de pixels (None = vazio)."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.p = [[None] * w for _ in range(h)]

    def put(self, x, y, cor):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[y][x] = cor

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.p[y][x]
        return None

    def linha(self, x0, y0, x1, y1, cor, grossura=1):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(int(n * 2) + 1):
            t = i / (n * 2)
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            for k in range(grossura):
                self.put(x + k, y, cor)

    def contorna(self, cor, sem_baixo=False):
        contorna(self.p, cor, sem_baixo=sem_baixo)
        return self

    def img(self):
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        px = im.load()
        for y in range(self.h):
            for x in range(self.w):
                if self.p[y][x] is not None:
                    px[x, y] = self.p[y][x]
        return im

    def chave(self):
        return tuple(tuple(r) for r in self.p)


def tira(gs):
    w, h = gs[0].w, gs[0].h
    out = Image.new("RGBA", (w * len(gs), h), (0, 0, 0, 0))
    for i, g in enumerate(gs):
        out.paste(g.img(), (i * w, 0))
    return out


def distintos(gs):
    return len({g.chave() for g in gs})


# ------------------------------------------------------------------ arvore morta
GALHOS = [  # (x0, y0, x1, y1, grossura) a partir do tronco
    (23, 30, 10, 18, 2), (10, 18, 4, 14, 1), (10, 18, 9, 9, 1), (24, 24, 38, 13, 2),
    (38, 13, 45, 10, 1), (38, 13, 36, 5, 1), (24, 18, 21, 4, 2), (21, 4, 17, 1, 1),
    (21, 9, 27, 3, 1), (23, 40, 10, 34, 1),
]
BARBAS = [(6, 15, 7, 0), (11, 19, 9, 5), (33, 15, 8, 3), (43, 11, 10, 9), (36, 7, 6, 12),
          (19, 6, 7, 7), (26, 5, 5, 2)]


def arvore_morta(f):
    g = G(48, 64)
    # tronco retorcido que alarga no pe (raizes)
    for y in range(18, 64):
        meio = 24 + int(round(1.5 * math.sin(y * 0.16)))
        larg = 3 + (y - 18) // 14 + (3 if y > 57 else 0) + (2 if y > 61 else 0)
        for x in range(meio - larg // 2, meio + (larg + 1) // 2):
            lado = x - (meio - larg // 2)
            cor = MADEIRA_LUZ if lado == 0 else (MADEIRA_ESC if lado >= larg - 1 else MADEIRA)
            if (x * 3 + y) % 11 == 0 and 0 < lado < larg - 1:
                cor = MADEIRA_ESC
            g.put(x, y, cor)
    for x0, y0, x1, y1, gr in GALHOS:
        g.linha(x0, y0, x1, y1, MADEIRA, gr)
        g.linha(x0, y0 - 1 if gr > 1 else y0, x1, y1 - (1 if gr > 1 else 0), MADEIRA_LUZ if gr > 1 else MADEIRA)
    g.contorna(CONT, sem_baixo=True)
    # buraco no tronco
    for x, y in ((24, 40), (25, 40), (24, 41), (25, 41), (24, 42)):
        g.put(x, y, MADEIRA_ESC)
    g.put(23, 40, CONT)
    # barba-de-velho pendurada: fios que balancam (cada um no seu tempo)
    for x0, y0, comp, fase in BARBAS:
        for k in range(comp):
            s = math.sin(TAU * (f + fase) / 16.0)
            dx = int(round(s * k / max(1, comp - 1) * 1.6))
            cor = VERDE if k % 3 else VERDE_ESC
            g.put(x0 + dx, y0 + k, cor)
            if k < comp - 2 and k % 2 == 0:
                g.put(x0 + dx + 1, y0 + k, VERDE_ESC)
        g.put(x0 + int(round(math.sin(TAU * (f + fase) / 16.0) * 1.6)), y0 + comp, FOLHA_CONT)
    return g


# ------------------------------------------------------------------ taboa
def taboa(f):
    g = G(16, 28)
    hastes = [(4, 20, 0, True), (8, 26, 5, True), (11, 17, 10, False), (6, 14, 3, False),
              (13, 12, 8, False)]
    for xb, alto, fase, espiga in hastes:
        s = math.sin(TAU * (f + fase) / 16.0)
        for k in range(alto):
            dx = int(round(s * (k / alto) ** 2 * 2.2))
            x, y = xb + dx, 27 - k
            g.put(x, y, VERDE if k % 4 else VERDE_ESC)
            if espiga and alto - 8 <= k < alto - 3:
                g.put(x, y, MADEIRA)
                g.put(x + 1, y, MADEIRA_CLARA if k % 2 else MADEIRA_LUZ)
            elif not espiga and k > alto - 4:
                g.put(x, y, VERDE_CLARO)
    g.contorna(FOLHA_CONT, sem_baixo=True)
    return g


# ------------------------------------------------------------------ cogumelos
def cogumelos(var):
    g = G(16, 10)
    cores = [(MADEIRA_LUZ, MADEIRA_CLARA), (CREME, MADEIRA_CLARA), (VERDE, VERDE_CLARO)][var]
    grupos = [[(4, 4, 3), (10, 6, 2), (13, 7, 1)], [(5, 5, 2), (9, 3, 3)], [(3, 6, 2), (8, 4, 3), (12, 6, 2)]][var]
    for x, topo, r in grupos:
        for y in range(topo + 1, 9):
            g.put(x, y, CREME)
        for dx in range(-r, r + 1):
            g.put(x + dx, topo, cores[0])
        for dx in range(-r + 1, r):
            g.put(x + dx, topo - 1, cores[1] if dx < 0 else cores[0])
    g.contorna(CONT, sem_baixo=True)
    return g


# ------------------------------------------------------------------ toco
def toco(var):
    g = G(24, 16)
    for y in range(5, 16):
        e = 5 - (2 if y > 12 else 0) - (1 if y > 14 else 0)
        d = 18 + (2 if y > 12 else 0) + (1 if y > 14 else 0)
        for x in range(e, d + 1):
            cor = MADEIRA_LUZ if x == e else (MADEIRA_ESC if x == d else MADEIRA)
            if (x + y * 2 + var) % 7 == 0 and e < x < d:
                cor = MADEIRA_ESC
            g.put(x, y, cor)
    # topo cortado com aneis
    for x in range(6, 18):
        g.put(x, 4, MADEIRA_CLARA)
        g.put(x, 5, CREME if 8 < x < 15 else MADEIRA_CLARA)
    for x in (10, 11, 12, 13):
        g.put(x, 5, MADEIRA_CLARA)
    g.put(11, 5, MADEIRA)
    g.contorna(CONT, sem_baixo=True)
    musgo = [(6, 6), (7, 6), (6, 7), (5, 8), (6, 8)] if var == 0 else [(16, 7), (17, 7), (17, 8), (18, 9), (15, 6)]
    for x, y in musgo:
        g.put(x, y, VERDE if (x + y) % 2 else VERDE_ESC)
    if var == 1:
        for x, y, cor in ((9, 3, MADEIRA_LUZ), (10, 3, MADEIRA_LUZ), (9, 2, CONT), (10, 2, CONT),
                          (8, 3, CONT), (11, 3, CONT)):
            g.put(x, y, cor)
    return g


# ------------------------------------------------------------------ vitoria-regia
def vitoria_regia(f):
    g = G(32, 8)
    agua = 5
    bob = 1 if math.sin(TAU * f / 16.0) > 0.4 else 0
    # folha redonda (elipse achatada) com a borda virada e o corte em V
    for x in range(3, 29):
        dx = (x - 16) / 13.0
        if abs(dx) > 1:
            continue
        y = agua - 1 + bob
        g.put(x, y, VERDE)
        g.put(x, y + 1, VERDE_ESC if abs(dx) > 0.85 else VERDE)
        if abs(dx) < 0.9:
            g.put(x, y - 1, VERDE_CLARO if x % 5 else VERDE)
    for x in (16, 17):
        g.put(x, agua - 2 + bob, None)
    # veios
    for x in (9, 13, 20, 24):
        g.put(x, agua - 1 + bob, VERDE_ESC)
    g.contorna(FOLHA_CONT, sem_baixo=False)
    # flor que abre e fecha
    k = (f // 2) % 8
    abertura = [0, 1, 2, 3, 3, 2, 1, 0][k]
    fx, fy = 22, agua - 3 + bob
    g.put(fx, fy, ROSA)
    g.put(fx, fy - 1, ROSA)
    for a in range(1, abertura + 1):
        g.put(fx - a, fy - (1 if a == 1 else 0), ROSA)
        g.put(fx + a, fy - (1 if a == 1 else 0), ROSA_ESC if a > 1 else ROSA)
    if abertura >= 2:
        g.put(fx, fy - 1, AMARELO)
    g.put(fx, fy - 2, CONT)
    # marola em volta (na linha d'agua, fora da folha)
    for lado, x0 in ((-1, 2), (1, 29)):
        x = x0 + lado * ((f // 4) % 3)
        if g.get(x, agua + 1) is None:
            g.put(x, agua + 1, VERDE)
    # brilho da nata correndo por baixo da folha (1 px por quadro: cada quadro e um desenho)
    g.put(4 + (f * 3) % 24, 7, VERDE)
    return g


# ------------------------------------------------------------------ folhas na agua
def folhas_agua(f):
    g = G(16, 6)
    for x0, fase, cor in ((3, 0, VERDE), (10, 6, MADEIRA_LUZ)):
        k = (f + fase) % 16
        bob = 1 if math.sin(TAU * k / 16.0) > 0.3 else 0
        giro = k // 4  # 4 posicoes da folha girando
        formas = [[(0, 0), (1, 0), (2, 0), (1, -1)], [(0, -1), (1, 0), (2, 0), (1, -1)],
                  [(0, 0), (1, 0), (2, 0), (1, 1)], [(0, 0), (1, -1), (2, 0), (1, 0)]]
        for dx, dy in formas[giro]:
            g.put(x0 + dx + (k % 2 if giro == 1 else 0), 3 + dy + bob, cor)
        g.put(x0 + 1, 4 + bob, VERDE_ESC if cor == VERDE else MADEIRA)
    g.contorna(FOLHA_CONT)
    # marolinha correndo na linha d'agua (1 px por quadro)
    x = f % 16
    if g.get(x, 5) is None:
        g.put(x, 5, VERDE)
    else:
        g.put((x + 8) % 16, 5, VERDE)
    return g


# ------------------------------------------------------------------ decalques do brejo
def capim(f):
    g = G(8, 8)
    for xb, alto, fase in ((2, 5, 0), (4, 6, 1), (5, 4, 3)):
        s = math.sin(TAU * (f + fase) / 16.0)
        for k in range(alto):
            dx = int(round(s * (k / alto) * 1.4)) if k > 1 else 0
            g.put(xb + dx, 7 - k, VERDE if k % 2 else VERDE_ESC)
    g.put(3, 7, VERDE_ESC)
    return g


def broto_junco(f):
    """Broto de junco com a pontinha marrom e duas folhas curtas, cada haste no seu tempo."""
    g = G(8, 8)
    for xb, alto, alta, fase in ((4, 7, True, 0), (2, 4, False, 2), (6, 3, False, 6)):
        s = math.sin(TAU * (f + fase) / 16.0)
        for k in range(alto):
            dx = int(round(s * (k / alto) * 1.5)) if k > 1 else 0
            cor = (VERDE if k < 5 else MADEIRA) if alta else VERDE_ESC
            g.put(xb + dx, 7 - k, cor)
    return g


def estaticos():
    out = []
    g = G(8, 8)  # cogumelinho
    for y in (5, 6, 7):
        g.put(4, y, CREME)
    for x in (2, 3, 4, 5, 6):
        g.put(x, 4, MADEIRA_LUZ)
    for x in (3, 4, 5):
        g.put(x, 3, MADEIRA_CLARA)
    out.append(g)
    g = G(8, 8)  # pocinha
    for x in range(1, 7):
        g.put(x, 7, AGUA_ESC)
    for x in range(2, 6):
        g.put(x, 6, AGUA)
    g.put(3, 6, AGUA_LUZ)
    out.append(g)
    g = G(8, 8)  # raiz saindo do chao
    for x, y in ((1, 7), (2, 6), (3, 5), (4, 5), (5, 6), (6, 7)):
        g.put(x, y, MADEIRA_LUZ)
    for x, y in ((2, 7), (3, 6), (4, 6), (5, 7)):
        g.put(x, y, MADEIRA_ESC)
    out.append(g)
    g = G(8, 8)  # pedra molhada com musgo
    for x in range(2, 7):
        g.put(x, 7, AGUA)
    for x in range(3, 6):
        g.put(x, 6, AGUA_LUZ if x == 3 else AGUA)
    g.put(5, 5, VERDE)
    g.put(4, 5, VERDE_ESC)
    out.append(g)
    return out


# ------------------------------------------------------------------ vaga-lume
def vagalume(f):
    """Vaga-lume batendo as asas (4 posicoes) com a luz do rabo pulsando: apagada (3e2731),
    morna (733e39/b86f50), acesa (feae34) e no pico (fee761 com a aureola feae34)."""
    g = G(8, 8)
    luz = [0, 4, 1, 2, 3, 3, 3, 3, 2, 1, 4, 0, 4, 0, 5, 5][f]
    asa = f % 4
    rabo = {0: MADEIRA_ESC, 4: MADEIRA, 5: MADEIRA_LUZ, 1: LARANJA, 2: AMARELO, 3: AMARELO}[luz]
    g.put(3, 4, MADEIRA_ESC)
    g.put(4, 4, rabo)
    asas = [[(3, 3), (2, 3)], [(3, 2), (2, 2)], [(3, 2), (4, 2)], [(2, 4), (3, 3)]][asa]
    for x, y in asas:
        g.put(x, y, AGUA_LUZ)
    if luz >= 2 and luz <= 3:
        g.put(5, 4, LARANJA)
        if luz == 3:
            g.put(4, 5, LARANJA)
            g.put(4, 3, LARANJA)
    return g


def pecas():
    return {
        "cenario/arvore_morta": [arvore_morta(f) for f in range(N)],
        "cenario/taboa": [taboa(f) for f in range(N)],
        "cenario/cogumelos": [cogumelos(v) for v in range(3)],
        "cenario/toco": [toco(v) for v in range(2)],
        "cenario/vitoria_regia": [vitoria_regia(f) for f in range(N)],
        "folhas_agua": [folhas_agua(f) for f in range(N)],
        "ambiente/vagalume": [vagalume(f) for f in range(N)],
    }


def decalques():
    linhas = [[capim(f) for f in range(N)], [broto_junco(f) for f in range(N)], estaticos()]
    out = Image.new("RGBA", (8 * N, 8 * len(linhas)), (0, 0, 0, 0))
    for i, gs in enumerate(linhas):
        out.paste(tira(gs), (0, i * 8))
    for i, gs in enumerate(linhas[:2]):
        assert distintos(gs) == N, ("decalques linha", i, distintos(gs))
    return out


def main():
    ps = pecas()
    ims = {}
    for nome, gs in ps.items():
        d = distintos(gs)
        print("%-24s %2d quadros, %2d distintos" % (nome, len(gs), d))
        if len(gs) == N:
            assert d == N, nome
        ims[nome] = tira(gs)
    ims["ambiente/decalques_brejo"] = decalques()
    z = 4
    W = max(i.width for i in ims.values())
    H = sum(i.height + 6 for i in ims.values())
    prev = Image.new("RGBA", (W, H), (90, 105, 136, 255))
    y = 0
    for im in ims.values():
        prev.alpha_composite(im, (0, y))
        y += im.height + 6
    prev.resize((W * z, H * z), Image.NEAREST).save(os.path.join(OUT, "revisao_23_brejo_decoracao.png"))
    if "--salvar" in sys.argv:
        for nome, im in ims.items():
            im.save(os.path.join(ARTE, nome + ".png"))
        print("gravados:", ", ".join(ims))


if __name__ == "__main__":
    main()
