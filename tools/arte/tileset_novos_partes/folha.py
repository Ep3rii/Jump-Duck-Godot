"""Folha final do tileset de grama (64x144 em pixels do jogo, ja na Endesga 32) e a mesma folha
ampliada como o Canvas.save() espera (usada tambem por pedra.py e tileset_cena.py)."""
from pixelkit.canvas import Canvas
from tileset_novos_partes.correcoes import corrige_grama
from tileset_novos_partes.folha_aprovada import GRAMA16


def folha16():
    """Folha final 64x144 (Canvas em pixels do jogo, ja na Endesga 32)."""
    cor = corrige_grama(GRAMA16)
    cv = Canvas(len(GRAMA16[0]), len(GRAMA16))
    for (x, y), c in cor.items():
        if c is not None:
            cv.px[y][x] = (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), 255)
    return cv


def folha_para_salvar():
    """A folha 16x16 ampliada 8x (4x da grade de 32), que e o que o Canvas.save() espera para
    tileset_grama: ele reduz 4x, o reduz2 so amostra (blocos 2x2 de uma cor) e a paleta nao
    muda nada (cores ja da Endesga 32) -> grava exatamente folha16()."""
    f = folha16()
    big = Canvas(f.w * 8, f.h * 8)
    big.blit(f, 0, 0, 8)
    return big
