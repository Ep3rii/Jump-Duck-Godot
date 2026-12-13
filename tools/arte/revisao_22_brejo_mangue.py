"""Revisao de arte, lote 22 (BREJO): RAIZES DE MANGUE, a peca grande organica que troca a coluna
de pedra de nadar por baixo da fase 3 (fase2.tscn). Mesmo desafio: o mangue e solido da
superficie para cima (e um pouco para baixo d'agua) e aberto embaixo, para passar mergulhando.

Pecas (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255), todas com 48 px de largura:
o MIOLO solido tem 32 px (x 8..39 do quadro = os 2 blocos de colisao de scripts/objetos/raizes_mangue.gd)
e 8 px de cada lado sao raizes finas que se abrem para fora (enfeite, nao colidem).
  cenario/mangue_tronco.png  48x16, 2 quadros (variacoes que emendam na vertical): tronco
                             retorcido com casca 733e39/b86f50, luz c28569 do lado esquerdo,
                             sulcos 3e2731, musgo e raizes aereas finas descendo pelos lados.
  cenario/mangue_base.png    48x32, 16 quadros: a linha d'agua fica na linha 16 do quadro. O tronco
                             se abre em raizes-escora em arco que entram na agua; entre elas, dentro
                             do miolo, a sombra do emaranhado (3e2731). Da linha 16 para baixo tudo
                             fica afogado (265c42/193c3e). Mexe: a nata 3e8948 batendo nas raizes e
                             as marolas saindo dos dois lados.
  cenario/mangue_raizes.png  48x16, 1 quadro (emenda na vertical): emaranhado afogado do miolo
                             (fundo 193c3e, raizes 265c42/3e8948) com as raizes finas dos lados.
  cenario/mangue_pontas.png  48x16, 16 quadros: o fim do emaranhado (borda irregular em cima) e as
                             pontas das raizes penduradas no vao de mergulho, balancando 1 px cada
                             uma no seu tempo. Fica logo ABAIXO do solido (nao colide).
Contorno de madeira 3e2731 fora d'agua e 193c3e (familia folha) dentro d'agua.

Uso: python tools/arte/revisao_22_brejo_mangue.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_22_brejo_mangue.png (com o mangue
  montado numa agua do brejo, como na fase 3)
  --salvar: grava os 4 PNGs em assets/sprites/arte/cenario/
"""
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
LW = 48          # largura das pecas
M0, M1 = 8, 39   # miolo solido (inclusive)
AGUA = 16        # linha d'agua na mangue_base


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in ENDESGA32, h
    return t + (255,)


CONT = c("3e2731")
SOMBRA = c("3e2731")
CASCA = c("733e39")
LUZ = c("b86f50")
MUSGO = c("3e8948")
MUSGO_ESC = c("265c42")
MUSGO_CLARO = c("63c74d")
AF_CONT = c("193c3e")
AF_ESC = c("193c3e")
AF = c("265c42")
AF_LUZ = c("3e8948")
NATA = c("3e8948")

AFOGA = {CONT: AF_CONT, SOMBRA: AF_ESC, CASCA: AF, LUZ: AF_LUZ, MUSGO: AF_LUZ, MUSGO_ESC: AF,
         MUSGO_CLARO: AF_LUZ}


def grade(w, h):
    return [[None] * w for _ in range(h)]


