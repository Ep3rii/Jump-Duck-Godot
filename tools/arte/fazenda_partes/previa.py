"""Previas da fazenda em tools/arte/saida/: a folha com todas as tiras e o detalhe ampliado."""
import os

from PIL import Image

from fazenda_partes.imagens import tira_img


def folha(p, out, S=5):
    """Folha de previa: cada peca numa linha, todos os quadros, sobre ceu e com a grama embaixo."""
    tiras = [(nome, tira_img(qs)) for nome, qs in p.items()]
    W = max(t.width for _, t in tiras) + 8
    H = sum(t.height + 8 for _, t in tiras) + 4
    im = Image.new("RGBA", (W, H), (118, 194, 246, 255))
    y = 4
    for _, t in tiras:
        im.alpha_composite(t, (4, y))
        for x in range(4, 4 + t.width):          # linha da grama (onde a peca apoia)
            im.putpixel((x, y + t.height), (99, 199, 77, 255))
        y += t.height + 8
    im.resize((W * S, H * S), Image.NEAREST).save(os.path.join(out, "fazenda.png"))


def detalhe(p, out, quadros=(0, 4, 8, 12), S=10):
    """Previa de perto: alguns quadros de cada peca lado a lado (para conferir pixel a pixel)."""
    linhas = []
    for nome, qs in p.items():
        sel = quadros if not nome.startswith("cerca_portao") else (0, 1, 6, 9, 12, 15)
        linhas.append(tira_img([qs[i] for i in sel]))
    W = max(t.width for t in linhas) + 4
    H = sum(t.height + 4 for t in linhas) + 2
    im = Image.new("RGBA", (W, H), (118, 194, 246, 255))
    y = 2
    for t in linhas:
        im.alpha_composite(t, (2, y))
        y += t.height + 4
    im.resize((W * S, H * S), Image.NEAREST).save(os.path.join(out, "fazenda_detalhe.png"))
