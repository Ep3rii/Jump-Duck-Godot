"""Previa do portao: os 16 quadros ampliados 5x, o portao na parede da torre (fechado e
abrindo) ampliado 4x e o GIF abrindo e fechando."""
import os
from itertools import product

from PIL import Image

from revisao_30_portao_partes.cores import ESC
from revisao_30_portao_partes.medidas import H, W

ESCURO = (24, 20, 37, 255)
SEPARACAO = 2


def _quadros_lado_a_lado(quadros):
    lin = Image.new("RGBA", ((W + SEPARACAO) * 8, (H + SEPARACAO) * 2), ESCURO)
    for i, q in enumerate(quadros):
        lin.alpha_composite(q, ((i % 8) * (W + SEPARACAO), (i // 8) * (H + SEPARACAO)))
    return lin.resize((lin.width * 5, lin.height * 5), Image.NEAREST)


def _cena_na_parede(quadros, arte):
    """Na parede da torre, com os blocos de pedra em volta."""
    parede = Image.open(os.path.join(arte, "fundo", "parede.png")).convert("RGBA")
    cena = Image.new("RGBA", (128, 96), ESCURO)
    for y, x in product(range(0, 96, parede.height), range(0, 128, parede.width)):
        cena.alpha_composite(parede, (x, y))
    cena.alpha_composite(quadros[1], (8, 96 - 16 - H))
    cena.alpha_composite(quadros[13], (72, 96 - 16 - H))
    for x, y in product(range(128), range(80, 96)):
        cena.putpixel((x, y), (0x5a, 0x69, 0x88, 255) if y > 80 else ESC)
    return cena.resize((cena.width * 4, cena.height * 4), Image.NEAREST)


def previa(quadros, arte, pasta):
    lin = _quadros_lado_a_lado(quadros)
    cena = _cena_na_parede(quadros, arte)
    out = Image.new("RGBA", (max(lin.width, cena.width), lin.height + cena.height + 12),
                    (90, 90, 90, 255))
    out.alpha_composite(lin, (0, 0))
    out.alpha_composite(cena, (0, lin.height + 12))
    out.save(os.path.join(pasta, "revisao_30.png"))
    fr = []
    for q in quadros + quadros[::-1][:8]:
        bg = Image.new("RGBA", q.size, ESCURO)
        bg.alpha_composite(q)
        fr.append(bg.convert("RGB").resize((W * 6, H * 6), Image.NEAREST))
    fr[0].save(os.path.join(pasta, "revisao_30_portao.gif"), save_all=True, append_images=fr[1:],
               duration=110, loop=0, disposal=1)
