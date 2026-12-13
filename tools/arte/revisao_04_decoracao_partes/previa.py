"""Folha de previa do lote 4 (saida/revisao_04.png)."""
import os

from PIL import Image

from revisao_04_decoracao_partes.imagens import tira_img

FUNDO_PREVIA = (118, 194, 246, 255)


def folha(p, out_dir, S=3):
    # tiras muito largas (moinho_pas, copa) vao em duas linhas de 8 quadros
    linhas = []
    for nome, qs in p.items():
        if len(qs) == 16 and len(qs[0][0]) * 16 > 1100:
            linhas += [tira_img(qs[:8]), tira_img(qs[8:])]
        else:
            linhas.append(tira_img(qs))
    W = max(t.width for t in linhas) + 8
    H = sum(t.height + 6 for t in linhas) + 4
    im = Image.new("RGBA", (W, H), FUNDO_PREVIA)
    y = 4
    for t in linhas:
        im.alpha_composite(t, (4, y))
        y += t.height + 6
    im.resize((W * S, H * S), Image.NEAREST).save(os.path.join(out_dir, "revisao_04.png"))
