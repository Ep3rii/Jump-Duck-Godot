"""Revisao de arte, lote 24 (BREJO): camadas do parallax do brejo (scripts/cenario/parallax.gd, peca
"brejo" dos temas Brejo e Base da torre).

Pecas (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255; tiras que emendam na
horizontal, como fundo/colinas_longe.png e colinas_perto.png):
  fundo/brejo_longe.png  512x90  no lugar das colinas de longe: brejo raso e plano (terra baixa
                         3a4466 com espelhos d'agua 5a6988) e silhuetas de arvores mortas e de
                         mangues ao longe (262b44/3a4466) com galhos finos. A ultima linha e a cor
                         que o parallax usa para encher embaixo da tira.
  fundo/brejo_perto.png  512x75  no lugar das colinas de perto: margem escura do brejo com
                         mangues de raiz-escora (193c3e/265c42), moitas de junco e taboa
                         (265c42/3e8948 com espigas 733e39) e poças com reflexo.
  fundo/nevoa.png        128x16  faixa de nevoa em quadriculado (pixels c0cbdc soltos em dither
                         ordenado, cada vez mais ralos para cima e para baixo; alfa 0/255) que
                         o parallax desenha em faixas baixas rolando devagar.

Uso: python tools/arte/revisao_24_brejo_fundo.py [--salvar]
  sem argumento: previa em tools/arte/saida/revisao_24_brejo_fundo.png (as camadas montadas
  sobre o ceu do brejo)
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
TAU = 2 * math.pi
W = 512


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in ENDESGA32, h
    return t + (255,)


BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def onda(x, termos):
    return sum(a * math.sin(TAU * (k * x / W) + f) for a, k, f in termos)


class Tela:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.p = [[None] * w for _ in range(h)]

    def put(self, x, y, cor):
        x, y = int(x) % self.w, int(y)
        if 0 <= y < self.h:
            self.p[y][x] = cor

    def get(self, x, y):
        x = int(x) % self.w
        return self.p[y][x] if 0 <= y < self.h else None

    def linha(self, x0, y0, x1, y1, cor, gr=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(n + 1):
            t = i / n
            for k in range(gr):
                self.put(round(x0 + (x1 - x0) * t) + k, round(y0 + (y1 - y0) * t), cor)

    def img(self):
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        px = im.load()
        for y, x in itertools.product(range(self.h), range(self.w)):
            if self.p[y][x] is not None:
                px[x, y] = self.p[y][x]
        return im


def arvore_seca(t, x, pe, alto, cor, semente):
    t.linha(x, pe, x + (semente % 3) - 1, pe - alto, cor, 2 if alto > 30 else 1)
    n = 3 + semente % 3
    for i in range(n):
        y = pe - alto * (0.45 + 0.5 * i / n)
        lado = 1 if (i + semente) % 2 else -1
        comp = 4 + (semente * (i + 3)) % 7
        t.linha(x, y, x + lado * comp, y - comp * 0.7, cor)
        t.linha(x + lado * comp, y - comp * 0.7, x + lado * (comp + 2), y - comp * 0.7 - 3, cor)


def _tufo_copa(t, cx, cy, rr, cor_copa):
    """Um tufo da copa: elipse cheia, um pouco achatada na vertical."""
    for yy, xx in itertools.product(range(-int(rr), int(rr) + 1), range(-int(rr), int(rr) + 1)):
        if xx * xx + (yy * 1.4) ** 2 <= rr * rr:
            t.put(cx + xx, cy + yy, cor_copa)


def mangue(t, x, pe, alto, larg, cor, cor_copa, semente):
    """Mangue de silhueta: raizes-escora em arco abertas em leque, tronco curto e copa cheia em
    tufos (varios circulos encostados)."""
    topo_raiz = pe - max(5, alto // 3)
    for k in range(-3, 4):
        xa = x + k * max(2, larg // 5)
        meio = (x + xa) / 2.0
        t.linha(x, topo_raiz, meio, topo_raiz + 1, cor)
        t.linha(meio, topo_raiz + 1, xa, pe, cor)
    t.linha(x, topo_raiz, x, pe - alto, cor, 2)
    cy = pe - alto
    tufos = [(-larg * 0.55, 1, 0.5), (larg * 0.55, 1, 0.5), (-larg * 0.2, -2, 0.62),
             (larg * 0.25, -1, 0.6), (0, -4, 0.45)]
    for dx, dy, r in tufos:
        rr = larg * r * (0.85 + 0.15 * ((semente + int(dx)) % 3))
        _tufo_copa(t, x + dx, cy + dy, rr, cor_copa)


def _enche_coluna(t, x, y0, h, cor):
    for y in range(y0, h):
        t.put(x, y, cor)


def _espelhos(t, x, chao_x, h, espelho):
    """Espelhos d'agua rasos (faixas claras) no meio da terra baixa."""
    for y0 in (chao_x + 6, chao_x + 14):
        if math.sin(TAU * 9 * x / W + y0) > 0.55 and y0 < h - 2:
            t.put(x, y0, espelho)


