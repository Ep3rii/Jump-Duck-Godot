"""Previas do lote: GIF ampliado de cada tira e a folha com todas as tiras."""
from PIL import Image

from revisao_01_pato_partes.agua import AGUA_Y
from revisao_01_pato_partes.cores import N, S

CEU = (118, 194, 246, 255)
AGUA_PREVIA = (0, 153, 219, 255)
TIRAS_NA_AGUA = ("pato_nadando", "pato_boiando")
ESCALA_GIF = 8
ESCALA_FOLHA = 6


def _quadro_do_gif(im, i, com_agua):
    f = Image.new("RGBA", (S, S), CEU)
    f.alpha_composite(im.crop((i * S, 0, i * S + S, S)))
    if com_agua:
        _pinta_agua(f, im, i)
    return f.resize((S * ESCALA_GIF, S * ESCALA_GIF), Image.NEAREST).convert("P", palette=Image.ADAPTIVE)


def _pinta_agua(f, im, i):
    """Embaixo da linha d'agua o vazio do quadro vira agua."""
    ff = f.load()
    for x, y in [(x, y) for y in range(AGUA_Y, S) for x in range(S)]:
        if im.getpixel((i * S + x, y))[3] == 0:
            ff[x, y] = AGUA_PREVIA


def salva_gif(caminho, nome, im, fps):
    """GIF ampliado sobre o azul do ceu."""
    frames = [_quadro_do_gif(im, i, nome in TIRAS_NA_AGUA) for i in range(N)]
    dur = int(round(1000.0 / fps))
    frames[0].save(caminho, save_all=True, append_images=frames[1:], duration=dur, loop=0)


def salva_folha(tiras, caminho):
    """Folha de previa: uma tira por linha, ampliada 6x."""
    w = S * N + 4
    h = len(tiras) * (S + 2) + 2
    folha = Image.new("RGBA", (w, h), CEU)
    for i, (nome, im) in enumerate(tiras):
        folha.alpha_composite(im, (2, 2 + i * (S + 2)))
    folha = folha.resize((w * ESCALA_FOLHA, h * ESCALA_FOLHA), Image.NEAREST)
    folha.save(caminho)
