"""Chave (grade de 32), caixa de madeira e fardo de feno (16x16 entregues 2x)."""
from estilo import Desenho
from itens_partes.cores import OURO, OURO_ESC, OURO_LUZ
from objetos_partes.desenho_16 import x2
from pixelkit.paleta import hexc

TRACOS_DE_PALHA = ((6, 3, 3, "S"), (7, 7, 3, "P"), (6, 11, 2, "S"), (1, 5, 2, "S"),
                   (2, 10, 2, "P"), (12, 4, 2, "P"), (12, 9, 2, "S"), (8, 12, 2, "P"))


def chave():
    """A chave que o jogo desenhava em codigo, no dobro: argola quadrada, haste e dois dentes."""
    d = Desenho(32, 32)
    d.rect(3, 9, 12, 14, OURO, "k")
    d.rect(14, 13, 15, 6, OURO, "k")
    d.rect(21, 18, 4, 6, OURO, "k")
    d.rect(26, 18, 3, 4, OURO, "k")
    d.apaga(d.cv.mask_rect(7, 13, 4, 6))
    d.rect(4, 10, 6, 1, OURO_LUZ, None, so=["k"])
    d.rect(4, 10, 1, 4, OURO_LUZ, None, so=["k"])
    d.contorno({"k": OURO_ESC})
    return d.cv


def caixa():
    """Caixa de madeira em 16x16 (cores da Endesga 32): moldura com luz em cima/esquerda e sombra
    embaixo/direita, X de reforco claro com sombra de 1 px embaixo e pregos nos cantos."""
    CONT, SOMB, MAD, LUZ = hexc("3e2731"), hexc("733e39"), hexc("b86f50"), hexc("e4a672")
    d = Desenho(16, 16)
    d.rect(0, 0, 16, 16, CONT)
    d.rect(1, 1, 14, 14, MAD)
    d.rect(1, 1, 14, 1, LUZ)
    d.rect(1, 1, 1, 14, LUZ)
    d.rect(1, 14, 14, 1, SOMB)
    d.rect(14, 1, 1, 14, SOMB)
    xs = set()
    for i in range(2, 14):
        xs.add((i, i))
        xs.add((15 - i, i))
    for (x, y) in xs:
        d.cv.set(x, y, LUZ)
    for (x, y) in xs:
        if (x, y + 1) not in xs and y + 1 < 14:
            d.cv.set(x, y + 1, SOMB)
    for (x, y) in ((2, 2), (13, 2), (2, 13), (13, 13)):
        d.cv.set(x, y, CONT)
    return x2(d.cv)


def feno():
    """Fardo de feno em 16x16 (cores da Endesga 32): palha amarela clara com tracinhos de palha,
    sombra fina embaixo/direita, duas cordas e contorno #733e39 com os cantos arredondados (nao
    usa o laranja da terra como cor do corpo)."""
    CONT, CORDA, CORPO, SOMB, PALHA = (hexc("733e39"), hexc("b86f50"), hexc("fee761"), hexc("feae34"),
                                       hexc("ead4aa"))
    d = Desenho(16, 16)
    d.rect(0, 0, 16, 16, CORPO, "f")
    for (x, y) in ((0, 0), (15, 0), (0, 15), (15, 15)):
        d.cv.px[y][x] = None
        d.cv.part[y][x] = None
    d.contorno({"f": CONT})
    d.rect(1, 14, 14, 1, SOMB)
    d.rect(14, 1, 1, 14, SOMB)
    tons = {"S": SOMB, "P": PALHA}
    for (x, y, w, tom) in TRACOS_DE_PALHA:
        d.rect(x, y, w, 1, tons[tom])
    for x in (4, 10):
        d.rect(x, 1, 2, 14, CORDA)
        d.cv.set(x + 1, 14, CONT)
    return x2(d.cv)
