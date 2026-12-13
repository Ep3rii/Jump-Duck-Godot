"""Revisao de arte, lote 10: HUD, menu e controles de toque.
Tudo desenhado direto em pixels do jogo (1 px do arquivo = 1 px do jogo), so com as 32 cores da
Endesga 32, alfa 0 ou 255, luz de cima/esquerda e contorno de 1 px na cor da familia:
181425 (pedra/moldura de UI e logo) e 124e89 nas bolhas de folego (igual a bolhas.png).

Pecas (assets/sprites/arte/):
  ui/logo.png          16 quadros de 128x32: "JUMP DUCK" (JUMP branco, DUCK amarelo), cada letra
                       balancando 1 px com fase propria e um brilho diagonal passando; laco.
  ui/kit_ui.png        pecas de 9-slice lado a lado (fendas de 24 px; tamanho e margens de cada
                       uma em KIT, copiado em scripts/interface/ui/pincel_ui.gd KIT_PECAS): painel, botao, botao
                       selecionado, botao pequeno (normal e selecionado), placa de titulo, trilho
                       do volume (normal e selecionado), campo de tecla (normal e escolhido) e os
                       segmentos da barra de volume (vazio e cheio, 6x8, sem 9-slice).
                       Os botoes pequenos (11 a 13 px de altura) nao cabem margens de 8 px: as
                       margens de cada peca sao as menores que preservam cantos e sombra.
  fonte_grande.png     fonte grande 1:1 dos titulos (QUACK!, botao grande): letras de 10 px de
                       altura com contorno 181425 e sombra embaixo, ja coloridas: linha 0 branca,
                       linha 1 amarela, linha 2 marrom (texto de botao selecionado, sem contorno).
                       Celula de 12x18; a largura de cada letra vai para scripts/interface/pixel_font/glifos_fonte_grande.gd
                       (bloco "FONTE GRANDE", reescrito pelo --salvar).
  ui/bolha_ar.png      128x16, quadros de 8x8. Linha 0: bolha de folego balancando com reflexo
                       (16 desenhos, laco). Linha 1: estouro em 16 quadros, o ultimo e o anel
                       apagado (estado de bolha gasta).
  ui/botoes_toque.png  240x80. Linha de cima (48x48): direcional solto e os 4 bracos apertados
                       (cima, baixo, esquerda, direita; so o braco, para sobrepor ao solto).
                       Linha de baixo (32x32): A solto, A apertado, B solto, B apertado, pausa
                       solta, pausa apertada (a pausa e 16x16 no meio da celula).
Uso: python tools/arte/revisao_10_ui.py [--salvar]
  previa: tools/arte/saida/revisao_10.png (folha ampliada 4x) e GIFs revisao_10_*.gif
  --salvar: grava os PNG 1:1 (PIL direto) e atualiza o bloco da fonte grande em pixel_font/glifos_fonte_grande.gd"""
import math
import os
import re
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fonte  # noqa: E402  (so os glifos de 7 px, de base para a fonte grande)
from pixelkit.contorno import CONTORNO_PEDRA  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
PIXEL_FONT_GD = os.path.join(ROOT, "scripts", "interface", "pixel_font", "glifos_fonte_grande.gd")
N = 16
TAU = 2 * math.pi

PALETA = [
    "be4a2f", "d77643", "ead4aa", "e4a672", "b86f50", "733e39", "3e2731", "a22633",
    "e43b44", "f77622", "feae34", "fee761", "63c74d", "3e8948", "265c42", "193c3e",
    "124e89", "0099db", "2ce8f5", "ffffff", "c0cbdc", "8b9bb4", "5a6988", "3a4466",
    "262b44", "181425", "ff0044", "68386c", "b55088", "f6757a", "e8b796", "c28569"]
PAL = set(PALETA)
assert len(PAL) == 32

MOLDURA = CONTORNO_PEDRA            # 181425: moldura de UI, logo, fonte grande, botoes de toque
BOLHA_CONT = "124e89"
BRANCO, CINZA_L, CINZA, CINZA_E, NOITE_L, NOITE = (
    "ffffff", "c0cbdc", "8b9bb4", "5a6988", "3a4466", "262b44")
AMAR_L, AMAR, LARANJA = "fee761", "feae34", "f77622"
MARROM_L, MARROM, MARROM_E = "b86f50", "733e39", "3e2731"
VERDE_L, VERDE, VERDE_E, VERDE_N = "63c74d", "3e8948", "265c42", "193c3e"
CIANO, AZUL = "2ce8f5", "0099db"
MAD_CLARA = "e4a672"


# ------------------------------------------------------------------ grade de pixels
def vazio(w, h):
    return [[None] * w for _ in range(h)]


def put(q, x, y, cor):
    if 0 <= y < len(q) and 0 <= x < len(q[0]):
        q[y][x] = cor


def get(q, x, y):
    if 0 <= y < len(q) and 0 <= x < len(q[0]):
        return q[y][x]
    return None


def contorno(q, cor, diagonal=False):
    """Fecha a silhueta com 1 px de 'cor' por fora (4 vizinhos, ou 8 com diagonal)."""
    h, w = len(q), len(q[0])
    viz = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    if diagonal:
        viz += [(1, 1), (1, -1), (-1, 1), (-1, -1)]
    out = [r[:] for r in q]
    for y in range(h):
        for x in range(w):
            if q[y][x] is None and any(get(q, x + dx, y + dy) is not None for dx, dy in viz):
                out[y][x] = cor
    return out


def sombra_baixo(q, cor, linhas=1):
    """Sombra embaixo: copia a silhueta 'linhas' px para baixo onde estiver vazio."""
    out = [r[:] for r in q]
    h, w = len(q), len(q[0])
    for k in range(1, linhas + 1):
        for y in range(h - 1, -1, -1):
            for x in range(w):
                if q[y][x] is not None and y + k < h and out[y + k][x] is None:
                    out[y + k][x] = cor
    return out