def bezier(p0, p1, p2, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        out.append((x, y, t))
    return out


def silhueta_raiz(mask, p0, p1, p2, r0, r1):
    """Marca na mascara (set de (x, y)) uma raiz em curva com raio r0 no comeco e r1 no fim."""
    for x, y, t in bezier(p0, p1, p2, 60):
        r = r0 + (r1 - r0) * t
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= r * r + 0.3:
                    mask.add((int(round(x + dx)), int(round(y + dy))))


def sombreia(g, mask, w, h, salt=0):
    """Pinta a mascara: casca no meio, luz do lado esquerdo (a luz vem da esquerda), sombra do
    lado direito e sulcos; depois o contorno de madeira por fora (4 vizinhos)."""
    dentro = {(x, y) for (x, y) in mask if 0 <= x < w and 0 <= y < h}
    for (x, y) in dentro:
        esq = (x - 1, y) not in dentro
        esq2 = (x - 2, y) not in dentro
        dir_ = (x + 1, y) not in dentro
        if esq:
            cor = LUZ
        elif esq2:
            cor = CASCA
        elif dir_:
            cor = SOMBRA
        else:
            cor = CASCA if (x * 7 + y * 3 + salt) % 9 else SOMBRA
        g[y][x] = cor
    for (x, y) in dentro:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if 0 <= n[0] < w and 0 <= n[1] < h and n not in dentro and g[n[1]][n[0]] is None:
                g[n[1]][n[0]] = CONT
    return dentro


# ------------------------------------------------------------------ tronco
# Colunas das raizes aereas finas (as mesmas no tronco e na base, ate encontrar a raiz-escora).
RAIZ_AEREA_E = 5
RAIZ_AEREA_D = 42


def tronco(var):
    w, h = LW, 16
    g = grade(w, h)
    for y in range(h):
        # beiradas onduladas (periodo 16: emenda na vertical)
        e = M0 + (1 if math.sin(2 * math.pi * (y + 4 * var) / 16.0) > 0.5 else 0)
        d = M1 - (1 if math.sin(2 * math.pi * (y + 9 + 3 * var) / 16.0) > 0.6 else 0)
        for x in range(M0, M1 + 1):
            if x < e or x > d:
                continue
            if x == e or x == d:
                cor = CONT
            elif x <= e + 2:
                cor = LUZ if x == e + 1 else CASCA
            elif x >= d - 3:
                cor = SOMBRA
            else:
                cor = CASCA
            # sulcos verticais retorcidos
            k = x - M0
            sulco = (k + int(round(1.2 * math.sin(2 * math.pi * (y + var * 5) / 16.0 + k * 0.9)))) % 6
            if sulco == 0 and e + 2 < x < d - 1:
                cor = SOMBRA
            elif sulco == 3 and e + 2 < x < d - 1 and (y + k) % 4 == 0:
                cor = LUZ
            g[y][x] = cor
    # musgo em placas (lado direito, onde fica a umidade)
    for (x, y) in (((30, 3), (31, 3), (30, 4), (32, 4), (31, 5)) if var == 0 else
                   ((28, 10), (29, 10), (29, 11), (30, 11), (28, 12))):
        g[y][x] = MUSGO if (x + y) % 2 else MUSGO_ESC
    # raizes aereas finas descendo pelos lados (contorno + 1 px de casca), sempre nas mesmas
    # colunas nos dois quadros: emendam numa raiz so, do topo ate a base (os quadros so variam
    # a casca, o musgo e os sulcos)
    for xr in (RAIZ_AEREA_E, RAIZ_AEREA_D):
        for y in range(h):
            g[y][xr] = CASCA if (y + var) % 5 else SOMBRA
            for xx in (xr - 1, xr + 1):
                if g[y][xx] is None:
                    g[y][xx] = CONT
    return g


# ------------------------------------------------------------------ base (linha d'agua)
RAIZES_BASE = [
    # (p0, p1, p2, r0, r1): do tronco ate a agua
    ((12, 1), (4, 6), (2, 31), 2.8, 1.4),
    ((18, 2), (12, 12), (11, 31), 2.4, 1.5),
    ((24, 2), (27, 14), (22, 31), 2.4, 1.5),
    ((30, 2), (36, 12), (33, 31), 2.4, 1.5),
    ((36, 1), (44, 6), (45, 31), 2.8, 1.4),
]


def base(f):
    w, h = LW, 32
    g = grade(w, h)
    # sombra do emaranhado no miolo, abaixo do tronco (le como coisa solida)
    for y in range(4, h):
        for x in range(M0 + 2, M1 - 1):
            g[y][x] = CONT
    mask = set()
    # tronco descendo da peca de cima (linhas 0..6 com o miolo inteiro)
    for y in range(0, 3):
        for x in range(M0 + 1, M1):
            mask.add((x, y))
    for p0, p1, p2, r0, r1 in RAIZES_BASE:
        silhueta_raiz(mask, p0, p1, p2, r0, r1)
    dentro = sombreia(g, mask, w, h, salt=3)
    # as beiradas do tronco nas linhas de cima seguem o contorno do mangue_tronco
    for y in range(0, 2):
        g[y][M0] = CONT
        g[y][M1] = CONT
        g[y][M0 + 1] = LUZ
    # as raizes aereas do tronco descem ate encontrar a raiz-escora de fora (sem ponta solta)
    for xr in (RAIZ_AEREA_E, RAIZ_AEREA_D):
        for y in range(0, AGUA):
            if (xr, y) in mask:
                break
            g[y][xr] = CASCA if y % 5 else SOMBRA
            for xx in (xr - 1, xr + 1):
                if g[y][xx] is None:
                    g[y][xx] = CONT
    # afoga da linha d'agua para baixo
    for y in range(AGUA, h):
        for x in range(w):
            if g[y][x] is not None:
                g[y][x] = AFOGA.get(g[y][x], g[y][x])
    # nata batendo nas raizes (anda 1 px/quadro) e marolas saindo para os dois lados
    for x in range(w):
        if g[AGUA][x] is not None and (x - f) % 16 in (0, 1, 2, 7, 8):
            g[AGUA][x] = NATA
    for lado in (-1, 1):
        borda = 1 if lado < 0 else w - 2
        for fase in (0, 8):
            k = (f + fase) % 16
            x = borda + lado * (-(k // 6))  # anda para fora
            x = borda - (k // 6) if lado < 0 else borda + (k // 6)
            if 0 <= x < w and g[AGUA][x] is None:
                g[AGUA][x] = NATA
            if k < 6 and 0 <= x + lado < w and g[AGUA][x + lado] is None:
                g[AGUA][x + lado] = NATA
    # gotinha caindo da raiz da esquerda (fase propria)
    k = f % 16
    if k < 8:
        y = 10 + k
        if y < AGUA and g[y][4] is None:
            g[y][4] = c("5a6988")
    return g


# ------------------------------------------------------------------ emaranhado afogado
def raizes():
    w, h = LW, 16
    g = grade(w, h)
    for y in range(h):
        for x in range(M0 + 1, M1):
            g[y][x] = AF_ESC
        g[y][M0] = AF_CONT
        g[y][M1] = AF_CONT
    # raizes cruzando (periodo 16 na vertical)
    for x0, incl in ((11, 1), (17, -1), (23, 1), (29, -1), (35, 1)):
        for y in range(h):
            x = M0 + 1 + (x0 - M0 - 1 + incl * (y // 2)) % (M1 - M0 - 1)
            g[y][x] = AF
            if (x + 1) < M1:
                g[y][x + 1] = AF_LUZ if (y + x0) % 4 == 0 else AF
    # raizes finas dos lados
    for xr in (4, 43):
        for y in range(h):
            g[y][xr] = AF
            for xx in (xr - 1, xr + 1):
                g[y][xx] = AF_CONT
    return g


# ------------------------------------------------------------------ pontas penduradas
PONTAS = [(3, 9, 0), (4, 6, 9), (11, 7, 3), (15, 11, 12), (20, 5, 6), (25, 12, 1), (30, 8, 10),
          (34, 6, 4), (38, 10, 13), (43, 8, 7), (44, 5, 2)]


def pontas(f):
    w, h = LW, 16
    g = grade(w, h)
    # fim irregular do emaranhado (linhas 0..2)
    for x in range(M0, M1 + 1):
        fundo = 1 + (1 if math.sin(x * 1.3) > 0.2 else 0) + (1 if x % 5 == 0 else 0)
        for y in range(0, fundo):
            g[y][x] = AF_ESC
        g[fundo][x] = AF_CONT
    for x0, comp, fase in PONTAS:
        for y in range(0, comp):
            balanca = 1 if math.sin(2 * math.pi * (f + fase) / 16.0) > 0.3 and y > comp // 2 else 0
            balanca -= 1 if math.sin(2 * math.pi * (f + fase) / 16.0) < -0.3 and y > comp // 2 else 0
            x = x0 + balanca
            if 0 <= x < w:
                g[y][x] = AF if y < comp - 1 else AF_LUZ
                for xx in (x - 1, x + 1):
                    if 0 <= xx < w and g[y][xx] is None:
                        g[y][xx] = AF_CONT
        # ponta fechada embaixo
        bal = 1 if math.sin(2 * math.pi * (f + fase) / 16.0) > 0.3 else (
            -1 if math.sin(2 * math.pi * (f + fase) / 16.0) < -0.3 else 0)
        xe = x0 + bal
        if 0 <= xe < w and comp < h:
            g[comp][xe] = AF_CONT
    return g


# ------------------------------------------------------------------ saida
def img(g):
    h, w = len(g), len(g[0])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y in range(h):
        for x in range(w):
            if g[y][x] is not None:
                px[x, y] = g[y][x]
    return im


def tira(quadros):
    ims = [img(q) for q in quadros]
    out = Image.new("RGBA", (ims[0].width * len(ims), ims[0].height), (0, 0, 0, 0))
    for i, q in enumerate(ims):
        out.paste(q, (i * q.width, 0))
    return out


def distintos(qs):
    return len({tuple(tuple(r) for r in g) for g in qs})


def montagem(t, b, r, p, f, acima=4, fundo_px=48, vao=32):
    """O mangue como scripts/objetos/raizes_mangue.gd monta: tronco ate o topo, base na linha d'agua,
    emaranhado ate fundo_px abaixo da superficie e as pontas logo embaixo, numa agua do brejo."""
    sup_y = acima * 16 + 16
    H = sup_y + fundo_px + vao + 16
    W = 160
    out = Image.new("RGBA", (W, H), (90, 105, 136, 255))
    agua = os.path.join(ARTE, "agua_brejo.png")
    corpo = os.path.join(ARTE, "agua_brejo_corpo.png")
    if os.path.exists(agua):
        sa = Image.open(agua).convert("RGBA")
        co = Image.open(corpo).convert("RGBA")
        for i in range(W // 16):
            for j in range(1, (H - sup_y) // 16 + 1):
                q = co.crop((((f + i * 5 + j * 3) % 16) * 16, 0, ((f + i * 5 + j * 3) % 16) * 16 + 16, 16))
                out.paste(q, (i * 16, sup_y + j * 16))
            q = sa.crop((((f + i * 4) % 16) * 16, 0, ((f + i * 4) % 16) * 16 + 16, 16))
            out.alpha_composite(q, (i * 16, sup_y))
    x0 = 56
    tw = t.width // 2
    y = sup_y - AGUA
    k = 0
    yy = y - 16
    while yy > -16:
        q = t.crop(((k % 2) * tw, 0, (k % 2) * tw + tw, 16))
        out.alpha_composite(q, (x0, yy))
        yy -= 16
        k += 1
    bw = b.width // 16
    out.alpha_composite(b.crop((f * bw, 0, f * bw + bw, 32)), (x0, y))
    yy = sup_y + 16
    while yy < sup_y + fundo_px:
        out.alpha_composite(r, (x0, yy))
        yy += 16
    pw = p.width // 16
    out.alpha_composite(p.crop((f * pw, 0, f * pw + pw, 16)), (x0, sup_y + fundo_px))
    return out


def main():
    t = tira([tronco(0), tronco(1)])
    bq = [base(f) for f in range(N)]
    pq = [pontas(f) for f in range(N)]
    r = img(raizes())
    for nome, qs in (("mangue_base", bq), ("mangue_pontas", pq)):
        d = distintos(qs)
        print("%-14s %d desenhos distintos" % (nome, d))
        assert d == N, nome
    b = tira(bq)
    p = tira(pq)
    z = 4
    cenas = [montagem(t, b, r, p, f) for f in (0, 6, 11)]
    W = sum(cn.width for cn in cenas) + 8 * len(cenas)
    H = max(cn.height for cn in cenas)
    prev = Image.new("RGBA", (max(W, b.width), H + 32 + 8 + 16 + 8), (40, 40, 40, 255))
    x = 0
    for cn in cenas:
        prev.alpha_composite(cn, (x, 0))
        x += cn.width + 8
    prev.alpha_composite(b, (0, H + 8))
    prev.alpha_composite(p, (0, H + 8 + 32 + 4))
    prev.resize((prev.width * z, prev.height * z), Image.NEAREST).save(
        os.path.join(OUT, "revisao_22_brejo_mangue.png"))
    if "--salvar" in sys.argv:
        d = os.path.join(ARTE, "cenario")
        t.save(os.path.join(d, "mangue_tronco.png"))
        b.save(os.path.join(d, "mangue_base.png"))
        r.save(os.path.join(d, "mangue_raizes.png"))
        p.save(os.path.join(d, "mangue_pontas.png"))
        print("gravados cenario/mangue_tronco, mangue_base, mangue_raizes e mangue_pontas")


if __name__ == "__main__":
    main()
