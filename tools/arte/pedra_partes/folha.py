"""Folha final do tileset de pedra (64x144, Endesga 32), a mesma ampliada como o Canvas.save()
espera, e os 36 blocos na grade de 32 (para a cena de previa)."""
from pixelkit.canvas import Canvas
from pixelkit.paleta import hexc
from pedra_partes.correcoes import corrige_pedra
from pedra_partes.folha_do_jogo import LEGENDA_PEDRA, PEDRA16


def folha16():
    """Folha final 64x144 (Canvas em pixels do jogo, ja na Endesga 32)."""
    linhas = corrige_pedra(PEDRA16)
    cv = Canvas(len(linhas[0]), len(linhas))
    cheios = ((x, y, LEGENDA_PEDRA[ch]) for y, r in enumerate(linhas) for x, ch in enumerate(r))
    for x, y, c in cheios:
        if c is not None:
            cv.px[y][x] = hexc(c)
    return cv


def folha_para_salvar():
    """folha16() ampliada 8x (4x da grade de 32), o que o Canvas.save() espera para
    tileset_pedra: ele reduz 4x, o reduz2 so amostra e a paleta nao muda nada."""
    f = folha16()
    big = Canvas(f.w * 8, f.h * 8)
    big.blit(f, 0, 0, 8)
    return big


def blocos16():
    """Os 36 blocos da folha final na grade de 32 (para a cena de previa)."""
    f = folha16()
    out = {}
    for i in range(36):
        x0, y0 = (i % 4) * 16, (i // 4) * 16
        out[i] = [[f.px[y0 + y // 2][x0 + x // 2] for x in range(32)] for y in range(32)]
    return out
