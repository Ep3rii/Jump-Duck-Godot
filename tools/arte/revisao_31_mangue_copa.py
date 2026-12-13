"""Revisao de arte, lote 31 (BREJO): COPA DO MANGUE de enfeite.

O mangue de enfeite (decoracao.gd tipo Mangue: mangue_base + tiles_h blocos de mangue_tronco)
terminava num corte reto no alto do tronco; na beira do brejo, com a torre ao fundo, parecia que
o telhado da torre estava em cima do tronco. Esta peca fecha o alto do tronco com uma copa larga
e baixa de mangue (folhas miudas em tufos), com galhos saindo do tronco por baixo das folhas.

  cenario/mangue_copa.png  80x44, 16 quadros (laco de vento): cada tufo balanca 1 px no seu tempo
                           e os brilhos 63c74d das folhas correm devagar. A base do quadro (as 8
                           ultimas linhas) cobre o alto do tronco de 48 px: o meio da peca (x 40)
                           fica no meio do tronco e a linha 36 do quadro e o topo do tronco.
Folhas 193c3e (contorno da familia folha) / 265c42 / 3e8948 / 63c74d; galhos 733e39 / b86f50
com contorno 3e2731 (familia madeira, so por baixo das folhas).

Uso: python tools/arte/revisao_31_mangue_copa.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_31_mangue_copa.png (a copa montada
  no mangue de enfeite, como na beira do brejo)
  --salvar: grava assets/sprites/arte/cenario/mangue_copa.png
"""
import itertools
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.contorno import CONTORNO, CONTORNO_FOLHA  # noqa: E402
from pixelkit.paleta import ENDESGA32  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)

N = 16
W, H = 80, 44
TOPO_TRONCO = 36  # linha do quadro onde fica o topo do tronco (as 8 de baixo cobrem o tronco)
MEIO = 40


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in ENDESGA32, h
    return t + (255,)


F_CONT = c(CONTORNO_FOLHA)
F_ESC = c("265c42")
F_MEIO = c("3e8948")
F_LUZ = c("63c74d")
M_CONT = c(CONTORNO)
CASCA = c("733e39")
CASCA_LUZ = c("b86f50")

# tufos: (x, y, raio x, raio y, fase do balanco)
TUFOS = [
    (40, 13, 17, 10, 0.0),
    (22, 19, 14, 9, 0.35),
    (58, 18, 15, 9, 0.7),
    (9, 27, 9, 7, 0.15),
    (71, 27, 9, 7, 0.55),
    (29, 29, 13, 8, 0.85),
    (52, 30, 13, 8, 0.25),
    (40, 35, 12, 6, 0.6),
    (17, 36, 8, 5, 0.45),
    (63, 36, 8, 5, 0.05),
]


def grade():
    return [[None] * W for _ in range(H)]


def _ruido(x, y):
    h = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFF) / 256.0


def _pinta_ramo(g, p0, p1, p2):
    """Uma curva de Bezier quadratica de casca, afinando da base para a ponta."""
    for i, dx in itertools.product(range(61), range(-2, 3)):
        t = i / 60.0
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        larg = 3.0 - 1.8 * t
        xx, yy = int(round(x + dx * 0.5)), int(round(y))
        if abs(dx * 0.5) <= larg * 0.5 and 0 <= xx < W and 0 <= yy < H:
            g[yy][xx] = CASCA_LUZ if dx < 0 else CASCA


def galhos(g):
    """Galhos que saem do topo do tronco (meio x 24..55) e somem dentro das folhas."""
    ramos = [((30, H - 1), (26, 30), (18, 24)), ((40, H - 1), (40, 28), (41, 18)),
             ((50, H - 1), (54, 30), (62, 24)), ((24, H - 1), (16, 36), (8, 31)),
             ((56, H - 1), (64, 36), (72, 31))]
    for p0, p1, p2 in ramos:
        _pinta_ramo(g, p0, p1, p2)
    # a base dos galhos e o proprio alto do tronco: uma faixa de casca na largura do miolo
    for y, x in itertools.product(range(TOPO_TRONCO, H), range(MEIO - 16, MEIO + 16)):
        g[y][x] = CASCA_LUZ if x < MEIO - 12 else CASCA
        if _ruido(x, y) < 0.18:
            g[y][x] = M_CONT


def _encosta(g, x, y, so_de):
    """O pixel vazio (x, y) tem um vizinho (4 lados) opaco que conta para o contorno?"""
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        xx, yy = x + dx, y + dy
        if not (0 <= xx < W and 0 <= yy < H) or g[yy][xx] is None:
            continue
        if so_de is None or g[yy][xx] in so_de:
            return True
    return False


def contorna(g, cor, so_de=None):
    """Contorno externo de 1 px (4 vizinhos) em volta dos pixels opacos (ou so dos de 'so_de')."""
    marca = []
    for y, x in itertools.product(range(H), range(W)):
        if g[y][x] is None and _encosta(g, x, y, so_de):
            marca.append((x, y))
    for x, y in marca:
        g[y][x] = cor