def cola(dst, src, ox, oy):
    for y, r in enumerate(src):
        for x, p in enumerate(r):
            if p is not None:
                put(dst, ox + x, oy + y, p)


def rgba(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def img(q):
    h, w = len(q), len(q[0])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(h):
        for x in range(w):
            if q[y][x] is not None:
                im.putpixel((x, y), rgba(q[y][x]))
    return im


def tira(qs):
    w, h = len(qs[0][0]), len(qs[0])
    im = Image.new("RGBA", (w * len(qs), h), (0, 0, 0, 0))
    for i, q in enumerate(qs):
        im.alpha_composite(img(q), (i * w, 0))
    return im


def mascara(linhas):
    """Lista de strings ('#' = pixel) -> conjunto de (x, y)."""
    return {(x, y) for y, r in enumerate(linhas) for x, c in enumerate(r) if c == "#"}


def conferir(nome, im):
    probs = 0
    for p in (im.get_flattened_data() if hasattr(im, 'get_flattened_data') else im.getdata()):
        if p[3] not in (0, 255):
            probs += 1
        elif p[3] == 255 and "%02x%02x%02x" % p[:3] not in PAL:
            probs += 1
    if probs:
        print("AVISO %s: %d pixels fora da paleta ou com meia transparencia" % (nome, probs))
    return probs


def distintos(qs):
    return len({tuple(tuple(r) for r in q) for q in qs})


# ================================================================== fonte grande
# Letra de 10 px de altura, tracos de 2 px. A base vem da fonte de 7 px (tools/arte/fonte.py):
# as linhas de cima, do meio e de baixo engrossam (viram 2) e a coluna do meio dobra nas letras
# de 5 px ou mais; as letras com diagonal sao redesenhadas a mao (FG_MAO).
FG_ALT = 10        # altura da letra
FG_TOPO = 3        # linhas da celula (sem contorno) acima da letra: 2 do acento + 1 de folga
FG_BAIXO = 2       # abaixo da letra: cedilha e virgula
FG_CW, FG_CH = 12, FG_TOPO + FG_ALT + FG_BAIXO + 3   # celula: +1 contorno em cima, +1 embaixo, +1 sombra
FG_ESPACO = 1      # px entre as letras (os contornos encostam e viram 1 coluna escura)
FG_MAPA = [0, 0, 1, 2, 3, 3, 4, 5, 6, 6]   # linha da letra de 7 px para cada uma das 10

FG_MAO = {
    "K": ["##..##", "##..##", "##.##.", "####..", "###...", "###...", "####..", "##.##.",
          "##..##", "##..##"],
    "N": ["##..##", "###.##", "###.##", "######", "######", "##.###", "##.###", "##..##",
          "##..##", "##..##"],
    "V": ["##..##", "##..##", "##..##", "##..##", "##..##", "##..##", ".####.", ".####.",
          "..##..", "..##.."],
    "X": ["##..##", "##..##", ".####.", ".####.", "..##..", "..##..", ".####.", ".####.",
          "##..##", "##..##"],
    "Y": ["##..##", "##..##", "##..##", ".####.", ".####.", "..##..", "..##..", "..##..",
          "..##..", "..##.."],
    "Z": ["######", "######", "....##", "...##.", "..##..", ".##...", "##....", "##....",
          "######", "######"],
    "S": [".#####", "######", "##....", "##....", "#####.", ".#####", "....##", "....##",
          "######", "#####."],
    "2": [".####.", "######", "##..##", "....##", "...##.", "..##..", ".##...", "##....",
          "######", "######"],
    "7": ["######", "######", "....##", "....##", "...##.", "...##.", "..##..", "..##..",
          ".##...", ".##..."],
    "/": ["....##", "....##", "...##.", "...##.", "..##..", "..##..", ".##...", ".##...",
          "##....", "##...."],
    "%": ["##...#", "##..##", "...##.", "...##.", "..##..", "..##..", ".##...", ".##...",
          "##..##", "#...##"],
    "Q": [".####.", "######", "##..##", "##..##", "##..##", "##..##", "##.###", "##.##.",
          "######", ".##.##"],
    "W": ["##....##", "##....##", "##....##", "##....##", "##.##.##", "##.##.##", "########",
          "###..###", "##....##", "##....##"],
    "M": ["##....##", "###..###", "########", "########", "##.##.##", "##.##.##", "##....##",
          "##....##", "##....##", "##....##"],
    "?": [".####.", "######", "##..##", "....##", "...##.", "..##..", "..##..", "......",
          "..##..", "..##.."],
}
FG_ACENTOS = {
    "agudo": ["...##.", "..##.."],
    "grave": [".##...", "..##.."],
    "circ": ["..##..", ".#..#."],
    "til": [".##..#", "#..##."],
}
FG_CEDILHA = ["..##..", ".##..."]
FG_ORDEM = fonte.ORDER   # as mesmas letras da fonte pequena


def fg_base(ch):
    """Linhas (10 de altura + o que desce abaixo) da letra sem acento."""
    if ch in FG_MAO:
        return list(FG_MAO[ch])
    rows = fonte.G[ch]
    letra, abaixo = rows[:7], rows[7:]
    w = max(len(r) for r in rows)
    rows10 = [letra[i].ljust(w, ".") for i in FG_MAPA]
    abaixo = [r.ljust(w, ".") for r in abaixo]
    if w >= 5 and ch not in " ":
        m = w // 2
        rows10 = [r[:m + 1] + r[m:] for r in rows10]
        abaixo = [r[:m + 1] + r[m:] for r in abaixo]
    return rows10 + abaixo


def fg_glifo(ch):
    """(mascara da celula sem contorno: set de (x, y) com y desde o topo do acento, largura)."""
    base, acento, cedilha = ch, None, False
    if ch in fonte.COMPOSE:
        base, acento = fonte.COMPOSE[ch]
    if ch == "Ç":
        base, cedilha = "C", True
    rows = fg_base(base)
    w = max(len(r) for r in rows)
    pts = {(x, y + FG_TOPO) for (x, y) in mascara(rows)}
    if acento:
        a = FG_ACENTOS[acento]
        off = (w - 6) // 2
        if w < 6:
            off = (w - 6) // 2
        pts |= {(x + off, y) for (x, y) in mascara(a) if 0 <= x + off < w}
    if cedilha:
        off = (w - 6) // 2
        pts |= {(x + off, y + FG_TOPO + FG_ALT) for (x, y) in mascara(FG_CEDILHA)
                if 0 <= x + off < w}
    return pts, w


FG_VARIANTES = [
    # brilho (beirada de cima), base, metade de baixo, beirada de baixo, contorno, sombra
    ("branco", BRANCO, BRANCO, CINZA_L, CINZA, MOLDURA, MOLDURA),
    ("amarelo", BRANCO, AMAR_L, AMAR, LARANJA, MOLDURA, MOLDURA),
    ("marrom", MARROM_L, MARROM, MARROM, MARROM_E, None, AMAR),
]


def fg_celula(ch, var):
    _, brilho, base, baixo, fundo, cont, sombra = var
    pts, w = fg_glifo(ch)
    q = vazio(FG_CW, FG_CH)
    for (x, y) in pts:
        cor = base
        rel = y - FG_TOPO
        if rel >= FG_ALT // 2 + 1:
            cor = baixo
        if (x, y - 1) not in pts:
            cor = brilho
        elif (x, y + 1) not in pts:
            cor = fundo
        put(q, x + 1, y + 1, cor)
    if cont:
        q = contorno(q, cont, diagonal=True)
        q = sombra_baixo(q, sombra, 1)
    else:
        # sem contorno (texto marrom em cima do botao amarelo): sombra 1 px para baixo/direita
        out = [r[:] for r in q]
        for y in range(FG_CH):
            for x in range(FG_CW):
                if q[y][x] is not None and get(q, x + 1, y + 1) is None:
                    put(out, x + 1, y + 1, sombra)
        q = out
    return q, w


def fonte_grande():
    """Atlas (12*len x 18*3) e a lista (letra, indice, largura)."""
    meta = []
    linhas = []
    for var in FG_VARIANTES:
        cels = []
        for i, ch in enumerate(FG_ORDEM):
            q, w = fg_celula(ch, var)
            cels.append(q)
            if var is FG_VARIANTES[0]:
                meta.append((ch, i, w if ch != " " else 4))
        linhas.append(tira(cels))
    W = linhas[0].width
    atlas = Image.new("RGBA", (W, FG_CH * len(linhas)), (0, 0, 0, 0))
    for k, im in enumerate(linhas):
        atlas.alpha_composite(im, (0, k * FG_CH))
    return atlas, meta


def fg_texto(s, var_i, meta_d):
    """Grade com o texto na fonte grande (para a previa)."""
    larg = sum(meta_d.get(c, (0, 3))[1] + FG_ESPACO for c in s) + 4
    q = vazio(larg, FG_CH)
    x = 0
    for c in s:
        if c not in meta_d:
            x += 3 + FG_ESPACO
            continue
        idx, w = meta_d[c]
        cel, _ = fg_celula(c, FG_VARIANTES[var_i])
        cola(q, [r[:w + 3] for r in cel], x, 0)
        x += w + FG_ESPACO
    return q


def gd_bloco_fonte(meta):
    linhas = ["# BEGIN FONTE GRANDE (gerado por tools/arte/revisao_10_ui.py --salvar; nao editar)",
              "const BIG_CELL := Vector2i(%d, %d)" % (FG_CW, FG_CH),
              "const BIG_TOP := %d  # linhas da celula acima da letra (contorno + acento + folga)"
              % (FG_TOPO + 1),
              "const BIG_ALT := %d  # altura da letra" % FG_ALT,
              "const BIG_SPACING := %d.0" % FG_ESPACO,
              "## letra: [indice no atlas fonte_grande.png, largura da letra em px (sem contorno)]",
              "const BIG_GLYPHS := {"]
    for ch, i, w in meta:
        key = '"\\""' if ch == '"' else '"%s"' % ch
        linhas.append("\t%s: [%d, %d]," % (key, i, w))
    linhas.append("}")
    linhas.append("# END FONTE GRANDE")
    return "\n".join(linhas)


# ================================================================== logo
LOGO_W, LOGO_H = 128, 32
LETRAS_LOGO = {
    "J": ["...########", "...########", "...########", "......###..", "......###..",
          "......###..", "......###..", "......###..", "......###..", "......###..",
          "......###..", "###...###..", "###...###..", "###...###..", "###...###..",
          "#########..", ".#######...", "..#####...."],
    "U": ["###.....###"] * 15 + ["####...####", ".#########.", "..#######.."],
    "M": ["####.....####", "#####...#####", "######.######", "#############",
          "###.#####.###", "###..###..###", "###...#...###"] + ["###.......###"] * 11,
    "P": ["#########..", "##########.", "###########", "###....####", "###.....###",
          "###.....###", "###....####", "###########", "##########.", "#########.."]
         + ["###........"] * 8,
    "D": ["########...", "#########..", "##########.", "###...#####", "###....####"]
         + ["###.....###"] * 8
         + ["###....####", "###...#####", "##########.", "#########..", "########..."],
    "C": ["..########.", ".##########", "###########", "####....###"] + ["###........"] * 10
         + ["####....###", "###########", ".##########", "..########."],
    "K": ["###.....###", "###....####", "###...####.", "###..####..", "###.####...",
          "#######....", "######.....", "#####......", "#####......", "######.....",
          "#######....", "###.####...", "###..####..", "###...####.", "###....####",
          "###.....###", "###.....###", "###.....###"],
}
LOGO_TEXTO = "JUMP DUCK"
LOGO_ESPACO = 2
LOGO_TOPO = 5


def logo_quadro(f):
    t = f / N
    # posicao x de cada letra
    xs, x = [], 0
    for ch in LOGO_TEXTO:
        if ch == " ":
            x += 6
            xs.append(None)
            continue
        xs.append(x)
        x += len(LETRAS_LOGO[ch][0]) + LOGO_ESPACO
    total = x - LOGO_ESPACO
    ox = (LOGO_W - total) // 2
    q = vazio(LOGO_W, LOGO_H)
    faixa = -14 + f * 10                       # brilho diagonal: posicao da faixa neste quadro
    k = 0
    for i, ch in enumerate(LOGO_TEXTO):
        if ch == " ":
            continue
        dy = round(math.sin(TAU * t - k * 0.8) * 1.2)
        dy = max(-1, min(1, dy))
        k += 1
        amarelo = i > 4
        pts = mascara(LETRAS_LOGO[ch])
        hl = len(LETRAS_LOGO[ch])
        for (px, py) in pts:
            if amarelo:
                cor = AMAR_L if py < hl // 2 else AMAR
                if (px, py + 1) not in pts:
                    cor = LARANJA
                elif (px + 1, py) not in pts and py >= hl // 2:
                    cor = LARANJA
            else:
                cor = BRANCO if py < hl // 2 else CINZA_L
                if (px, py + 1) not in pts:
                    cor = CINZA
                elif (px + 1, py) not in pts and py >= hl // 2:
                    cor = CINZA
            if (px, py - 1) not in pts or ((px - 1, py) not in pts and py < hl // 2):
                cor = BRANCO
            gx, gy = ox + xs[i] + px, LOGO_TOPO + dy + py
            # brilho: faixa diagonal de 3 px (inclinada para a direita) passando pelas letras
            d = gx - faixa + gy // 2
            if 0 <= d < 4 and (px, py + 1) in pts:
                cor = BRANCO if d < 2 else (AMAR_L if amarelo else BRANCO)
            put(q, gx, gy, cor)
    q = contorno(q, MOLDURA, diagonal=True)
    q = sombra_baixo(q, MOLDURA, 2)
    # faisca de 4 pontas acompanhando o brilho, em cima da letra que ele cruza
    sx = faixa + 1
    if 4 <= sx <= LOGO_W - 5:
        sy = LOGO_TOPO - 1 + (f % 3)
        cy = None
        for y in range(LOGO_H):
            if q[y][sx] is not None:
                cy = y
                break
        if cy is not None and cy >= 3:
            sy = cy - 1
            put(q, sx, sy - 1, BRANCO)
            if f % 2 == 0:
                put(q, sx - 1, sy - 1, AMAR_L)
                put(q, sx + 1, sy - 1, AMAR_L)
                put(q, sx, sy - 2, AMAR_L)
    return q


def logo():
    return [logo_quadro(f) for f in range(N)]


# ================================================================== kit de UI (9-slice)
SLOT = 24


def rr(w, h, r):
    """Retangulo de cantos arredondados em degraus (como o arredondado de scripts/interface/ui/pincel_ui.gd)."""
    pts = set()
    for y in range(h):
        for x in range(w):
            inset = 0
            if y < r:
                inset = r - y
            elif y > h - 1 - r:
                inset = r - (h - 1 - y)
            if inset <= x <= w - 1 - inset:
                pts.add((x, y))
    return pts


def pinta(q, pts, cor, ox=0, oy=0):
    for (x, y) in pts:
        put(q, x + ox, y + oy, cor)


def borda_de(pts):
    return {(x, y) for (x, y) in pts
            if any((x + dx, y + dy) not in pts for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def peca_painel(w=24, h=24):
    q = vazio(w, h)
    fora = rr(w, h, 3)
    pinta(q, fora, MOLDURA)
    anel = rr(w - 2, h - 2, 2)
    for (x, y) in anel:
        # anel de 2 px: claro em cima/esquerda, verde medio embaixo/direita
        cor = VERDE_L if (y <= 1 or x <= 1) and not (y >= h - 4 or x >= w - 4) else VERDE
        put(q, x + 1, y + 1, cor)
    dentro = rr(w - 6, h - 6, 1)
    for (x, y) in dentro:
        cor = VERDE_N
        if y == 0 or x == 0:
            cor = MOLDURA          # sombra interna do rebaixo (luz de cima)
        put(q, x + 3, y + 3, cor)
    # rebites dourados nos 4 cantos (dentro das margens de 8)
    for (x, y) in ((5, 5), (w - 6, 5), (5, h - 6), (w - 6, h - 6)):
        put(q, x, y, AMAR_L)
        put(q, x + 1, y + 1, MARROM)
        put(q, x + 1, y, AMAR)
        put(q, x, y + 1, AMAR)
    return q


def peca_botao(w, h, r, queda, cores):
    """Botao almofada: sombra 'queda' px embaixo, contorno, brilho em cima e sombra embaixo."""
    fill, brilho, fundo = cores
    q = vazio(w, h)
    corpo = rr(w, h - queda, r)
    pinta(q, corpo, MOLDURA, 0, queda)        # sombra
    pinta(q, corpo, MOLDURA)
    miolo = rr(w - 2, h - queda - 2, max(0, r - 1))
    hm = h - queda - 2
    for (x, y) in miolo:
        cor = fill
        if y == 0:
            cor = brilho
        elif y == hm - 1:
            cor = fundo
        put(q, x + 1, y + 1, cor)
    return q


def peca_placa(w=24, h=24):
    q = peca_botao(w, h, 3, 2, (AMAR_L, BRANCO, AMAR))
    # pregos de ferro nas pontas de cima
    for x in (3, w - 4):
        put(q, x, 3, MARROM)
        put(q, x, 2, AMAR)
    return q


def peca_trilho(w, h, fill, topo):
    q = vazio(w, h)
    pinta(q, rr(w, h, 1), MOLDURA)
    for (x, y) in rr(w - 2, h - 2, 0):
        put(q, x + 1, y + 1, topo if y == 0 else fill)
    return q


def peca_campo(w, h, borda):
    q = vazio(w, h)
    pinta(q, rr(w, h, 0), borda)
    for (x, y) in rr(w - 2, h - 2, 0):
        put(q, x + 1, y + 1, MOLDURA if (y == 0 or x == 0) else VERDE_N)
    return q


def peca_seg(cheio):
    q = vazio(6, 8)
    pinta(q, rr(6, 8, 1), MOLDURA)
    for (x, y) in rr(4, 6, 0):
        if cheio:
            cor = AMAR_L
            if y == 0:
                cor = BRANCO
            elif y == 5 or x == 3:
                cor = AMAR
        else:
            cor = VERDE_N
            if y == 5:
                cor = VERDE_E          # rebaixo vazio: o fundo pega a luz
        put(q, x + 1, y + 1, cor)
    return q


# nome: (grade, (margem_esq, margem_cima, margem_dir, margem_baixo))
def kit():
    return [
        ("painel", peca_painel(), (8, 8, 8, 8)),
        ("botao", peca_botao(24, 24, 2, 2, (VERDE, VERDE_L, VERDE_E)), (3, 3, 3, 5)),
        ("botao_sel", peca_botao(24, 24, 2, 2, (AMAR_L, BRANCO, AMAR)), (3, 3, 3, 5)),
        ("botao_peq", peca_botao(16, 16, 1, 1, (VERDE, VERDE_L, VERDE_E)), (2, 2, 2, 3)),
        ("botao_peq_sel", peca_botao(16, 16, 1, 1, (AMAR_L, BRANCO, AMAR)), (2, 2, 2, 3)),
        ("placa", peca_placa(), (5, 4, 5, 5)),
        ("trilho", peca_trilho(12, 12, MARROM_E, MOLDURA), (2, 2, 2, 2)),
        ("trilho_sel", peca_trilho(12, 12, MARROM, MARROM_E), (2, 2, 2, 2)),
        ("campo", peca_campo(12, 12, MOLDURA), (2, 2, 2, 2)),
        ("campo_sel", peca_campo(12, 12, BRANCO), (2, 2, 2, 2)),
        ("seg_vazio", peca_seg(False), (0, 0, 0, 0)),
        ("seg_cheio", peca_seg(True), (0, 0, 0, 0)),
    ]


def kit_img(pecas):
    im = Image.new("RGBA", (SLOT * len(pecas), SLOT), (0, 0, 0, 0))
    tabela = []
    for i, (nome, q, m) in enumerate(pecas):
        im.alpha_composite(img(q), (i * SLOT, 0))
        tabela.append((nome, i * SLOT, 0, len(q[0]), len(q), m))
    return im, tabela


def nove(q, m, w, h):
    """9-slice em Python (so para a previa): estica as faixas do meio."""
    sw, sh = len(q[0]), len(q)
    l, t, r, b = m
    out = vazio(w, h)
    for y in range(h):
        if y < t:
            sy = y
        elif y >= h - b:
            sy = sh - (h - y)
        else:
            sy = t + (y - t) * (sh - t - b) // max(1, h - t - b)
        for x in range(w):
            if x < l:
                sx = x
            elif x >= w - r:
                sx = sw - (w - x)
            else:
                sx = l + (x - l) * (sw - l - r) // max(1, w - l - r)
            out[y][x] = q[sy][sx]
    return out


# ================================================================== bolha de folego
FORMA_R = [".####.", "######", "######", "######", "######", ".####."]   # redonda 6x6
FORMA_L = [".#####.", "#######", "#######", "#######", ".#####."]         # achatada 7x5
FORMA_A = [".###.", "#####", "#####", "#####", "#####", "#####", ".###."]  # esticada 5x7
FORMA_G = ["..####..", ".######.", "########", "########", "########", "########",
           ".######.", "..####.."]                                       # inchada 8x8


def forma(linhas, ox, oy):
    return {(x + ox, y + oy) for (x, y) in mascara(linhas)}


def bolha_pinta(pts, glint, extra=None, miolo=AZUL, cima=CIANO, cont=BOLHA_CONT):
    q = vazio(8, 8)
    borda = borda_de(pts)
    xs = [x for x, _ in pts]
    ys = [y for _, y in pts]
    x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
    for (x, y) in pts:
        if (x, y) in borda:
            cor = cont
        elif (x - x0) + (y - y0) <= (x1 - x0 + y1 - y0) / 2.0:
            cor = cima                         # metade de cima/esquerda pega a luz
        else:
            cor = miolo
        put(q, x, y, cor)
    for (x, y) in glint:
        if (x, y) in pts and (x, y) not in borda:
            put(q, x, y, BRANCO)
    if extra:
        for (x, y, cor) in extra:
            if (x, y) in pts and (x, y) not in borda:
                put(q, x, y, cor)
    return q


def bolha_oscilar(f):
    """Balanca 1 px para os lados e para cima/baixo, respira (achata/estica) e o reflexo anda."""
    t = f / N
    dx = round(math.sin(TAU * t))
    dy = round(0.9 * math.sin(TAU * t * 2 + 0.5))
    c2 = math.cos(TAU * t * 2)
    if c2 > 0.75:
        linhas, ox, oy = FORMA_L, 0, 2
    elif c2 < -0.75:
        linhas, ox, oy = FORMA_A, 2, 0
    else:
        linhas, ox, oy = FORMA_R, 1, 1
    ox = max(0, min(8 - len(linhas[0]), ox + dx))
    oy = max(0, min(8 - len(linhas), oy + dy))
    pts = forma(linhas, ox, oy)
    g = [[(1, 1)], [(1, 1), (2, 1)], [(2, 1)], [(1, 1), (1, 2)]][f % 4]
    glint = [(ox + x, oy + y) for (x, y) in g]
    w, h = len(linhas[0]), len(linhas)
    rebate = [(w - 2, h - 2), (w - 3, h - 2), (w - 2, h - 3), (w - 3, h - 3)][(f // 4) % 4]
    extra = [(ox + rebate[0], oy + rebate[1], CIANO)]
    return bolha_pinta(pts, glint, extra)


def anel_vazio_pts():
    pts = forma(FORMA_R, 1, 1)
    return sorted(borda_de(pts), key=lambda p: math.atan2(p[1] - 3.5, p[0] - 3.5))


def bolha_estouro(f):
    q = vazio(8, 8)
    if f == 0:
        return bolha_pinta(forma(FORMA_R, 1, 1), [(2, 2), (3, 2), (2, 3)], miolo=CIANO)
    if f == 1:
        return bolha_pinta(forma(FORMA_L, 0, 2), [(1, 3), (2, 3), (3, 3)], miolo=CIANO)
    if f == 2:
        pts = forma(FORMA_G, 0, 0)
        for (x, y) in borda_de(pts):
            put(q, x, y, BRANCO)
        for (x, y) in pts - borda_de(pts):
            put(q, x, y, CIANO if (x + y) % 2 else BRANCO)
        return q
    # gotinhas voando para fora e caindo; o anel apagado vai aparecendo por baixo
    anel = anel_vazio_pts()
    if f >= 8:
        mostra = int(round(len(anel) * (f - 7) / 8.0))
        for i, (x, y) in enumerate(anel[:mostra]):
            put(q, x, y, CINZA_E if f >= 12 or i % 2 == 0 else NOITE_L)
    if f == 15:
        return q
    k = f - 3                                  # 0..11
    n_gotas = 8 if k < 4 else (6 if k < 7 else (4 if k < 10 else 2))
    raio = 2.3 + k * 0.32
    queda = 0.035 * k * k
    for g in range(n_gotas):
        a = TAU * g / 8 + 0.35 + k * 0.05
        x = 3.5 + math.cos(a) * raio
        y = 3.5 + math.sin(a) * raio * 0.9 + queda
        xi, yi = int(math.floor(x + 0.5)), int(math.floor(y + 0.5))
        cor = BRANCO if k < 2 else (CIANO if k < 6 else (AZUL if k < 9 else BOLHA_CONT))
        put(q, xi, yi, cor)
        if k < 3:
            # rastro curto atras da gota
            put(q, int(math.floor(3.5 + math.cos(a) * (raio - 1.2) + 0.5)),
                int(math.floor(3.5 + math.sin(a) * (raio - 1.2) * 0.9 + 0.5)), CIANO)
    return q


def bolhas():
    return [bolha_oscilar(f) for f in range(N)], [bolha_estouro(f) for f in range(N)]


# ================================================================== botoes de toque
def disco(cx, cy, r):
    pts = set()
    for dy in range(-r, r + 1):
        w = int(math.floor(math.sqrt(r * r - dy * dy + r * 0.8)))
        for dx in range(-w, w + 1):
            pts.add((cx + dx, cy + dy))
    return pts


def lado_luz(x, y, cx, cy):
    """True se o pixel (na beirada) olha para cima/esquerda (pega luz)."""
    return (x - cx) + (y - cy) * 1.2 < 0


def seta(q, p, d, cor, sombra=None):
    """Triangulo apontando para d com a ponta em p (como _seta de scripts/interface/toque/desenho_toque_reserva.gd)."""
    lado = (-d[1], d[0])
    for i in range(4):
        mx, my = p[0] - d[0] * i, p[1] - d[1] * i
        for j in range(-i, i + 1):
            x, y = mx + lado[0] * j, my + lado[1] * j
            c = cor
            if sombra and (i == 3 or j == i and lado[0] + lado[1] > 0 or j == -i and lado[0] + lado[1] < 0):
                c = sombra if i == 3 else cor
            put(q, x, y, c)


DPAD_C = (24, 24)
DPAD_B, DPAD_L = 13, 9


def dpad_cruz():
    cx, cy = DPAD_C
    b, l = DPAD_B, DPAD_L
    pts = set()
    for y in range(cy - l, cy + l + 1):
        for x in range(cx - b - l, cx + b + l + 1):
            pts.add((x, y))
    for y in range(cy - b - l, cy + b + l + 1):
        for x in range(cx - l, cx + l + 1):
            pts.add((x, y))
    # pontas arredondadas (tira os cantos de fora dos 4 bracos)
    for (x, y) in list(pts):
        ex = abs(x - cx) == b + l
        ey = abs(y - cy) == b + l
        if (ex and abs(y - cy) == l) or (ey and abs(x - cx) == l):
            pts.discard((x, y))
    return pts


DIRS = {"cima": (0, -1), "baixo": (0, 1), "esquerda": (-1, 0), "direita": (1, 0)}


def braco_pts(d):
    cx, cy = DPAD_C
    b, l = DPAD_B, DPAD_L
    pts = set()
    for k in range(l + 1, b + l):
        for j in range(-(l - 2), l - 1):
            if d[0]:
                pts.add((cx + d[0] * k, cy + j))
            else:
                pts.add((cx + j, cy + d[1] * k))
    return pts


def dpad_solto():
    q = vazio(48, 48)
    cruz = dpad_cruz()
    pinta(q, cruz, MOLDURA, 0, 1)                    # sombra embaixo
    pinta(q, cruz, MOLDURA)
    dentro = cruz - borda_de(cruz)
    aro = borda_de(dentro)
    cx, cy = DPAD_C
    for (x, y) in dentro:
        cor = NOITE
        if (x, y) in aro:
            cor = CINZA if lado_luz(x, y, cx, cy) else NOITE_L
        put(q, x, y, cor)
    # covinha no meio
    for (x, y) in disco(cx, cy, 3):
        put(q, x, y, MOLDURA if (x - cx) + (y - cy) < 0 else NOITE_L)
    for (x, y) in disco(cx, cy, 2):
        put(q, x, y, NOITE)
    for nome, d in DIRS.items():
        ponta = (cx + d[0] * (DPAD_B + DPAD_L - 4), cy + d[1] * (DPAD_B + DPAD_L - 4))
        seta(q, ponta, d, CINZA_L, CINZA)
    return q


def dpad_braco(nome):
    d = DIRS[nome]
    q = vazio(48, 48)
    cx, cy = DPAD_C
    pts = braco_pts(d)
    for (x, y) in pts:
        cor = CINZA_E
        if (x, y) in borda_de(pts):
            cor = CINZA if lado_luz(x, y, cx + d[0] * 16, cy + d[1] * 16) else NOITE_L
        put(q, x, y, cor)
    ponta = (cx + d[0] * (DPAD_B + DPAD_L - 4), cy + d[1] * (DPAD_B + DPAD_L - 4))
    seta(q, ponta, d, BRANCO, CINZA_L)
    return q


def botao_redondo(r, apertado, icone):
    q = vazio(32, 32)
    cx, cy = 16, 15 + (1 if apertado else 0)
    if not apertado:
        pinta(q, disco(cx, cy + 1, r), MOLDURA)
    corpo = disco(cx, cy, r)
    pinta(q, corpo, MOLDURA)
    dentro = disco(cx, cy, r - 1)
    aro = borda_de(dentro)
    for (x, y) in dentro:
        if (x, y) in aro:
            if apertado:
                cor = BRANCO if lado_luz(x, y, cx, cy) else CINZA
            else:
                cor = CINZA_L if lado_luz(x, y, cx, cy) else CINZA_E
        else:
            if apertado:
                cor = CINZA_E if y < cy - r // 3 else NOITE_L
            else:
                cor = NOITE_L if y < cy - r // 3 else NOITE
        put(q, x, y, cor)
    if icone == "pulo":
        cor, somb = (AMAR_L, BRANCO) if apertado else (AMAR, LARANJA)
        # seta para cima com haste (a de desenho_toque_reserva.gd), com sombra do lado direito/baixo
        for i in range(5):
            for j in range(-i, i + 1):
                put(q, cx + j, cy - 7 + i, cor if j < i else somb)
        for y in range(cy - 2, cy + 6):
            for x in range(cx - 1, cx + 2):
                put(q, x, y, somb if (x == cx + 1 or y == cy + 5) else cor)
        if apertado:
            put(q, cx, cy - 7, BRANCO)
            put(q, cx - 1, cy - 6, BRANCO)
    else:
        # caixinha de madeira (as cores e o X de caixa.png), 9x9
        ox, oy = cx - 4, cy - 4
        for y in range(9):
            for x in range(9):
                cor = "b86f50"
                if x in (0, 8) or y in (0, 8):
                    cor = MARROM_E
                elif x == 1 or y == 1:
                    cor = MAD_CLARA
                elif x == 7 or y == 7:
                    cor = MARROM
                elif x == y or x + y == 8:
                    cor = MAD_CLARA
                put(q, ox + x, oy + y, cor)
        if apertado:
            for x in range(1, 8):
                put(q, ox + x, oy + 1, "ead4aa")
    return q


def botao_pausa(apertado):
    q = vazio(32, 32)
    ox, oy = 8, 8 + (1 if apertado else 0)
    corpo = rr(16, 15, 2)
    if not apertado:
        pinta(q, corpo, MOLDURA, ox, oy + 1)
    pinta(q, corpo, MOLDURA, ox, oy)
    dentro = rr(14, 13, 1)
    for (x, y) in dentro:
        if y == 0 or x == 0:
            cor = BRANCO if apertado else CINZA_L
        elif y == 12 or x == 13:
            cor = CINZA if apertado else CINZA_E
        else:
            cor = CINZA_E if apertado else NOITE
        put(q, x + ox + 1, y + oy + 1, cor)
    barra = BRANCO if apertado else CINZA_L
    for bx in (5, 9):
        for y in range(4, 11):
            put(q, ox + bx, oy + y, barra)
            put(q, ox + bx + 1, oy + y, CINZA if not apertado else CINZA_L)
    return q


def botoes_toque():
    linha1 = [dpad_solto()] + [dpad_braco(n) for n in ("cima", "baixo", "esquerda", "direita")]
    linha2 = [botao_redondo(15, False, "pulo"), botao_redondo(15, True, "pulo"),
              botao_redondo(11, False, "pega"), botao_redondo(11, True, "pega"),
              botao_pausa(False), botao_pausa(True)]
    im = Image.new("RGBA", (240, 80), (0, 0, 0, 0))
    im.alpha_composite(tira(linha1), (0, 0))
    im.alpha_composite(tira(linha2), (0, 48))
    return im, linha1, linha2


# ================================================================== previa
def amplia(im, s=4):
    return im.resize((im.width * s, im.height * s), Image.NEAREST)


def sobre(im, cor):
    fundo = Image.new("RGBA", im.size, rgba(cor))
    fundo.alpha_composite(im)
    return fundo


def salva_gif(nome, qs, fundo, ms=70, s=6):
    frames = [amplia(sobre(img(q), fundo), s).convert("RGB") for q in qs]
    frames[0].save(os.path.join(OUT, nome), save_all=True, append_images=frames[1:],
                   duration=ms, loop=0)


def previa(lg, kt, atlas, meta, bol, toq):
    meta_d = {ch: (i, w) for ch, i, w in meta}
    W, H = 400, 420
    folha = Image.new("RGBA", (W, H), rgba("76c2f6"[:0] or "0099db"))
    # ceu do menu atras do logo
    folha = Image.new("RGBA", (W, H), rgba("3a4466"))
    y = 4
    for f in range(0, 16, 4):
        folha.alpha_composite(sobre(img(lg[f]), "0099db"), (4 + (f // 4) * 132 % 396, y))
    y += 36
    for f in range(16):
        pass
    # kit montado em tamanhos reais
    pecas = {n: (q, m) for n, q, m in kt}
    painel = nove(*pecas["painel"], 200, 120)
    folha.alpha_composite(img(painel), (4, y))
    pl = nove(*pecas["placa"], 70, 21)
    folha.alpha_composite(img(pl), (69, y + 2))
    folha.alpha_composite(img(fg_texto("FASES", 2, meta_d)), (84, y + 4))
    folha.alpha_composite(img(nove(*pecas["botao"], 164, 27)), (22, y + 28))
    folha.alpha_composite(img(fg_texto("CONTINUAR", 0, meta_d)), (70, y + 32))
    folha.alpha_composite(img(nove(*pecas["botao_sel"], 164, 27)), (22, y + 58))
    folha.alpha_composite(img(fg_texto("CONTINUAR", 2, meta_d)), (70, y + 62))
    folha.alpha_composite(img(nove(*pecas["botao_peq"], 120, 12)), (22, y + 88))
    folha.alpha_composite(img(nove(*pecas["botao_peq_sel"], 120, 12)), (22, y + 102))
    tr = nove(*pecas["trilho_sel"], 82, 10)
    folha.alpha_composite(img(tr), (110, y + 88 - 0))
    for b in range(10):
        folha.alpha_composite(img(pecas["seg_cheio" if b < 6 else "seg_vazio"][0]),
                              (111 + b * 8, y + 89))
    folha.alpha_composite(img(nove(*pecas["campo"], 60, 9)), (150, y + 103))
    folha.alpha_composite(img(nove(*pecas["campo_sel"], 40, 9)), (150, y + 113 - 0))
    # fonte grande
    x0 = 210
    folha.alpha_composite(sobre(img(fg_texto("QUACK!", 1, meta_d)), "193c3e"), (x0, y))
    folha.alpha_composite(sobre(img(fg_texto("NÃO FOI DESSA VEZ", 0, meta_d)), "193c3e"), (x0, y + 20))
    folha.alpha_composite(sobre(img(fg_texto("OPÇÕES CRÉDITOS", 0, meta_d)), "193c3e"), (x0, y + 40))
    folha.alpha_composite(sobre(img(fg_texto("ABCDEFGHIJKLM", 0, meta_d)), "193c3e"), (x0, y + 60))
    folha.alpha_composite(sobre(img(fg_texto("NOPQRSTUVWXYZ", 1, meta_d)), "193c3e"), (x0, y + 80))
    folha.alpha_composite(sobre(img(fg_texto("0123456789?/%", 0, meta_d)), "193c3e"), (x0, y + 100))
    y += 128
    folha.alpha_composite(atlas, (4, y))
    y += atlas.height + 4
    # bolhas (duas linhas) e botoes de toque
    folha.alpha_composite(sobre(tira(bol[0]), "193c3e"), (4, y))
    folha.alpha_composite(sobre(tira(bol[1]), "193c3e"), (4, y + 10))
    y += 22
    folha.alpha_composite(sobre(toq[0], "3e8948"), (4, y))
    y += 84
    # o direcional com os bracos apertados por cima
    base = img(toq[1][0])
    for k in range(1, 5):
        b = base.copy()
        b.alpha_composite(img(toq[1][k]))
        folha.alpha_composite(sobre(b, "3e8948"), (4 + (k - 1) * 52, y))
    folha = folha.crop((0, 0, W, min(H, y + 52)))
    amplia(folha, 3).save(os.path.join(OUT, "revisao_10.png"))


def grava_meta(meta):
    txt = open(PIXEL_FONT_GD, encoding="utf-8").read()
    bloco = gd_bloco_fonte(meta)
    if "# BEGIN FONTE GRANDE" in txt:
        txt = re.sub(r"# BEGIN FONTE GRANDE.*?# END FONTE GRANDE", lambda _m: bloco, txt, flags=re.S)
    else:
        txt = txt.rstrip("\n") + "\n\n\n" + bloco + "\n"
    open(PIXEL_FONT_GD, "w", encoding="utf-8", newline="\n").write(txt)


def main():
    os.makedirs(OUT, exist_ok=True)
    lg = logo()
    kt = kit()
    kit_im, tabela = kit_img(kt)
    atlas, meta = fonte_grande()
    bol = bolhas()
    toq_im, d1, d2 = botoes_toque()
    logo_im = tira(lg)
    bolha_im = Image.new("RGBA", (128, 16), (0, 0, 0, 0))
    bolha_im.alpha_composite(tira(bol[0]), (0, 0))
    bolha_im.alpha_composite(tira(bol[1]), (0, 8))
    saidas = {"ui/logo.png": logo_im, "ui/kit_ui.png": kit_im, "fonte_grande.png": atlas,
              "ui/bolha_ar.png": bolha_im, "ui/botoes_toque.png": toq_im}
    for nome, im in saidas.items():
        conferir(nome, im)
    print("logo: %d desenhos distintos" % distintos(lg))
    print("bolha oscilar: %d, estouro: %d" % (distintos(bol[0]), distintos(bol[1])))
    print("kit (nome, x, y, w, h, margens):")
    for t in tabela:
        print("  ", t)
    previa(lg, kt, atlas, meta, (bol[0], bol[1]), (toq_im, d1, d2))
    salva_gif("revisao_10_logo.gif", lg, "0099db", 70, 4)
    salva_gif("revisao_10_bolha.gif", bol[0], "193c3e", 70, 12)
    salva_gif("revisao_10_bolha_estouro.gif", bol[1], "193c3e", 45, 12)
    print("previa: tools/arte/saida/revisao_10.png e revisao_10_*.gif")
    if "--salvar" in sys.argv:
        os.makedirs(os.path.join(ARTE, "ui"), exist_ok=True)
        for nome, im in saidas.items():
            im.save(os.path.join(ARTE, nome))
            print("salvo:", nome)
        grava_meta(meta)
        print("atualizado: scripts/interface/pixel_font/glifos_fonte_grande.gd (bloco FONTE GRANDE)")


if __name__ == "__main__":
    main()
