"""Placas de madeira: dica e seta de saida.

Faixa de luz #d77643 em cima, corpo #b86f50, sombra #733e39 embaixo, contorno #3e2731 de 1 px,
detalhe de 1 px e poste com 1 px claro e 1 px escuro."""
from estilo import Desenho
from objetos_partes.cores import E_CONT, E_MAD, E_MAD_L, E_MAD_S
from objetos_partes.desenho_16 import ponto, x2


def dica():
    d = Desenho(16, 20)
    d.rect(1, 1, 14, 9, E_MAD, "tabua")
    d.contorno({"tabua": E_CONT})
    d.rect(2, 2, 12, 1, E_MAD_L)
    d.rect(2, 8, 12, 1, E_MAD_S)
    # duas linhas de "texto" de 1 px, separadas por 1 px de madeira (com espaco entre palavras)
    d.rect(3, 4, 3, 1, E_CONT)
    d.rect(7, 4, 5, 1, E_CONT)
    d.rect(3, 6, 4, 1, E_CONT)
    d.rect(8, 6, 2, 1, E_CONT)
    d.rect(7, 10, 1, 10, E_MAD)
    d.rect(8, 10, 1, 10, E_CONT)
    return x2(d.cv)


def seta():
    d = Desenho(20, 24)
    # tabua de 9 linhas (contorno 3 e 11) simetrica em volta da linha 7, onde fica a haste
    d.rect(1, 3, 13, 9, E_MAD, "tabua")
    for c, (y0, y1) in enumerate(((3, 12), (4, 11), (5, 10), (6, 9), (7, 8))):  # ponta da placa
        d.rect(14 + c, y0, 1, y1 - y0, E_MAD, "tabua")
    d.contorno({"tabua": E_CONT})
    d.rect(2, 4, 13, 1, E_MAD_L)
    d.rect(2, 10, 13, 1, E_MAD_S)
    d.rect(3, 7, 9, 1, E_CONT)      # seta de 1 px: haste e ponta em ">", simetrica
    for x, y in ((9, 5), (10, 6), (10, 8), (9, 9)):
        ponto(d, x, y, E_CONT)
    d.rect(9, 12, 1, 12, E_MAD)
    d.rect(10, 12, 1, 12, E_CONT)
    return x2(d.cv)
