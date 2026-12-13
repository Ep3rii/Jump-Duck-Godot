"""Revisao de arte, lote 17: caixa de texto (falas, placas de leitura, legendas).

Tudo em pixels do jogo (1 px do arquivo = 1 px do jogo), so Endesga 32, alfa 0/255, luz de
cima/esquerda. Pecas (assets/sprites/arte/ui/):

  ui/caixa_texto.png  150x25, celulas de 25x25 lado a lado (tabela PECAS abaixo, copiada em
                      scripts/interface/caixa_texto/moldura_caixa.gd PECAS):
                        0 caixa de MADEIRA (fazenda/brejo): moldura de tabuas pregadas, contorno
                          3e2731 (familia da madeira), miolo marrom escuro rebaixado;
                        1 caixa de PEDRA (torre): moldura de blocos de pedra com rebites dourados,
                          contorno 181425 (pedra/UI), miolo azul-noite rebaixado;
                        2 aba de nome de MADEIRA e 3 aba de PEDRA (13x13: placa pequena onde vai o
                          nome de quem fala, em amarelo);
                        4 bico de MADEIRA e 5 bico de PEDRA (8x5: ponta do balao das placas,
                          pendurada embaixo da caixa).
                      As caixas sao 9-slice LADRILHADO (nao esticado): cantos 6x6 (o de baixo/
                      direita tem +1 px da sombra), e as bordas e o miolo se repetem de 12 em 12
                      px (as emendas das tabuas/pedras tem periodo 6, entao repetir nao mostra
                      costura). Sombra de 1 px (181425) embaixo e a direita.
  ui/icone_ler.png    144x10, 16 quadros de 9x10: seta para CIMA amarela (contorno 181425) que
                      aparece sobre a placa com o pato perto: "aperte CIMA para ler". Ela pula
                      1 px e um brilho branco corre pela seta (laco de 16 desenhos distintos).
  ui/seta_avancar.png 112x8, 16 quadros de 7x8: setinha para BAIXO branca (contorno 181425) no
                      canto da caixa quando a fala espera o jogador apertar PULO/ENTER. Desce e
                      sobe 2 px com um brilho correndo (16 desenhos distintos, laco).
  ui/fonte_pequena.png fonte pequena das caixas de texto: maiusculas de 5 px de altura (3 px de
                      largura na maioria; M e W 5, N 4), acentos de 2 linhas em cima (1 linha
                      de folga) e cedilha/virgula 2 linhas abaixo. Celula de 6x10 (letra da
                      linha 3 a 7), uma linha so, branca (o jogo tinge). As larguras vao para
                      scripts/interface/pixel_font/glifos_fonte_pequena.gd (bloco "FONTE PEQUENA", reescrito pelo --salvar).

Uso: python tools/arte/revisao_17_caixa.py [--salvar]
  previa: tools/arte/saida/revisao_17.png (folha ampliada) e GIFs revisao_17_*.gif
  --salvar: grava os PNG 1:1 (so se paleta e quadros passarem) e atualiza o bloco da fonte
            pequena em scripts/interface/pixel_font/glifos_fonte_pequena.gd
"""
import os
import re
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.contorno import CONTORNO, CONTORNO_PEDRA  # noqa: E402
from pixelkit.paleta import ENDESGA32  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
PIXEL_FONT_GD = os.path.join(ROOT, "scripts", "interface", "pixel_font", "glifos_fonte_pequena.gd")
os.makedirs(OUT, exist_ok=True)

N = 16
PAL = set(ENDESGA32)

BRANCO, CINZA_L, CINZA, CINZA_E, NOITE_L, NOITE, PRETO = (
    "ffffff", "c0cbdc", "8b9bb4", "5a6988", "3a4466", "262b44", "181425")
AMAR_L, AMAR, LARANJA = "fee761", "feae34", "f77622"
MAD_BRILHO, MAD_LUZ, MAD, MAD_E, MAD_N = "e4a672", "d77643", "b86f50", "733e39", "3e2731"
SOMBRA = PRETO


