"""Folha de previa dos portais (saida/portais.png)."""
import os

from PIL import Image

from portais_partes.imagens import tira_img

CEU_PREVIA = (118, 194, 246)
PAREDE_PREVIA = (38, 43, 68)
PORTAIS_DE_FORA = 4    # os 4 primeiros ficam ao ar livre; os outros, dentro da torre


def folha(p, out_dir, S=4):
    """Folha de previa: cada portal numa linha (8 dos 16 quadros), sobre ceu e com o chao."""
    tiras = [(nome, tira_img(qs[::2])) for nome, qs in p.items()]
    LW = max(t.width for _, t in tiras) + 8
    LH = sum(t.height + 8 for _, t in tiras) + 4
    im = Image.new("RGBA", (LW, LH), CEU_PREVIA + (255,))
    y = 4
    for k, (nome, tr) in enumerate(tiras):
        if k >= PORTAIS_DE_FORA:                   # de dentro da torre: parede escura atras
            fundo = Image.new("RGBA", (tr.width, tr.height), PAREDE_PREVIA + (255,))
            im.alpha_composite(fundo, (4, y))
        im.alpha_composite(tr, (4, y))
        for x in range(4, 4 + tr.width):
            im.putpixel((x, y + tr.height), (99, 199, 77, 255) if k < PORTAIS_DE_FORA else (90, 105, 136, 255))
        y += tr.height + 8
    im.resize((LW * S, LH * S), Image.NEAREST).save(os.path.join(out_dir, "portais.png"))
