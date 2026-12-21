"""Mesa do banquete (64x48, blocos de 16 no arranjo da passarela.png), cadeira (2 desenhos de 16x32)
e a fonte do claustro (16 quadros de 48x48, o jato subindo e caindo)."""
from revisao_47_palafitas_partes.tinta import bloco, contorna, folha, ponto, tira

T = 16
CONTORNO, ESCURO, MADEIRA, CLARO, BRILHO = "3e2731", "733e39", "b86f50", "c28569", "e4a672"
TOALHA, TOALHA_CLARA, TOALHA_SOMBRA, OURO = "a22633", "e43b44", "68386c", "feae34"
PEDRA_FUNDO, PEDRA_SOMBRA, PEDRA, PEDRA_CLARA = "181425", "3a4466", "5a6988", "8b9bb4"
AGUA_FUNDA, AGUA, AGUA_CLARA, ESPUMA = "124e89", "0099db", "2ce8f5", "ffffff"


def _tampo(img, coluna):
    x = coluna * T
    bloco(img, x, 0, x + T - 1, 0, CONTORNO)
    bloco(img, x, 1, x + T - 1, 2, BRILHO)
    bloco(img, x, 3, x + T - 1, 5, MADEIRA)
    bloco(img, x, 6, x + T - 1, 6, TOALHA_CLARA)
    bloco(img, x, 7, x + T - 1, 15, TOALHA)
    for k in range(x + 2, x + T, 5):
        bloco(img, k, 8, k, 15, TOALHA_SOMBRA)
    ponto(img, x + 8, 6, OURO)


def _toalha(img, coluna, comprimento):
    x = coluna * T
    bloco(img, x, T, x + T - 1, T + comprimento - 1, TOALHA)
    bloco(img, x, T + comprimento, x + T - 1, T + comprimento, OURO)
    for k in range(x + 2, x + T, 5):
        bloco(img, k, T, k, T + comprimento - 1, TOALHA_SOMBRA)


def _perna(img, coluna):
    x, y = coluna * T, 2 * T
    bloco(img, x + 6, y, x + 9, y + T - 1, CONTORNO)
    bloco(img, x + 7, y, x + 8, y + T - 2, MADEIRA)
    bloco(img, x + 7, y, x + 7, y + T - 2, CLARO)
    bloco(img, x + 5, y + T - 2, x + 10, y + T - 1, CONTORNO)
    if coluna == 1:
        bloco(img, x + 7, y + 5, x + 8, y + 6, ESCURO)


def mesa_banquete():
    """Linha 0 tampo com toalha (ponta, meio, meio, ponta), 1 toalha pendendo (3 comprimentos), 2 pernas."""
    img = folha(4 * T, 3 * T)
    for coluna in range(4):
        _tampo(img, coluna)
    for x in (0, 4 * T - 1):
        bloco(img, x, 0, x, T - 1, CONTORNO)
    for coluna, comprimento in enumerate((6, 9, 7)):
        _toalha(img, coluna, comprimento)
    _perna(img, 0)
    _perna(img, 1)
    return img


def _cadeira(espelhada):
    img = folha(T, 2 * T)
    encosto = 3 if not espelhada else 10
    bloco(img, encosto, 2, encosto + 2, 29, MADEIRA)
    bloco(img, encosto, 2, encosto, 29, CLARO)
    bloco(img, encosto - 1 if not espelhada else encosto, 0, encosto + 3 if not espelhada else encosto + 2, 2, OURO)
    bloco(img, 3, 17, 12, 19, MADEIRA)
    bloco(img, 3, 17, 12, 17, BRILHO)
    bloco(img, 4, 14, 11, 16, TOALHA)
    for x in (4, 11):
        bloco(img, x, 20, x, 30, ESCURO)
    contorna(img, CONTORNO)
    return img


def cadeira():
    return tira([_cadeira(False), _cadeira(True)])


def _bacia(img):
    bloco(img, 4, 32, 43, 39, PEDRA)
    bloco(img, 4, 32, 43, 32, PEDRA_CLARA)
    bloco(img, 4, 39, 43, 39, PEDRA_SOMBRA)
    bloco(img, 8, 33, 39, 34, AGUA)
    bloco(img, 20, 40, 27, 47, PEDRA)
    bloco(img, 20, 40, 21, 47, PEDRA_CLARA)
    bloco(img, 14, 18, 33, 22, PEDRA)
    bloco(img, 14, 18, 33, 18, PEDRA_CLARA)
    bloco(img, 22, 23, 25, 31, PEDRA)
    bloco(img, 22, 23, 22, 31, PEDRA_CLARA)
    bloco(img, 17, 19, 30, 19, AGUA)


def _jato(img, quadro):
    """Jato do meio e as duas bicas caindo da bacia de cima; as gotas descem um passo por quadro."""
    altura = 10 + (quadro % 4)
    bloco(img, 23, 17 - altura, 24, 17, AGUA)
    ponto(img, 23, 17 - altura, ESPUMA)
    for lado in (-1, 1):
        for k in range(4):
            y = 20 + (quadro + k * 4) % 13
            x = 24 + lado * (11 + k // 2)
            ponto(img, x, y, AGUA_CLARA if k % 2 else AGUA)
    for k in range(3):
        gy = 17 - altura + 2 + (quadro * 3 + k * 5) % 8
        ponto(img, 21 + k * 2, gy, AGUA_CLARA)


def _fonte(quadro):
    img = folha(48, 48)
    _bacia(img)
    contorna(img, PEDRA_FUNDO)
    _jato(img, quadro)
    ponto(img, 10 + quadro * 2, 33, ESPUMA)
    return img


def fonte():
    return tira([_fonte(q) for q in range(16)])