def brejo_longe():
    h = 90
    t = Tela(W, h)
    TERRA, ESPELHO, SIL, SIL_ESC = c("3a4466"), c("5a6988"), c("3a4466"), c("262b44")
    chao = [int(64 + onda(x, [(2.0, 3, 0.4), (1.2, 7, 1.9), (0.6, 13, 0.2)])) for x in range(W)]
    for x in range(W):
        _enche_coluna(t, x, chao[x], h, TERRA)
        _espelhos(t, x, chao[x], h, ESPELHO)
    # silhuetas: arvores mortas e mangues ao longe
    for i, xb in enumerate(range(20, W, 64)):
        xx = xb + (i * 23) % 30
        if i % 2 == 0:
            arvore_seca(t, xx, chao[xx % W], 26 + (i * 7) % 22, SIL_ESC, i)
        else:
            mangue(t, xx, chao[xx % W] + 1, 16 + (i * 5) % 8, 9 + i % 3, SIL_ESC, SIL_ESC, i)
    for i, xb in enumerate(range(50, W, 96)):
        arvore_seca(t, xb, chao[xb % W], 12 + i % 4 * 3, SIL, i + 7)
    # a ultima linha e a cor de encher
    for x in range(W):
        t.put(x, h - 1, TERRA)
    return t.img()


def _poca(t, chao, x0, larg, poca, poca_luz):
    """Poca na margem com reflexo."""
    for x in range(x0, x0 + larg):
        y = chao[x % W] + 5
        t.put(x, y, poca)
        t.put(x, y + 1, poca if (x - x0) % 7 else poca_luz)
        if x0 + 3 < x < x0 + larg - 3:
            t.put(x, y + 2, poca)


def _moita(t, chao, i, xb, cores):
    """Moita de junco e taboa: hastes finas, ponta clara e algumas espigas."""
    junco, junco_claro, espiga = cores
    n = 4 + i % 3
    for k in range(n):
        x = xb + k * 2
        alto = 9 + ((i * 5 + k * 3) % 8)
        curva = 1 if (i + k) % 3 == 0 else 0
        base = chao[x % W]
        t.linha(x, base, x + curva, base - alto, junco)
        t.put(x + curva, base - alto, junco_claro)
        if (i + k) % 4 == 1:
            t.put(x + curva, base - alto + 2, espiga)
            t.put(x + curva, base - alto + 3, espiga)


