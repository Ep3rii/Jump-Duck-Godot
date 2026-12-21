"""Rastros do jacare gigante: ossos, troncos mordidos, a sombra dele e o tronco que ele parte."""
from itertools import product

from PIL import Image

from revisao_47_palafitas_partes.tinta import (BRILHO, CLARO, CONTORNO, ESCURO, MADEIRA, MUSGO, MUSGO_CLARO, bloco,
                                               contorna, folha, ponto, tira)

QUADROS = 16
OSSO, OSSO_SOMBRA, BRANCO = "ead4aa", "e4a672", "ffffff"
SOMBRA, SOMBRA_CLARA = "181425", "262b44"
BICHO_W, BICHO_H = 88, 36


def _costelas():
    img = folha(32, 16)
    bloco(img, 3, 13, 28, 14, OSSO)
    for i, x in enumerate(range(5, 27, 5)):
        alto = (9, 11, 11, 9, 6)[i]
        for y in range(alto):
            curva = 0 if y < alto - 3 else y - alto + 3
            ponto(img, x + curva, 12 - y, OSSO)
            ponto(img, x + 1 + curva, 12 - y, OSSO_SOMBRA)
    return contorna(img)


def _cranio():
    img = folha(32, 16)
    bloco(img, 8, 6, 17, 14, OSSO)
    bloco(img, 9, 5, 16, 5, BRANCO)
    bloco(img, 18, 10, 25, 14, OSSO)
    bloco(img, 18, 14, 25, 14, OSSO_SOMBRA)
    bloco(img, 11, 8, 13, 10, CONTORNO)
    for x in (19, 21, 23, 25):
        ponto(img, x, 13, CONTORNO)
    bloco(img, 5, 3, 7, 5, OSSO_SOMBRA)
    bloco(img, 4, 2, 5, 3, OSSO)
    return contorna(img)


def _espinha():
    img = folha(32, 16)
    bloco(img, 4, 12, 26, 12, OSSO)
    for x in range(8, 24, 4):
        bloco(img, x, 9, x, 14, OSSO_SOMBRA)
    bloco(img, 24, 10, 28, 14, OSSO)
    ponto(img, 26, 11, CONTORNO)
    for x, y in ((3, 10), (2, 9), (3, 14), (2, 14)):
        ponto(img, x, y, OSSO)
    return contorna(img)


def ossos():
    return tira([_costelas(), _cranio(), _espinha()])


def _tronco(img, x0, x1, y0):
    bloco(img, x0, y0, x1, 14, MADEIRA)
    bloco(img, x0, y0, x1, y0 + 1, CLARO)
    bloco(img, x0, 13, x1, 14, ESCURO)
    for x in range(x0 + 3, x1, 6):
        bloco(img, x, y0 + 3, x + 2, y0 + 3, ESCURO)


def _dentada(img, x, y, largura):
    """Bocado em ziguezague: a marca dos dentes."""
    for i in range(largura):
        fundo = y + 3 + (0, 2, 3, 1)[i % 4]
        for linha in range(0, fundo):
            img.putpixel((x + i, linha), (0, 0, 0, 0))
        ponto(img, x + i, fundo, BRILHO)


def tronco_mordido():
    deitado, em_pe = folha(32, 16), folha(32, 16)
    _tronco(deitado, 2, 29, 6)
    bloco(deitado, 4, 6, 8, 7, MUSGO_CLARO)
    bloco(deitado, 5, 8, 7, 8, MUSGO)
    _dentada(deitado, 14, 6, 9)
    _tronco(em_pe, 9, 22, 2)
    _dentada(em_pe, 15, 4, 8)
    bloco(em_pe, 6, 13, 25, 14, ESCURO)
    return tira([contorna(deitado), contorna(em_pe)])


def sombra(arte_do_chefe):
    """Silhueta do nado do chefe (16 primeiros quadros, linha sem dano), so as formas."""
    quadros = []
    for q in range(QUADROS):
        bicho = arte_do_chefe.crop((q * BICHO_W, 0, (q + 1) * BICHO_W, BICHO_H))
        img = folha(BICHO_W, BICHO_H)
        for x, y in product(range(BICHO_W), range(BICHO_H)):
            _ponto_da_sombra(img, bicho, x, y)
        quadros.append(img)
    return tira(quadros)


def _ponto_da_sombra(img, bicho, x, y):
    if not bicho.getpixel((x, y))[3]:
        return
    acima = y > 0 and bicho.getpixel((x, y - 1))[3]
    ponto(img, x, y, SOMBRA if acima else SOMBRA_CLARA)


def tronco_partido(arte_do_tronco):
    """16 quadros x 2 linhas (metade esquerda e direita): racha no meio, empina e afunda."""
    saida = Image.new("RGBA", (QUADROS * 16, 32), (0, 0, 0, 0))
    for linha, origem in ((0, 0), (1, 2)):
        pedaco = arte_do_tronco.crop((0, origem * 16, 16, origem * 16 + 16))
        for q in range(QUADROS):
            saida.paste(_metade(pedaco, q, 1 if linha == 0 else -1), (q * 16, linha * 16))
    return saida


def _metade(pedaco, q, lado):
    img = folha(16, 16)
    for x in range(16):
        perto_do_corte = x if lado > 0 else 15 - x
        desce = q * perto_do_corte // 20 + max(0, q - 6)
        coluna = pedaco.crop((x, 0, x + 1, 16 - min(15, desce)))
        img.paste(coluna, (x, min(15, desce)))
    corte = 15 if lado > 0 else 0
    for y in range(16):
        if img.getpixel((corte, y))[3]:
            ponto(img, corte - lado * ((y + q) % 3 == 0), y, BRILHO)
    return img
