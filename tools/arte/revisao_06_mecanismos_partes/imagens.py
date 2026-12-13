"""Imagens gravadas: tira PNG de cada peca, folha de previa e GIF de cada linha."""
import os
from itertools import product

from PIL import Image

FUNDO_PREVIA = (118, 194, 246, 255)


def _cola_quadro(im, qd, ox, oy):
    h, w = len(qd), len(qd[0])
    for y, x in product(range(h), range(w)):
        if qd[y][x] is not None:
            im.putpixel((ox + x, oy + y), qd[y][x])


def tira_img(linhas):
    h, w = len(linhas[0][0]), len(linhas[0][0][0])
    n = len(linhas[0])
    im = Image.new("RGBA", (w * n, h * len(linhas)), (0, 0, 0, 0))
    for li, qs in enumerate(linhas):
        for i, qd in enumerate(qs):
            _cola_quadro(im, qd, i * w, li * h)
    return im


def folha(p, out, S=5):
    tiras = [tira_img(ls) for ls in p.values()]
    W = max(t.width for t in tiras) + 8
    H = sum(t.height + 8 for t in tiras) + 4
    im = Image.new("RGBA", (W, H), FUNDO_PREVIA)
    y = 4
    for t in tiras:
        im.alpha_composite(t, (4, y))
        y += t.height + 8
    im.resize((W * S, H * S), Image.NEAREST).save(os.path.join(out, "revisao_06.png"))


def gif(out, nome, qs, esc, ms=90):
    fr = []
    for qd in qs:
        h, w = len(qd), len(qd[0])
        im = Image.new("RGBA", (w, h), FUNDO_PREVIA)
        _cola_quadro(im, qd, 0, 0)
        fr.append(im.convert("RGB").resize((w * esc, h * esc), Image.NEAREST))
    fr[0].save(os.path.join(out, "revisao_06_%s.gif" % nome), save_all=True,
               append_images=fr[1:], duration=ms, loop=0)
