"""Paredes lavradas: a cantaria do corredor do rei (fase 5) e os paineis da sala do trono (fase 6)."""
import random

from revisao_44_torre_andares_partes.parede_base import (
    LADO, MATIZ_VINHO, PEDRA, PEDRA_LUZ, REJUNTE, GradeQueEmenda)

FIADA = 32
MOLDURA = 6       # altura da moldura no pe de cada fiada
PAINEL = 32


def _poros(g, sorteio, quantos):
    """Marcas de cinzel espalhadas so na pedra lisa, para a area grande nao ficar chapada."""
    for _ in range(quantos):
        x, y = sorteio.randrange(LADO), sorteio.randrange(LADO)
        if all(g.get(x + dx, y + dy) == PEDRA for dx in (-1, 0, 1, 2) for dy in (-1, 0, 1)):
            g.put(x, y, REJUNTE)
            g.put(x + 1, y, REJUNTE)


def _bloco_de_cantaria(g, x0, y0):
    """Pedra grande de 32 px com chanfro: luz em cima e a esquerda."""
    fundo = y0 + FIADA - MOLDURA - 1
    g.rect(x0, y0, x0, fundo, REJUNTE)
    g.rect(x0 + 2, y0 + 1, x0 + 30, y0 + 1, PEDRA_LUZ)
    g.rect(x0 + 2, y0 + 1, x0 + 2, fundo - 1, PEDRA_LUZ)
    g.rect(x0 + 4, fundo - 1, x0 + 30, fundo - 1, REJUNTE)


def _moldura_da_fiada(g, y0):
    g.rect(0, y0, LADO - 1, y0, REJUNTE)
    g.rect(0, y0 + 1, LADO - 1, y0 + 1, PEDRA_LUZ)
    g.rect(0, y0 + 2, LADO - 1, y0 + 3, MATIZ_VINHO)
    g.rect(0, y0 + 4, LADO - 1, y0 + 4, PEDRA)
    g.rect(0, y0 + 5, LADO - 1, y0 + 5, REJUNTE)


def parede_corredor():
    g = GradeQueEmenda()
    for fiada in range(LADO // FIADA):
        y0 = fiada * FIADA
        for coluna in range(LADO // FIADA):
            _bloco_de_cantaria(g, coluna * FIADA + (fiada % 2) * FIADA // 2, y0)
        _moldura_da_fiada(g, y0 + FIADA - MOLDURA)
    _poros(g, random.Random(5), 26)
    return g


def _losango(g, cx, cy, raio, luz, sombra):
    """Fio do losango: metade de cima na luz, metade de baixo na sombra."""
    for d in range(raio + 1):
        for lado in (-1, 1):
            g.put(cx + lado * d, cy + raio - d, sombra)
            g.put(cx + lado * d, cy - raio + d, luz)


def _painel_do_trono(g, x0, y0):
    cx, cy = x0 + PAINEL // 2, y0 + PAINEL // 2
    _losango(g, cx, cy, 12, PEDRA_LUZ, REJUNTE)
    _losango(g, cx, cy, 11, REJUNTE, PEDRA_LUZ)
    _losango(g, cx, cy, 4, REJUNTE, PEDRA_LUZ)
    _losango(g, cx, cy, 1, MATIZ_VINHO, MATIZ_VINHO)
    g.put(cx, cy, MATIZ_VINHO)
    g.rect(x0, y0, x0 + PAINEL - 1, y0, REJUNTE)
    g.rect(x0, y0, x0, y0 + PAINEL - 1, REJUNTE)
    g.rect(x0 + 1, y0 + 1, x0 + PAINEL - 2, y0 + 1, PEDRA_LUZ)
    g.rect(x0 + 1, y0 + 1, x0 + 1, y0 + PAINEL - 2, PEDRA_LUZ)


def parede_trono():
    g = GradeQueEmenda()
    for i in range(4):
        _painel_do_trono(g, (i % 2) * PAINEL, (i // 2) * PAINEL)
    _poros(g, random.Random(6), 24)
    return g