def brejo_perto():
    h = 75
    t = Tela(W, h)
    MARGEM, ESC, JUNCO, JUNCO_CLARO, ESPIGA = c("193c3e"), c("193c3e"), c("265c42"), c("3e8948"), c("733e39")
    POCA, POCA_LUZ = c("3a4466"), c("5a6988")
    chao = [int(56 + onda(x, [(3.0, 2, 1.1), (1.6, 5, 0.3), (0.8, 11, 2.2)])) for x in range(W)]
    for x in range(W):
        _enche_coluna(t, x, chao[x], h, MARGEM)
    for x0, larg in ((70, 26), (230, 34), (400, 22)):
        _poca(t, chao, x0, larg, POCA, POCA_LUZ)
    # mangues escuros de raiz-escora
    for i, xb in enumerate((40, 170, 300, 450)):
        mangue(t, xb, chao[xb] + 2, 26 + (i * 9) % 10, 14 + i % 3 * 2, ESC, JUNCO, i)
        # luz na copa (folhas de cima)
        cy = chao[xb] + 2 - (26 + (i * 9) % 10) - 9
        for xx in range(-8, 9, 3):
            t.put(xb + xx, cy + (abs(xx) // 4), JUNCO_CLARO)
    # moitas de junco e taboa
    for i, xb in enumerate(range(8, W, 22)):
        _moita(t, chao, i, xb, (JUNCO, JUNCO_CLARO, ESPIGA))
    for x in range(W):
        t.put(x, h - 1, MARGEM)
    return t.img()


def nevoa():
    """Faixa de 16 linhas: mais densa no meio (linhas 6-9) e rala nas pontas; o desenho em x
    tem nuvenzinhas (a densidade sobe e desce ao longo da faixa) e emenda a cada 128 px."""
    w, h = 128, 16
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    NEV = c("c0cbdc")
    for y, x in itertools.product(range(h), range(w)):
        perfil = 1.0 - abs(y - 7.5) / 8.0
        nuvem = 0.55 + 0.45 * math.sin(TAU * x / 64.0 + 0.7 * math.sin(TAU * x / 128.0))
        dens = perfil * nuvem * 0.55
        if BAYER[y % 4][x % 4] / 16.0 < dens:
            px[x, y] = NEV
    return im


def main():
    longe = brejo_longe()
    perto = brejo_perto()
    nev = nevoa()
    # previa: ceu do brejo (faixas da hora "Brejo" do parallax), longe, nevoa, perto, nevoa
    ceu = ["3a4466", "5a6988", "8b9bb4", "8b9bb4", "c0cbdc"]
    faixas = [0.0, 0.24, 0.44, 0.6, 0.74]
    vw, vh = 384, 216
    prev = Image.new("RGBA", (vw, vh), (0, 0, 0, 255))
    for i, f in enumerate(faixas):
        y0 = int(vh * f)
        y1 = vh if i == 4 else int(vh * faixas[i + 1])
        prev.paste(c(ceu[i]), (0, y0, vw, y1))
    prev.alpha_composite(longe.crop((0, 0, vw, 90)), (0, vh - 54 - 90 + 40))
    for x in range(0, vw, 128):
        prev.alpha_composite(nev, (x, vh - 70))
    prev.alpha_composite(perto.crop((100, 0, 100 + vw, 75)), (0, vh - 75))
    for x in range(0, vw, 128):
        prev.alpha_composite(nev, ((x + 40) % vw, vh - 22))
    z = 3
    big = Image.new("RGBA", (W, vh + 90 + 75 + 30), (40, 40, 40, 255))
    big.alpha_composite(prev, (0, 0))
    big.alpha_composite(longe, (0, vh + 6))
    big.alpha_composite(perto, (0, vh + 6 + 90 + 6))
    big.alpha_composite(nev, (0, vh + 6 + 90 + 6 + 75 + 2)) if vh + 6 + 90 + 6 + 75 + 2 + 16 <= big.height else None
    big.resize((big.width * z, big.height * z), Image.NEAREST).save(os.path.join(OUT, "revisao_24_brejo_fundo.png"))
    if "--salvar" in sys.argv:
        longe.save(os.path.join(ARTE, "fundo", "brejo_longe.png"))
        perto.save(os.path.join(ARTE, "fundo", "brejo_perto.png"))
        nev.save(os.path.join(ARTE, "fundo", "nevoa.png"))
        print("gravados fundo/brejo_longe, fundo/brejo_perto e fundo/nevoa")


if __name__ == "__main__":
    main()
