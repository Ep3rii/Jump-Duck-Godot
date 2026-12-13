"""Quadros da cutscene -> imagens PIL (tira, ampliacao, gif) e a conferencia de cada animacao."""
import os
from itertools import product

from PIL import Image

from revisao_08_cutscene_partes.cores import PAL
from revisao_08_cutscene_partes.grade import chave, distintos


def tira_img(qs):
    h, w = len(qs[0]), len(qs[0][0])
    im = Image.new("RGBA", (w * len(qs), h), (0, 0, 0, 0))
    px = im.load()
    for (i, g), y, x in product(enumerate(qs), range(h), range(w)):
        if g[y][x] is not None:
            px[i * w + x, y] = g[y][x]
    return im


def amplia(im, s, fundo=(118, 194, 246, 255)):
    bg = Image.new("RGBA", im.size, fundo)
    bg.alpha_composite(im)
    return bg.resize((im.size[0] * s, im.size[1] * s), Image.NEAREST)


def gif(out, nome, qs, ms=80, s=8, fundo=(118, 194, 246)):
    """Grava out/revisao_08_<nome>.gif."""
    fr = [amplia(tira_img([q]), s, fundo + (255,)).convert("RGB") for q in qs]
    fr[0].save(os.path.join(out, "revisao_08_%s.gif" % nome), save_all=True, append_images=fr[1:],
               duration=ms, loop=0)


def confere(nome, qs):
    erros = [(i, x, y, p) for i, g in enumerate(qs) for y, r in enumerate(g) for x, p in enumerate(r)
             if p is not None and (p[:3] not in PAL or p[3] != 255)]
    vistos, rep = {}, []
    for i, g in enumerate(qs):
        k = chave(g)
        if k in vistos:
            rep.append((vistos[k], i))
        else:
            vistos[k] = i
    print("%-18s %3d quadros, %2d distintos%s%s" % (nome, len(qs), distintos(qs),
                                                    "  iguais: %s" % rep if rep else "",
                                                    "  FORA DA PALETA: %s" % erros[:3] if erros else ""))
