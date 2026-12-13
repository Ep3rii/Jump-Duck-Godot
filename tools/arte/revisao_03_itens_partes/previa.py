"""Linhas de quadros -> imagem, e a previa do lote 3 sobre tres fundos."""
import os

from PIL import Image

from torre_rei_partes.imagens import tira_img

FUNDOS = [(118, 194, 246), (25, 60, 62), (38, 43, 68)]   # ceu, painel verde, noite


def grade_img(linhas):
    tiras = [tira_img(qs) for qs in linhas]
    im = Image.new("RGBA", (tiras[0].width, sum(t.height for t in tiras)), (0, 0, 0, 0))
    y = 0
    for t in tiras:
        im.paste(t, (0, y))
        y += t.height
    return im


def previa(p, out_dir, S=5):
    imgs = [(n, grade_img(ls)) for n, ls in p.items()]
    W = max(i.width for _, i in imgs) * 1 + 8
    H = sum(i.height + 6 for _, i in imgs) + 4
    out = Image.new("RGBA", (W * 3, H), (0, 0, 0, 255))
    for k, bg in enumerate(FUNDOS):
        y = 4
        out.paste(bg + (255,), (k * W, 0, (k + 1) * W, H))
        for _, im in imgs:
            out.alpha_composite(im, (k * W + 4, y))
            y += im.height + 6
    out.resize((out.width * S, out.height * S), Image.NEAREST).save(
        os.path.join(out_dir, "revisao_03.png"))
