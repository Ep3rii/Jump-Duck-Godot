"""Tira dos quadros e as conferencias antes de gravar: quadros distintos e paleta (so Endesga 32,
alfa 0 ou 255)."""
from PIL import Image

from revisao_30_portao_partes.cores import PAL
from revisao_30_portao_partes.medidas import H, W


def tira(quadros):
    im = Image.new("RGBA", (W * len(quadros), H), (0, 0, 0, 0))
    for i, q in enumerate(quadros):
        im.paste(q, (i * W, 0))
    return im


def distintos(imgs):
    vistos = []
    idx = []
    for im in imgs:
        b = im.tobytes()
        if b not in vistos:
            vistos.append(b)
        idx.append(vistos.index(b))
    return len(vistos), idx


def checa_paleta(im):
    ruins = set()
    for p in (im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()):
        if p[3] not in (0, 255) or (p[3] and p[:3] not in PAL):
            ruins.add(p)
    return not ruins
