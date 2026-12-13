"""Previas ampliadas em tools/arte/saida/: os tilesets lado a lado e um trecho de chao montado."""
import os

from PIL import Image
from revisao_19_brejo_tiles_partes.blocos import T, bloco

# chao de mentira: degrau, plataforma e poca (cada letra = um indice do auto-tile)
MAPA_DA_CENA = [
    "..........................",
    "..........................",
    "........789A..............",
    "..........................",
    "..................4556....",
    "45g5h56...........cddde...",
    "cddiddeE....45ff56cdjdde..",
    "cdddkdde4556cddddecddddeD.",
]
INDICE_DA_LETRA = {"4": 4, "5": 5, "6": 6, "7": 8, "8": 9, "9": 9, "A": 10, "c": 12, "d": 13, "e": 14,
                   "g": 17, "h": 19, "f": 16, "i": 21, "j": 23, "k": 22, "E": 7, "D": 25}


def previa(ims, caminho, z=6):
    """Lado a lado ampliado."""
    w = sum(i.width for i in ims) + 8 * (len(ims) - 1)
    out = Image.new("RGBA", (w, 160), (139, 155, 180, 255))
    x = 0
    for i in ims:
        out.alpha_composite(i, (x, 0))
        x += i.width + 8
    out.resize((out.width * z, out.height * z), Image.NEAREST).save(caminho)


def cena(ts, caminho, z=4):
    """Chao de mentira: degrau, plataforma e poca, com os indices do auto-tile."""
    mapa = MAPA_DA_CENA
    out = Image.new("RGBA", (len(mapa[0]) * T, len(mapa) * T), (90, 105, 136, 255))
    celulas = ((x, y, ch) for y, linha in enumerate(mapa) for x, ch in enumerate(linha))
    for x, y, ch in celulas:
        if ch not in INDICE_DA_LETRA:
            continue
        bx, by = bloco(INDICE_DA_LETRA[ch])
        out.alpha_composite(ts.crop((bx, by, bx + T, by + T)), (x * T, y * T))
    out.resize((out.width * z, out.height * z), Image.NEAREST).save(caminho)


def grava_previas(src, umida_im, brejo_im, out):
    previa([src, umida_im, brejo_im], os.path.join(out, "revisao_19_tilesets.png"))
    cena(umida_im, os.path.join(out, "revisao_19_cena_umida.png"))
    cena(brejo_im, os.path.join(out, "revisao_19_cena_brejo.png"))
