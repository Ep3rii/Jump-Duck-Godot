"""Fonte pequena: o atlas ui/fonte_pequena.png, o bloco FONTE PEQUENA do .gd e a escrita da previa."""
import re
from itertools import product

from PIL import Image
from revisao_17_caixa_partes.cores import BRANCO, rgba
from revisao_17_caixa_partes.glifos_dados import ACENTOS, ACENTUADAS, F_CEL, F_TOP, GLIFOS, ORDEM_FONTE
from revisao_17_caixa_partes.grade import cheios_da_forma, img, vazio

INICIO_BLOCO, FIM_BLOCO = "# BEGIN FONTE PEQUENA", "# END FONTE PEQUENA"


def _pinta(q, forma, x0, y0):
    for x, y in cheios_da_forma(forma):
        q[y0 + y][x0 + x] = BRANCO


def glifo(ch):
    """Devolve (largura, grade F_CEL) do caractere."""
    w, h = F_CEL
    q = vazio(w, h)
    if ch == "Ç":
        _pinta(q, GLIFOS["C"], 0, F_TOP)
        q[F_TOP + 5][1] = BRANCO
        q[F_TOP + 6][0] = BRANCO
        return 3, q
    if ch in ACENTUADAS:
        letra, ac = ACENTUADAS[ch]
        base, acento = GLIFOS[letra], ACENTOS[ac]
        _pinta(q, base, 0, F_TOP)
        # acento centrado na letra (todos com 3 px: comeca na coluna 0)
        ax = 0 if len(acento[0]) >= len(base[0]) else (len(base[0]) - len(acento[0])) // 2
        _pinta(q, acento, ax, 0)
        return max(len(base[0]), len(acento[0])), q
    base = GLIFOS[ch]
    _pinta(q, base, 0, F_TOP)
    return len(base[0]), q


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
    linhas = [INICIO_BLOCO + " (gerado por tools/arte/revisao_17_caixa.py --salvar; nao editar)",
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
    linhas += ["}", FIM_BLOCO]
    return "\n".join(linhas)


def atualiza_bloco_gd(caminho_gd, larguras):
    """Reescreve o bloco FONTE PEQUENA do .gd (ou o acrescenta no fim, se ainda nao existir)."""
    txt = open(caminho_gd, encoding="utf-8").read()
    bloco = bloco_fonte(larguras)
    if INICIO_BLOCO in txt:
        txt = re.sub(r"# BEGIN FONTE PEQUENA.*?# END FONTE PEQUENA", lambda _m: bloco, txt, flags=re.S)
    else:
        txt = txt.rstrip("\n") + "\n\n\n" + bloco + "\n"
    with open(caminho_gd, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)


def _cola_glifo(out, g, lg, h, x, col):
    px = g.load()
    for yy, xx in product(range(h), range(lg)):
        if px[xx, yy][3]:
            out.putpixel((x + xx, yy), col)


def escreve(im, larguras, texto, cor=BRANCO):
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
        _cola_glifo(out, im.crop((i * w, 0, i * w + lg, h)), lg, h, x, col)
        x += lg + 1
    return out
