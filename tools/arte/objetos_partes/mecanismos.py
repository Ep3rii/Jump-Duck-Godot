"""Mecanismos de fase: porta, placa de pressao, pedra que cai e lufada de vento."""
from estilo import Desenho
from objetos_partes.cores import (E_BRANCO, E_CONT, E_FERRO_ESC, E_MAD, E_MAD_L, E_MAD_S, E_OURO,
                                  E_OURO_L, E_PEDRA, E_PEDRA_ESC, E_PEDRA_L, E_PEDRA_S, E_VERM,
                                  E_VERM_L, E_VERM_S)
from objetos_partes.desenho_16 import ponto, x2

PORTA_FECHADURA = 3
PORTA_BATENTE = 4
# linha da faixa de ferro em cada trecho da porta (0 topo, 1 meio, 2 base)
PORTA_Y_FAIXA = {0: 3, 1: 7, 2: 10}


def porta(peca):
    """peca: 0 topo, 1 meio, 2 base, 3 fechadura (so a placa dourada), 4 batente (aberta).
    Em 16x16: tabuas de 4 px (veio claro a esquerda, fresta escura), faixa de ferro de 3 px com
    rebites fora do contorno; contorno #3e2731 nas laterais (topo e base fecham em cima/embaixo)."""
    if peca == PORTA_FECHADURA:
        return _fechadura()
    if peca == PORTA_BATENTE:
        return _batente()
    d = Desenho(16, 16)
    d.rect(0, 0, 16, 16, E_MAD, "p")
    for x in (1, 5, 9, 13):
        d.rect(x, 0, 1, 16, E_MAD_L)
    for x in (4, 8, 12):
        d.rect(x, 0, 1, 16, E_MAD_S)
    y = PORTA_Y_FAIXA[peca]
    d.rect(0, y, 16, 3, E_PEDRA_S)
    d.rect(0, y, 16, 1, E_PEDRA)
    for x in (2, 13):
        ponto(d, x, y + 1, E_FERRO_ESC)
    for yy in range(16):
        ponto(d, 0, yy, E_CONT)
        ponto(d, 15, yy, E_CONT)
    if peca == 0:
        d.rect(0, 0, 16, 1, E_CONT)
    if peca == 2:
        d.rect(0, 15, 16, 1, E_CONT)
    return x2(d.cv)


def _fechadura():
    d = Desenho(16, 16)
    d.rect(4, 3, 7, 10, E_OURO, "f")
    d.contorno({"f": E_MAD_S})
    d.rect(5, 4, 2, 1, E_OURO_L)
    d.rect(6, 6, 3, 2, E_CONT)   # buraco da chave: cabeca 3x2 e fenda de 1 px embaixo
    d.rect(7, 8, 1, 2, E_CONT)
    return x2(d.cv)


def _batente():
    d = Desenho(16, 16)
    d.rect(0, 0, 16, 4, E_MAD, "b")
    d.contorno({"b": E_CONT})
    d.rect(1, 2, 14, 1, E_MAD_S)
    return x2(d.cv)


def placa(apertada):
    d = Desenho(16, 16)
    d.rect(0, 12, 16, 4, E_PEDRA, "base")
    d.contorno({"base": E_PEDRA_ESC})
    d.rect(1, 13, 14, 1, E_PEDRA_L)
    if apertada:
        d.rect(2, 10, 12, 2, E_CONT)
        d.rect(3, 11, 10, 1, E_VERM)
        return x2(d.cv)
    # botao de 3 px de vermelho: brilho a esquerda, sombra embaixo
    d.rect(2, 8, 12, 4, E_CONT)
    d.rect(3, 9, 10, 3, E_VERM)
    d.rect(3, 9, 5, 1, E_VERM_L)
    d.rect(3, 11, 10, 1, E_VERM_S)
    return x2(d.cv)


def pedra_cai(rachada):
    """Bloco de pedra fria (a mesma rampa do castelo); rachadura em diagonal continua que
    cresce no quadro rachado."""
    d = Desenho(16, 16)
    d.rect(0, 0, 16, 15, E_PEDRA, "p")
    d.contorno({"p": E_PEDRA_ESC})
    d.rect(1, 1, 14, 1, E_PEDRA_L)
    d.rect(1, 1, 1, 12, E_PEDRA_L)
    d.rect(1, 13, 14, 1, E_PEDRA_S)
    d.rect(14, 2, 1, 12, E_PEDRA_S)
    ponto(d, 4, 10, E_PEDRA_S)   # pintinha da pedra, longe da rachadura
    racha = [(9, 4), (8, 5), (7, 6)]
    if rachada:
        racha = [(10, 3), (9, 4), (8, 5), (7, 6), (6, 7), (5, 8), (8, 7), (9, 8)]
    for x, y in racha:
        ponto(d, x, y, E_FERRO_ESC)
    return x2(d.cv)


def vento(vertical):
    if vertical:  # seta para cima (^) com rastro que some embaixo (nao parece chuva)
        d = Desenho(12, 12)
        ponto(d, 5, 1, E_BRANCO)        # ponta em triangulo
        d.rect(4, 2, 3, 1, E_BRANCO)
        d.rect(3, 3, 5, 1, E_BRANCO)
        d.rect(5, 4, 1, 4, E_BRANCO)    # haste
        ponto(d, 5, 9, E_PEDRA_L)
        ponto(d, 5, 11, E_PEDRA)
        return x2(d.cv)
    # horizontal: o mesmo desenho deitado, ponta ">" para a DIREITA e rastro que some a esquerda
    # (o jogo espelha o quadro para o vento que vai para a esquerda)
    d = Desenho(12, 12)
    ponto(d, 10, 5, E_BRANCO)       # ponta em triangulo
    d.rect(9, 4, 1, 3, E_BRANCO)
    d.rect(8, 3, 1, 5, E_BRANCO)
    d.rect(4, 5, 4, 1, E_BRANCO)    # haste
    ponto(d, 2, 5, E_PEDRA_L)
    ponto(d, 0, 5, E_PEDRA)
    return x2(d.cv)