def rgba(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in PAL, h
    return t + (255,)


def vazio(w, h):
    return [[None] * w for _ in range(h)]


def put(q, x, y, cor):
    if 0 <= y < len(q) and 0 <= x < len(q[0]):
        q[y][x] = cor


def img(q):
    h, w = len(q), len(q[0])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(h):
        for x in range(w):
            if q[y][x] is not None:
                im.putpixel((x, y), rgba(q[y][x]))
    return im


def tira(quadros):
    w, h = quadros[0].size
    im = Image.new("RGBA", (w * len(quadros), h), (0, 0, 0, 0))
    for i, q in enumerate(quadros):
        im.alpha_composite(q, (i * w, 0))
    return im


def distintos(quadros):
    vistos, ids = {}, []
    for q in quadros:
        ids.append(vistos.setdefault(q.tobytes(), len(vistos)))
    return len(vistos), ids


def formas(quadros):
    """Desenhos distintos descontando deslocamento (recorta a caixa do alfa)."""
    vistos = set()
    for q in quadros:
        bb = q.getchannel("A").getbbox()
        vistos.add(q.crop(bb).tobytes() if bb else b"")
    return len(vistos)


def checa_paleta(im):
    for p in (im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()):
        if p[3] not in (0, 255) or (p[3] and p[:3] not in PAL):
            return False
    return True


# ------------------------------------------------------------------ caixas (9-slice)
CEL = 25          # celula da folha
CAIXA = 24        # caixa sem a sombra (a sombra vai ate 24)
MARGEM = 6        # canto de cima/esquerda; baixo/direita = 7 (com a sombra)
ABA = 12          # aba sem a sombra
ABA_M = 4         # margem da aba (baixo/direita = 5)

TEMAS = {
    "madeira": {
        "linha": CONTORNO,            # 3e2731
        "luz_ce": MAD_BRILHO,         # d=1 em cima/esquerda
        "luz_bd": MAD,                # d=1 embaixo/direita
        "corpo": MAD,                 # tabua
        "corpo_luz": MAD_LUZ,         # veio claro
        "emenda": MAD_E,              # emenda entre tabuas
        "dentro_ce": PRETO,           # borda rebaixada em cima/esquerda (sombra da moldura)
        "dentro_bd": MAD_E,
        "miolo": MAD_N,
        "prego": (CINZA_L, CINZA_E),
    },
    "pedra": {
        "linha": CONTORNO_PEDRA,      # 181425
        "luz_ce": CINZA_L,
        "luz_bd": CINZA_E,
        "corpo": CINZA,
        "corpo_luz": CINZA_L,
        "emenda": CINZA_E,
        "dentro_ce": PRETO,
        "dentro_bd": NOITE_L,
        "miolo": NOITE,
        "prego": (AMAR, LARANJA),
    },
}


def caixa(tema):
    """Caixa 24x24 + 1 px de sombra embaixo/direita (25x25)."""
    t = TEMAS[tema]
    q = vazio(CEL, CEL)
    ult = CAIXA - 1
    dentro = [[False] * CAIXA for _ in range(CAIXA)]
    for y in range(CAIXA):
        for x in range(CAIXA):
            # cantos arredondados (1 px)
            if (x in (0, ult)) and (y in (0, ult)):
                continue
            dentro[y][x] = True
    # sombra: a silhueta 1 px para baixo/direita
    for y in range(CAIXA):
        for x in range(CAIXA):
            if dentro[y][x]:
                put(q, x + 1, y + 1, SOMBRA)
    for y in range(CAIXA):
        for x in range(CAIXA):
            if not dentro[y][x]:
                continue
            d = min(x, y, ult - x, ult - y)
            cima_baixo = min(y, ult - y) <= min(x, ult - x)  # faixa horizontal?
            if d == 0:
                cor = t["linha"]
            elif d == 1:
                cor = t["luz_bd"] if (y == ult - 1 or x == ult - 1) else t["luz_ce"]
            elif d in (2, 3):
                cor = t["corpo"]
                # emendas com periodo 6 ao longo da faixa (ladrilham sem costura)
                ao_longo = x if cima_baixo else y
                if ao_longo % 6 == 3:
                    cor = t["emenda"]
                elif ao_longo % 6 == 0 and d == 2:
                    cor = t["corpo_luz"]
            elif d == 4:
                cor = t["dentro_bd"] if (y == ult - 4 or x == ult - 4) else t["dentro_ce"]
            else:
                cor = t["miolo"]
            q[y][x] = cor
    # pregos/rebites nos 4 cantos da moldura
    claro, escuro = t["prego"]
    for px, py in ((2, 2), (ult - 3, 2), (2, ult - 3), (ult - 3, ult - 3)):
        put(q, px, py, claro)
        put(q, px + 1, py, escuro if tema == "madeira" else claro)
        put(q, px, py + 1, escuro if tema == "madeira" else claro)
        put(q, px + 1, py + 1, escuro)
    return q


def aba(tema):
    """Aba do nome: 12x12 + sombra, 9-slice com margem 4 (3 de moldura + miolo)."""
    t = TEMAS[tema]
    q = vazio(CEL, CEL)
    ult = ABA - 1
    for y in range(ABA):
        for x in range(ABA):
            if (x in (0, ult)) and (y in (0, ult)):
                continue
            put(q, x + 1, y + 1, SOMBRA)
    for y in range(ABA):
        for x in range(ABA):
            if (x in (0, ult)) and (y in (0, ult)):
                continue
            d = min(x, y, ult - x, ult - y)
            if d == 0:
                cor = t["linha"]
            elif d == 1:
                cor = t["luz_bd"] if (y == ult - 1 or x == ult - 1) else t["luz_ce"]
            elif d == 2:
                cor = t["dentro_bd"] if (y == ult - 2 or x == ult - 2) else t["dentro_ce"]
            else:
                cor = t["miolo"]
            q[y][x] = cor
    return q


def bico(tema):
    """Ponta do balao (8x5 com a sombra), pendurada embaixo da caixa, apontando para baixo."""
    t = TEMAS[tema]
    q = vazio(CEL, CEL)
    forma = ["LCCCCCL",
             ".LCCCL.",
             "..LCL..",
             "...L..."]
    for y, r in enumerate(forma):
        for x, ch in enumerate(r):
            if ch != ".":
                put(q, x + 1, y + 1, SOMBRA)
    for y, r in enumerate(forma):
        for x, ch in enumerate(r):
            if ch == "L":
                q[y][x] = t["linha"]
            elif ch == "C":
                q[y][x] = t["corpo"] if y == 0 else t["luz_bd"]
    return q


PECAS = {
    # peca: [x, y, largura, altura, margem esq, cima, dir, baixo]
    "caixa_madeira": [0, 0, 25, 25, 6, 6, 7, 7],
    "caixa_pedra": [25, 0, 25, 25, 6, 6, 7, 7],
    "aba_madeira": [50, 0, 13, 13, 4, 4, 5, 5],
    "aba_pedra": [75, 0, 13, 13, 4, 4, 5, 5],
    "bico_madeira": [100, 0, 8, 5, 0, 0, 0, 0],
    "bico_pedra": [125, 0, 8, 5, 0, 0, 0, 0],
}


def folha_caixas():
    pecas = [caixa("madeira"), caixa("pedra"), aba("madeira"), aba("pedra"),
             bico("madeira"), bico("pedra")]
    im = Image.new("RGBA", (CEL * len(pecas), CEL), (0, 0, 0, 0))
    for i, p in enumerate(pecas):
        im.alpha_composite(img(p), (i * CEL, 0))
    return im


def nove(folha, peca, w, h):
    """Simula o 9-slice ladrilhado do jogo (scripts/interface/caixa_texto/moldura_caixa.gd) para a previa."""
    x0, y0, pw, ph, ml, mt, mr, mb = PECAS[peca]
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sx = [x0, x0 + ml, x0 + pw - mr, x0 + pw]
    sy = [y0, y0 + mt, y0 + ph - mb, y0 + ph]
    dx = [0, ml, w - mr, w]
    dy = [0, mt, h - mb, h]
    for j in range(3):
        for i in range(3):
            tw, th = sx[i + 1] - sx[i], sy[j + 1] - sy[j]
            reg = folha.crop((sx[i], sy[j], sx[i + 1], sy[j + 1]))
            yy = dy[j]
            while yy < dy[j + 1]:
                xx = dx[i]
                hh = min(th, dy[j + 1] - yy)
                while xx < dx[i + 1]:
                    ww = min(tw, dx[i + 1] - xx)
                    out.alpha_composite(reg.crop((0, 0, ww, hh)), (xx, yy))
                    xx += tw
                yy += th
    return out


# ------------------------------------------------------------------ icones animados
SETA_CIMA = ["...X...",
             "..XXX..",
             ".XXXXX.",
             "XXXXXXX",
             "..XXX..",
             "..XXX.."]
SETA_BAIXO = ["XXXXX",
              ".XXX.",
              "..X.."]


def _icone(forma, w, h, f, bob, cor, cor_sombra, brilho, caminho):
    q = vazio(w, h)
    fw, fh = len(forma[0]), len(forma)
    ox = (w - fw - 2) // 2 + 1
    oy = 1 + bob
    cheios = []
    for y, r in enumerate(forma):
        for x, ch in enumerate(r):
            if ch == "X":
                cheios.append((x, y))
    for x, y in cheios:
        for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            put(q, ox + x + ddx, oy + y + ddy, PRETO)
    for x, y in cheios:
        put(q, ox + x, oy + y, cor_sombra if y == fh - 1 or (forma is SETA_CIMA and x >= 4 and y >= 3)
            else cor)
    for k in caminho[f]:
        x, y = cheios[k]
        put(q, ox + x, oy + y, brilho)
    return q


def icone_ler():
    w, h = 9, 10
    # pulo de 1 px (sobe rapido, desce devagar) e brilho correndo pela seta, de baixo para cima
    bob = [1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    cheios = [(x, y) for y, r in enumerate(SETA_CIMA) for x, ch in enumerate(r) if ch == "X"]
    ordem = sorted(range(len(cheios)), key=lambda k: (-cheios[k][1], cheios[k][0]))
    caminho = []
    for f in range(N):
        if f < 11:
            caminho.append([ordem[f * 2], ordem[min(len(ordem) - 1, f * 2 + 1)]])
        else:
            caminho.append([ordem[(f - 11) * 4 % len(ordem)]])  # rastro solto no fim do laco
    return [img(_icone(SETA_CIMA, w, h, f, bob[f], AMAR_L, AMAR, BRANCO, caminho)) for f in range(N)]


def seta_avancar():
    w, h = 7, 8
    bob = [0, 0, 1, 1, 2, 2, 2, 1, 1, 0, 0, 1, 1, 2, 2, 1]
    cheios = [(x, y) for y, r in enumerate(SETA_BAIXO) for x, ch in enumerate(r) if ch == "X"]
    n = len(cheios)  # 9
    caminho = [[k] for k in range(n)] + [[k, k + 1] for k in range(0, 7)]
    return [img(_icone(SETA_BAIXO, w, h, f, bob[f], BRANCO, CINZA_L, AMAR_L, caminho)) for f in range(N)]


# ------------------------------------------------------------------ fonte pequena
F_CEL = (6, 10)
F_TOP = 3  # linha da celula onde comeca a letra (5 px)
GLIFOS = {
    "A": [".X.", "X.X", "XXX", "X.X", "X.X"],
    "B": ["XX.", "X.X", "XX.", "X.X", "XX."],
    "C": [".XX", "X..", "X..", "X..", ".XX"],
    "D": ["XX.", "X.X", "X.X", "X.X", "XX."],
    "E": ["XXX", "X..", "XX.", "X..", "XXX"],
    "F": ["XXX", "X..", "XX.", "X..", "X.."],
    "G": [".XX", "X..", "X.X", "X.X", ".XX"],
    "H": ["X.X", "X.X", "XXX", "X.X", "X.X"],
    "I": ["XXX", ".X.", ".X.", ".X.", "XXX"],
    "J": ["..X", "..X", "..X", "X.X", ".X."],
    "K": ["X.X", "X.X", "XX.", "X.X", "X.X"],
    "L": ["X..", "X..", "X..", "X..", "XXX"],
    "M": ["X...X", "XX.XX", "X.X.X", "X...X", "X...X"],
    "N": ["X..X", "XX.X", "X.XX", "X..X", "X..X"],
    "O": [".X.", "X.X", "X.X", "X.X", ".X."],
    "P": ["XX.", "X.X", "XX.", "X..", "X.."],
    "Q": [".X.", "X.X", "X.X", "XX.", ".XX"],
    "R": ["XX.", "X.X", "XX.", "X.X", "X.X"],
    "S": [".XX", "X..", ".X.", "..X", "XX."],
    "T": ["XXX", ".X.", ".X.", ".X.", ".X."],
    "U": ["X.X", "X.X", "X.X", "X.X", "XXX"],
    "V": ["X.X", "X.X", "X.X", "X.X", ".X."],
    "W": ["X...X", "X...X", "X.X.X", "XX.XX", "X...X"],
    "X": ["X.X", "X.X", ".X.", "X.X", "X.X"],
    "Y": ["X.X", "X.X", ".X.", ".X.", ".X."],
    "Z": ["XXX", "..X", ".X.", "X..", "XXX"],
    "0": ["XXX", "X.X", "X.X", "X.X", "XXX"],
    "1": [".X.", "XX.", ".X.", ".X.", "XXX"],
    "2": ["XX.", "..X", ".X.", "X..", "XXX"],
    "3": ["XX.", "..X", ".X.", "..X", "XX."],
    "4": ["X.X", "X.X", "XXX", "..X", "..X"],
    "5": ["XXX", "X..", "XX.", "..X", "XX."],
    "6": [".XX", "X..", "XXX", "X.X", "XXX"],
    "7": ["XXX", "..X", ".X.", ".X.", ".X."],
    "8": ["XXX", "X.X", "XXX", "X.X", "XXX"],
    "9": ["XXX", "X.X", "XXX", "..X", "XX."],
    " ": ["..", "..", "..", "..", ".."],
    ".": [".", ".", ".", ".", "X"],
    ",": [".", ".", ".", ".", "X", "X"],
    ":": [".", "X", ".", "X", "."],
    ";": [".", "X", ".", "X", "X", "X"],
    "!": ["X", "X", "X", ".", "X"],
    "?": ["XX.", "..X", ".X.", "...", ".X."],
    "/": ["..X", "..X", ".X.", "X..", "X.."],
    "-": ["..", "..", "XX", "..", ".."],
    "+": ["...", ".X.", "XXX", ".X.", "..."],
    "(": [".X", "X.", "X.", "X.", ".X"],
    ")": ["X.", ".X", ".X", ".X", "X."],
    "[": ["XX", "X.", "X.", "X.", "XX"],
    "]": ["XX", ".X", ".X", ".X", "XX"],
    "<": ["..X", ".X.", "X..", ".X.", "..X"],
    ">": ["X..", ".X.", "..X", ".X.", "X.."],
    "%": ["X.X", "..X", ".X.", "X..", "X.X"],
    "'": ["X", "X", ".", ".", "."],
    "\"": ["X.X", "X.X", "...", "...", "..."],
    "=": ["...", "XXX", "...", "XXX", "..."],
    "*": ["...", "X.X", ".X.", "X.X", "..."],
}
# acentos: 2 linhas acima da letra (linhas 0 e 1 da celula; a 2 fica de folga)
ACENTOS = {
    "agudo": ["..X", ".X."],
    "grave": ["X..", ".X."],
    "circ": [".X.", "X.X"],
    "til": [".XX", "XX."],
}
ACENTUADAS = {
    "Á": ("A", "agudo"), "À": ("A", "grave"), "Â": ("A", "circ"), "Ã": ("A", "til"),
    "É": ("E", "agudo"), "Ê": ("E", "circ"), "Í": ("I", "agudo"), "Ó": ("O", "agudo"),
    "Ô": ("O", "circ"), "Õ": ("O", "til"), "Ú": ("U", "agudo"),
}
ORDEM_FONTE = (list("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789") +
               [" ", ".", ",", ":", ";", "!", "?", "/", "-", "+", "(", ")", "[", "]", "<", ">",
                "%", "'", "\"", "=", "*"] + list(ACENTUADAS) + ["Ç"])


def glifo(ch):
    """Devolve (largura, grade F_CEL) do caractere."""
    w, h = F_CEL
    q = vazio(w, h)
    if ch == "Ç":
        base = GLIFOS["C"]
        larg = 3
        for y, r in enumerate(base):
            for x, c in enumerate(r):
                if c == "X":
                    q[F_TOP + y][x] = BRANCO
        q[F_TOP + 5][1] = BRANCO
        q[F_TOP + 6][0] = BRANCO
        return larg, q
    if ch in ACENTUADAS:
        letra, ac = ACENTUADAS[ch]
        base = GLIFOS[letra]
        larg = max(len(base[0]), len(ACENTOS[ac][0]))
        for y, r in enumerate(base):
            for x, c in enumerate(r):
                if c == "X":
                    q[F_TOP + y][x] = BRANCO
        # acento centrado na letra (todos com 3 px: comeca na coluna 0)
        ax = 0 if len(ACENTOS[ac][0]) >= len(base[0]) else (len(base[0]) - len(ACENTOS[ac][0])) // 2
        for y, r in enumerate(ACENTOS[ac]):
            for x, c in enumerate(r):
                if c == "X":
                    q[y][ax + x] = BRANCO
        return larg, q
    base = GLIFOS[ch]
    larg = len(base[0])
    for y, r in enumerate(base):
        for x, c in enumerate(r):
            if c == "X":
                q[F_TOP + y][x] = BRANCO
    return larg, q


def fonte_pequena():
    w, h = F_CEL
    im = Image.new("RGBA", (w * len(ORDEM_FONTE), h), (0, 0, 0, 0))
    larguras = {}
    for i, ch in enumerate(ORDEM_FONTE):
        lg, q = glifo(ch)
        larguras[ch] = (i, lg)
        im.alpha_composite(img(q), (i * w, 0))
    return im, larguras


def bloco_fonte(larguras):
    linhas = ["# BEGIN FONTE PEQUENA (gerado por tools/arte/revisao_17_caixa.py --salvar; nao editar)",
              "const PEQ_CELL := Vector2i(%d, %d)" % F_CEL,
              "const PEQ_TOP := %d  # linha da celula onde comeca a letra (5 px de altura)" % F_TOP,
              "const PEQ_ALT := 5",
              "const PEQ_SPACING := 1.0",
              "## letra: [indice no atlas ui/fonte_pequena.png, largura em px]",
              "const PEQ_GLYPHS := {"]
    for ch in ORDEM_FONTE:
        i, lg = larguras[ch]
        k = "\\\"" if ch == "\"" else ch
        linhas.append("\t\"%s\": [%d, %d]," % (k, i, lg))
    linhas += ["}", "# END FONTE PEQUENA"]
    return "\n".join(linhas)


def escreve(im, larguras, texto, cor=BRANCO, esc=1):
    """Escreve 'texto' em 'im' com a fonte pequena (previa)."""
    w, h = F_CEL
    out = Image.new("RGBA", (max(1, sum(larguras.get(c, (0, 2))[1] + 1 for c in texto)), h), (0, 0, 0, 0))
    x = 0
    col = rgba(cor)
    for ch in texto:
        if ch not in larguras:
            x += 3
            continue
        i, lg = larguras[ch]
        g = im.crop((i * w, 0, i * w + lg, h))
        px = g.load()
        for yy in range(h):
            for xx in range(lg):
                if px[xx, yy][3]:
                    out.putpixel((x + xx, yy), col)
        x += lg + 1
    return out


# ------------------------------------------------------------------ previa
# Medidas iguais as de scripts/interface/caixa_texto/texto_caixa.gd e scripts/interface/ui/legenda_ui.gd (a previa mostra o que o jogo desenha).
LINHA, PAD_X, PAD_Y, PAD_BAIXO = 9, 8, 8, 9
LEGENDA_LARGURA, LEGENDA_LARG_MIN = 264, 160  # FilaLegendas.LEGENDA_LARGURA, LegendaUi.LEGENDA_LARG_MIN
LARGURA_BALAO = 200  # dica.gd


def largura(larguras, s):
    """FontePequena.largura: soma das larguras + 1 px entre letras (letra sem glifo = 2 px)."""
    if not s:
        return 0
    return sum(larguras[c][1] if c in larguras else 2 for c in s) + len(s) - 1


def quebra(larguras, texto, max_w):
    """TextoCaixa.quebra."""
    out = []
    for bloco in texto.replace("\n", "|").split("|"):
        linha = ""
        for pal in bloco.split():
            tenta = pal if not linha else linha + " " + pal
            if not linha or largura(larguras, tenta) <= max_w:
                linha = tenta
            else:
                out.append(linha)
                linha = pal
        out.append(linha)
    return out


def tamanho_caixa(larguras, linhas, largura_min=0):
    """TextoCaixa.medida + tamanho_caixa."""
    mw = max(largura(larguras, l) for l in linhas)
    mh = max(1, len(linhas)) * LINHA - (LINHA - 7)
    return max(largura_min, mw + PAD_X * 2 + 1), mh + PAD_Y + PAD_BAIXO


def desenha_linhas(cena, fonte, larguras, x, y, linhas, centro):
    """TextoCaixa.desenha_linhas: o topo da letra de 5 px fica em y + i * LINHA."""
    for i, l in enumerate(linhas):
        lx = x - largura(larguras, l) // 2 if centro else x
        cena.alpha_composite(escreve(fonte, larguras, l), (lx, y + i * LINHA - F_TOP))


def fala_previa(cena, folha, fonte, larguras, avancar, tema, cx, y0, nome, texto, q):
    """LegendaUi.desenha (fala que espera tecla, texto inteiro). Devolve a altura usada."""
    linhas = quebra(larguras, texto, LEGENDA_LARGURA)
    w, h = tamanho_caixa(larguras, linhas, LEGENDA_LARG_MIN)
    w = max(w, largura(larguras, nome) + 9 + 16)
    x0 = cx - w // 2
    cena.alpha_composite(nove(folha, "caixa_" + tema, w, h), (x0, y0))
    wa = largura(larguras, nome) + 9
    cena.alpha_composite(nove(folha, "aba_" + tema, wa, 15), (x0 + 6, y0 - 10))
    cena.alpha_composite(escreve(fonte, larguras, nome, AMAR_L), (x0 + 10, y0 - 10 + 8 - 2 - F_TOP))
    desenha_linhas(cena, fonte, larguras, x0 + PAD_X, y0 + PAD_Y, linhas, False)
    cena.alpha_composite(avancar[q], (x0 + w - 16, y0 + h - 10))
    return h


def placa_previa(cena, folha, fonte, larguras, tema, px, py, texto):
    """dica.gd _desenha_balao com o balao aberto; (px, py) = pe da placa."""
    linhas = quebra(larguras, texto, LARGURA_BALAO)
    w, h = tamanho_caixa(larguras, linhas)
    topo = py - 22
    x0 = px - w // 2
    y0 = topo - 4 - h
    cena.alpha_composite(nove(folha, "caixa_" + tema, w, h), (x0, y0))
    bx = min(max(-4, x0 - px + 2), x0 - px + w - 10)
    x1, y1, pw, ph = PECAS["bico_" + tema][:4]
    cena.alpha_composite(folha.crop((x1, y1, x1 + pw, y1 + ph)), (px + bx, y0 + h - 1))
    desenha_linhas(cena, fonte, larguras, x0 + w // 2, y0 + PAD_Y, linhas, True)
    return x0, y0, w, h


def previa(folha, ler, avancar, fonte, larguras):
    ceu = (0, 153, 219, 255)
    esc = 4
    W, H = 420, 250
    cena = Image.new("RGBA", (W, H), ceu)
    # falas (como LegendaUi: caixa no alto, aba com o nome, texto quebrado em 264 px, seta de avancar)
    cx = 150
    h1 = fala_previa(cena, folha, fonte, larguras, avancar, "madeira", cx, 14, "REI GAVIÃO",
                     "ORA, ORA... O PATINHO DA FAZENDA! VEIO BUSCAR A PATA? ANTES TERÁ QUE ME VENCER!", 4)
    fala_previa(cena, folha, fonte, larguras, avancar, "pedra", cx, 14 + h1 + 16, "REI GAVIÃO",
                "A PATA É MINHA! DESTA VEZ EU NÃO VOU FUGIR!|AÇÃO: ÁÀÂÃ ÉÊ Í ÓÔÕ Ú Ç 0123456789 ?!.,:()", 10)
    # baloes de placa (dica.gd), um de cada tema, com o pe da placa marcado
    for tema, px, texto in (("madeira", 340, "A FAZENDA DO PATO|E DA PATA"),
                            ("pedra", 340, "BAIXO + PULO DESCE|PELOS DEGRAUS FINOS")):
        py = 66 if tema == "madeira" else 124
        placa_previa(cena, folha, fonte, larguras, tema, px, py, texto)
        for xx in range(px - 8, px + 8):
            for yy in range(py - 20, py):
                cena.putpixel((xx, yy), (115, 62, 57, 255))
    for i in range(N):
        cena.alpha_composite(ler[i], (10 + i * 12, 128))
        cena.alpha_composite(avancar[i], (10 + i * 12, 142))
    cena.alpha_composite(folha, (10, 158))
    cena.alpha_composite(fonte, (10, 195))
    # comparacao com a fonte antiga (7 px), se existir
    antiga = os.path.join(ARTE, "fonte.png")
    if os.path.exists(antiga):
        fa = Image.open(antiga).convert("RGBA")
        cena.alpha_composite(fa.crop((0, 0, min(fa.width, W - 20), fa.height)), (10, 210))
    cena.resize((W * esc, H * esc), Image.NEAREST).save(os.path.join(OUT, "revisao_17.png"))
    for nome, qs in (("ler", ler), ("avancar", avancar)):
        fr = []
        for q in qs:
            bg = Image.new("RGBA", q.size, (59, 39, 49, 255))
            bg.alpha_composite(q)
            fr.append(bg.convert("RGB").resize((q.width * 12, q.height * 12), Image.NEAREST))
        fr[0].save(os.path.join(OUT, "revisao_17_%s.gif" % nome), save_all=True,
                   append_images=fr[1:], duration=70, loop=0, disposal=1)


def main():
    folha = folha_caixas()
    ler = icone_ler()
    avancar = seta_avancar()
    fonte, larguras = fonte_pequena()
    ok = True
    for nome, qs in (("icone_ler", ler), ("seta_avancar", avancar)):
        n, ids = distintos(qs)
        fm = formas(qs)
        t = tira(qs)
        bom = n >= 15 and checa_paleta(t)
        ok = ok and bom
        print("%-13s %dx%d  %d distintos %s  (%d sem contar deslocamento)%s" % (
            nome, t.width, t.height, n, ids, fm, "" if bom else "  !! reprovada"))
    for nome, im in (("caixa_texto", folha), ("fonte_pequena", fonte)):
        bom = checa_paleta(im)
        ok = ok and bom
        print("%-13s %dx%d %s" % (nome, im.width, im.height, "ok" if bom else "!! paleta"))
    previa(folha, ler, avancar, fonte, larguras)
    print("previa: tools/arte/saida/revisao_17.png (+ revisao_17_ler.gif, revisao_17_avancar.gif)")
    if "--salvar" in sys.argv:
        if not ok:
            print("NAO gravei: corrija os avisos acima")
            return
        ui = os.path.join(ARTE, "ui")
        os.makedirs(ui, exist_ok=True)
        folha.save(os.path.join(ui, "caixa_texto.png"))
        tira(ler).save(os.path.join(ui, "icone_ler.png"))
        tira(avancar).save(os.path.join(ui, "seta_avancar.png"))
        fonte.save(os.path.join(ui, "fonte_pequena.png"))
        txt = open(PIXEL_FONT_GD, encoding="utf-8").read()
        bloco = bloco_fonte(larguras)
        if "# BEGIN FONTE PEQUENA" in txt:
            txt = re.sub(r"# BEGIN FONTE PEQUENA.*?# END FONTE PEQUENA", lambda _m: bloco, txt, flags=re.S)
        else:
            txt = txt.rstrip("\n") + "\n\n\n" + bloco + "\n"
        with open(PIXEL_FONT_GD, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
        print("gravados ui/caixa_texto.png, ui/icone_ler.png, ui/seta_avancar.png, "
              "ui/fonte_pequena.png e o bloco FONTE PEQUENA de scripts/interface/pixel_font/glifos_fonte_pequena.gd")


if __name__ == "__main__":
    main()
