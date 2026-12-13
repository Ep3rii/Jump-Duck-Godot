"""Conferencia das tiras: quadros distintos, quadros so deslocados e regra de paleta/alfa."""
from itertools import combinations

from revisao_11_fundos_partes.cores import PAL, hex_de


def distintos(imgs):
    vistos = []
    idx = []
    for im in imgs:
        b = im.tobytes()
        if b not in vistos:
            vistos.append(b)
        idx.append(vistos.index(b))
    return len(vistos), idx


def deslocados(imgs):
    """Pares de quadros que sao o mesmo desenho so deslocado (translacao inteira)."""
    formas = []
    for im in imgs:
        bb = im.getbbox()
        formas.append(im.crop(bb).tobytes() + bytes(str(bb[2] - bb[0]), "ascii") if bb else b"")
    return [(i, j) for i, j in combinations(range(len(imgs)), 2)
            if formas[i] == formas[j] and imgs[i].tobytes() != imgs[j].tobytes()]


def quadros_de(im, fw):
    return [im.crop((i * fw, 0, (i + 1) * fw, im.height)) for i in range(im.width // fw)]


def checa_paleta(nome, im):
    ruins = set()
    for p in im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata():
        if p[3] not in (0, 255):
            ruins.add(("alfa", p[3]))
        elif p[3] and p[:3] not in PAL:
            ruins.add(hex_de(p))
    if ruins:
        print("  !! %s fora da regra: %s" % (nome, sorted(map(str, ruins))[:8]))
    return not ruins
