"""A folha ui/caixa_texto.png (tabela PECAS, copiada em scripts/interface/caixa_texto/
moldura_caixa.gd) e a simulacao do 9-slice ladrilhado do jogo para a previa."""
from itertools import product

from PIL import Image
from revisao_17_caixa_partes.caixas import CEL, aba, bico, caixa
from revisao_17_caixa_partes.grade import img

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


def _ladrilha(out, reg, x_de, x_ate, y_de, y_ate):
    """Repete 'reg' de x_de..x_ate e y_de..y_ate, cortando a ultima copia de cada eixo."""
    tw, th = reg.size
    yy = y_de
    while yy < y_ate:
        xx = x_de
        hh = min(th, y_ate - yy)
        while xx < x_ate:
            ww = min(tw, x_ate - xx)
            out.alpha_composite(reg.crop((0, 0, ww, hh)), (xx, yy))
            xx += tw
        yy += th


def nove(folha, peca, w, h):
    """Simula o 9-slice ladrilhado do jogo (scripts/interface/caixa_texto/moldura_caixa.gd) para a previa."""
    x0, y0, pw, ph, ml, mt, mr, mb = PECAS[peca]
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sx = [x0, x0 + ml, x0 + pw - mr, x0 + pw]
    sy = [y0, y0 + mt, y0 + ph - mb, y0 + ph]
    dx = [0, ml, w - mr, w]
    dy = [0, mt, h - mb, h]
    for j, i in product(range(3), range(3)):
        reg = folha.crop((sx[i], sy[j], sx[i + 1], sy[j + 1]))
        _ladrilha(out, reg, dx[i], dx[i + 1], dy[j], dy[j + 1])
    return out
