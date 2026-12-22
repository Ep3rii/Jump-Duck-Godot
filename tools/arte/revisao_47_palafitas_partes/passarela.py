"""Passarela de madeira em blocos de 16x16 e a tabua podre que treme e se desfaz."""
from revisao_47_palafitas_partes.tinta import (BRILHO, CLARO, CONTORNO, ESCURO, MADEIRA, MUSGO, MUSGO_CLARO,
                                               PALHA, PALHA_CLARA, bloco, folha, ponto, tira)

T = 16
ESPESSURA = 8  # linhas de tabua; abaixo dela so as travessas
QUADROS = 16
LASCAS = [(0, 0, 5, 3), (6, 0, 10, 4), (11, 0, 15, 3), (0, 4, 4, 8), (5, 5, 11, 8), (12, 4, 15, 8)]
# um pixel a mais por quadro (nunca nas juntas, que ja sao escuras)
RACHADURA = [(8, 2), (6, 2), (9, 3), (5, 3), (10, 4), (4, 4), (11, 4), (3, 3), (12, 3), (2, 4), (13, 2), (6, 4),
             (9, 5), (1, 5), (14, 4)]


def _tabua(img, x, claro, escuro, base):
    bloco(img, x, 0, x + T - 1, 0, CONTORNO)
    bloco(img, x, 1, x + T - 1, 1, claro)
    bloco(img, x, 2, x + T - 1, 5, base)
    bloco(img, x, 6, x + T - 1, 6, escuro)
    bloco(img, x, 7, x + T - 1, 7, CONTORNO)
    for junta in (7, 15):
        bloco(img, x + junta, 1, x + junta, 6, escuro)


def _ponta(img, x, coluna):
    bloco(img, x + coluna, 0, x + coluna, ESPESSURA - 1, CONTORNO)


def _travessa(img, x):
    bloco(img, x + 4, 8, x + 11, 9, ESCURO)
    bloco(img, x + 4, 10, x + 11, 10, CONTORNO)


def passarela():
    """Linha 0 tabuas (esquerda, meio, meio com musgo, direita), 1 palha do telhado, 2 estaca."""
    img = folha(4 * T, 3 * T)
    for i in range(4):
        _tabua(img, i * T, BRILHO, ESCURO, MADEIRA)
        _travessa(img, i * T)
        _palha(img, i * T, T)
    for x in range(34, 45, 3):
        bloco(img, x, 0, x + 1, 1, MUSGO_CLARO)
        ponto(img, x, 2, MUSGO)
    for linha in (0, T):
        _ponta(img, 0, 0) if linha == 0 else bloco(img, 0, T, 0, T + 12, CONTORNO)
        _ponta(img, 3 * T, T - 1) if linha == 0 else bloco(img, 4 * T - 1, T, 4 * T - 1, T + 12, CONTORNO)
    for i in range(2):
        _estaca(img, i * T, 2 * T, i == 1)
    return img


def _palha(img, x, y):
    bloco(img, x, y, x + T - 1, y, CONTORNO)
    bloco(img, x, y + 1, x + T - 1, y + 11, PALHA)
    for coluna in range(T):
        franja = 12 + (coluna * 5 + 2) % 3
        bloco(img, x + coluna, y + 12, x + coluna, y + franja - 1 if franja > 12 else y + 12, CLARO)
        ponto(img, x + coluna, y + franja, CONTORNO)
        if coluna % 4 == 1:
            bloco(img, x + coluna, y + 1, x + coluna, y + 7, PALHA_CLARA)
        if coluna % 4 == 3:
            bloco(img, x + coluna, y + 5, x + coluna, y + 11, CLARO)


def _estaca(img, x, y, com_musgo):
    bloco(img, x + 5, y, x + 10, y + T - 1, CONTORNO)
    bloco(img, x + 6, y, x + 7, y + T - 1, MADEIRA)
    bloco(img, x + 8, y, x + 9, y + T - 1, ESCURO)
    if com_musgo:
        bloco(img, x + 6, y + 4, x + 8, y + 9, MUSGO)
        bloco(img, x + 6, y + 5, x + 6, y + 7, MUSGO_CLARO)


def _podre():
    img = folha(T, T)
    _tabua(img, 0, CLARO, CONTORNO, ESCURO)
    for x, y in ((2, 1), (3, 1), (10, 1), (13, 5), (4, 5)):
        ponto(img, x, y, MUSGO)
    return img


def _rachando(quadro):
    img = _podre()
    for x, y in RACHADURA[:quadro]:
        ponto(img, x, y, CONTORNO)
    return img


def _desfazendo(quadro):
    """Cada lasca se afasta do meio; perto do fim elas somem uma a uma."""
    inteira, img = _podre(), folha(T, T)
    for i, (x0, y0, x1, y1) in enumerate(LASCAS):
        if quadro >= 10 + i:
            continue
        lasca = inteira.crop((x0, y0, x1 + 1, y1 + 1))
        dx = ((i % 3) - 1) * (quadro // 3)
        dy = (quadro * (2 * i + 5)) // 16
        img.alpha_composite(lasca, (max(0, min(T - lasca.width, x0 + dx)), min(T - lasca.height, y0 + dy)))
    if quadro == 15:
        ponto(img, 8, 14, CONTORNO)
    return img


def tabua_podre():
    img = folha(QUADROS * T, 2 * T)
    img.paste(tira([_rachando(q) for q in range(QUADROS)]), (0, 0))
    img.paste(tira([_desfazendo(q) for q in range(QUADROS)]), (0, T))
    return img
