"""Previa das pecas da torre do Rei em tools/arte/saida/ (fora de assets/)."""
import os

from PIL import Image

from torre_rei_partes.imagens import tira_img

FUNDO_PREVIA = {"torre_muito_longe": (118, 194, 246)}
PAREDE = (38, 43, 68)       # #262b44, a parede de dentro da torre


def folha(p, out, S=4):
    """Folha de previa: cada peca numa linha, todos os quadros, sobre a parede da torre."""
    tiras = [(nome, tira_img(qs)) for nome, qs in p.items()]
    W = max(t.width for _, t in tiras) + 8
    H = sum(t.height + 8 for _, t in tiras) + 4
    im = Image.new("RGBA", (W, H), PAREDE + (255,))
    y = 4
    for nome, t in tiras:
        if nome in FUNDO_PREVIA:
            im.paste(FUNDO_PREVIA[nome] + (255,), (2, y - 2, 6 + t.width, y + t.height + 2))
        im.alpha_composite(t, (4, y))
        y += t.height + 8
    im.resize((W * S, H * S), Image.NEAREST).save(os.path.join(out, "torre_rei.png"))
