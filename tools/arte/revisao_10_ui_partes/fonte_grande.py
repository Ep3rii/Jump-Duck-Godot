"""Fonte grande dos titulos: letra de 10 px de altura, tracos de 2 px. A base vem da fonte de 7 px
(tools/arte/fonte.py): as linhas de cima, do meio e de baixo engrossam (viram 2) e a coluna do
meio dobra nas letras de 5 px ou mais; as letras com diagonal sao redesenhadas a mao (FG_MAO)."""
from itertools import product

from PIL import Image

import fonte
from revisao_10_ui_partes.cores import (AMAR, AMAR_L, BRANCO, CINZA, CINZA_L, LARANJA, MARROM,
                                         MARROM_E, MARROM_L, MOLDURA)
from revisao_10_ui_partes.grade import cola, contorno, get, mascara, put, sombra_baixo, vazio
from revisao_10_ui_partes.imagens import tira

FG_ALT = 10        # altura da letra
FG_TOPO = 3        # linhas da celula (sem contorno) acima da letra: 2 do acento + 1 de folga
FG_BAIXO = 2       # abaixo da letra: cedilha e virgula
FG_CW, FG_CH = 12, FG_TOPO + FG_ALT + FG_BAIXO + 3   # celula: +1 contorno em cima, +1 embaixo, +1 sombra
FG_ESPACO = 1      # px entre as letras (os contornos encostam e viram 1 coluna escura)
FG_MAPA = [0, 0, 1, 2, 3, 3, 4, 5, 6, 6]   # linha da letra de 7 px para cada uma das 10
LARGURA_DO_ESPACO = 4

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

FG_VARIANTES = [
    # brilho (beirada de cima), base, metade de baixo, beirada de baixo, contorno, sombra
    ("branco", BRANCO, BRANCO, CINZA_L, CINZA, MOLDURA, MOLDURA),
    ("amarelo", BRANCO, AMAR_L, AMAR, LARANJA, MOLDURA, MOLDURA),
    ("marrom", MARROM_L, MARROM, MARROM, MARROM_E, None, AMAR),
]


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
    off = (w - 6) // 2  # acento e cedilha (6 px de largura) centrados na letra
    if acento:
        pts |= {(x + off, y) for (x, y) in mascara(FG_ACENTOS[acento]) if 0 <= x + off < w}
    if cedilha:
        pts |= {(x + off, y + FG_TOPO + FG_ALT) for (x, y) in mascara(FG_CEDILHA)
                if 0 <= x + off < w}
    return pts, w


def _sombra_diagonal(q, sombra):
    """Sem contorno (texto marrom em cima do botao amarelo): sombra 1 px para baixo/direita."""
    out = [r[:] for r in q]
    for y, x in product(range(FG_CH), range(FG_CW)):
        if q[y][x] is not None and get(q, x + 1, y + 1) is None:
            put(out, x + 1, y + 1, sombra)
    return out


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
    if not cont:
        return _sombra_diagonal(q, sombra), w
    q = contorno(q, cont, diagonal=True)
    return sombra_baixo(q, sombra, 1), w


def fonte_grande():
    """Atlas (12*len x 18*3) e a lista (letra, indice, largura)."""
    linhas = []
    larguras = []
    for var in FG_VARIANTES:
        celulas = [fg_celula(ch, var) for ch in FG_ORDEM]
        linhas.append(tira([q for q, _ in celulas]))
        larguras = larguras or [w for _, w in celulas]  # as larguras saem da 1a variante
    meta = [(ch, i, w if ch != " " else LARGURA_DO_ESPACO)
            for i, (ch, w) in enumerate(zip(FG_ORDEM, larguras))]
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
        _idx, w = meta_d[c]
        cel, _ = fg_celula(c, FG_VARIANTES[var_i])
        cola(q, [r[:w + 3] for r in cel], x, 0)
        x += w + FG_ESPACO
    return q