def _cor_folha(x, y, dx, dy):
    """Luz de cima/esquerda, com pintinhas escuras de folhas miudas."""
    s = -dx * 0.55 - dy * 0.8
    if s > 0.55:
        cor = F_LUZ if _ruido(x, y) < 0.35 else F_MEIO
    elif s > -0.15:
        cor = F_MEIO
    else:
        cor = F_ESC
    if cor is F_MEIO and _ruido(x + 3, y) < 0.10:
        cor = F_ESC
    return cor


def _pinta_tufo(g, dono, i, ang):
    """Tufo i com balanco de 1 px: os de cima mexem mais (x), os de baixo sobem e descem 1 px."""
    cx, cy, rx, ry, fase = TUFOS[i]
    ox = round(math.sin(ang + fase * 2 * math.pi) * (1.4 if cy < 22 else 1.0))
    oy = round(math.sin(ang * 2 + fase * 5) * 0.6) if cy >= 26 else 0
    for y, x in itertools.product(range(H - 1), range(1, W - 1)):
        dx = (x - cx - ox) / rx
        dy = (y - cy - oy) / ry
        # borda recortada em folhinhas: o raio muda com o angulo
        a = math.atan2(dy, dx)
        borda = 1.0 + 0.10 * math.sin(a * 7 + i) + 0.06 * math.sin(a * 13 + i * 2)
        if dx * dx + dy * dy <= borda * borda:
            dono[y][x] = i
            g[y][x] = _cor_folha(x, y, dx, dy)


def _separa_tufos(g, dono):
    """O tufo de cima (desenhado antes) ganha uma linha escura onde o de baixo encosta."""
    for y, x in itertools.product(range(1, H), range(W)):
        d, d_cima = dono[y][x], dono[y - 1][x]
        if d >= 0 and d_cima >= 0 and d != d_cima and TUFOS[d][1] > TUFOS[d_cima][1]:
            g[y][x] = F_ESC


def _brilhos(g, dono, f):
    """Brilhos correndo devagar pelas folhas de cima (deixa cada quadro diferente)."""
    for k in range(7):
        t = (f + k * 16 / 7.0) / N
        i = k % 4
        cx, cy, rx, ry, _ = TUFOS[i]
        a = math.pi * (1.05 + 0.5 * t) + k
        x = int(round(cx + math.cos(a) * rx * 0.55))
        y = int(round(cy + math.sin(a) * ry * 0.55))
        if 0 <= x < W and 0 <= y < H and g[y][x] in (F_MEIO, F_ESC) and dono[y][x] >= 0:
            g[y][x] = F_LUZ


def quadro(f):
    g = grade()
    galhos(g)
    contorna(g, M_CONT)
    ang = 2 * math.pi * f / N
    dono = [[-1] * W for _ in range(H)]
    for i in range(len(TUFOS)):
        _pinta_tufo(g, dono, i, ang)
    _separa_tufos(g, dono)
    _brilhos(g, dono, f)
    # contorno da familia folha so em volta das folhas (os galhos ja tem o deles)
    contorna(g, F_CONT, so_de={F_ESC, F_MEIO, F_LUZ})
    return g


def img(g):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for y, x in itertools.product(range(H), range(W)):
        if g[y][x] is not None:
            im.putpixel((x, y), g[y][x])
    return im


def distintos(qs):
    return len({q.tobytes() for q in qs})


def montagem(copa, f):
    """Copa sobre o mangue de enfeite (base + 3 troncos), com o fundo do brejo."""
    cen = os.path.join(ARTE, "cenario")
    t = Image.open(os.path.join(cen, "mangue_tronco.png")).convert("RGBA")
    b = Image.open(os.path.join(cen, "mangue_base.png")).convert("RGBA")
    out = Image.new("RGBA", (W + 16, H + 48 + 32 + 8), c("3a4466"))
    x_tr = (out.width - 48) // 2
    y_base = out.height - 32
    out.alpha_composite(b.crop((f * 48, 0, f * 48 + 48, 32)), (x_tr, y_base))
    for j in range(3):
        out.alpha_composite(t.crop(((j % 2) * 48, 0, (j % 2) * 48 + 48, 16)), (x_tr, y_base - 16 * (j + 1)))
    topo = y_base - 16 * 3
    out.alpha_composite(copa.crop((f * W, 0, f * W + W, H)), (x_tr + 24 - MEIO, topo - TOPO_TRONCO))
    return out


def main():
    qs = [img(quadro(f)) for f in range(N)]
    d = distintos(qs)
    print("mangue_copa %d desenhos distintos" % d)
    assert d == N
    tira = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
    for f, q in enumerate(qs):
        tira.alpha_composite(q, (f * W, 0))
    cenas = [montagem(tira, f) for f in (0, 4, 8, 12)]
    z = 4
    prev = Image.new("RGBA", (sum(cn.width + 8 for cn in cenas), cenas[0].height), (40, 40, 40, 255))
    x = 0
    for cn in cenas:
        prev.alpha_composite(cn, (x, 0))
        x += cn.width + 8
    prev.resize((prev.width * z, prev.height * z), Image.NEAREST).save(
        os.path.join(OUT, "revisao_31_mangue_copa.png"))
    if "--salvar" in sys.argv:
        tira.save(os.path.join(ARTE, "cenario", "mangue_copa.png"))
        print("gravado cenario/mangue_copa.png")


if __name__ == "__main__":
    main()
