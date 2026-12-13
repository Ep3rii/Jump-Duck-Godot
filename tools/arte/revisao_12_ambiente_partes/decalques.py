"""Decalques de chao que balancam: tufo de grama, florzinha e musgo pendurado."""
import math

from revisao_12_ambiente_partes.cores import (AMAR, AMAR_L, BRANCO, CINZA_L, CONT_F, LARANJA,
                                              ROSA, ROSA_E, ROSA_L, VERDE, VERDE_E, VERDE_L)
from revisao_12_ambiente_partes.grade import N, TAU, contorno, degrau, put, vazio

# ================================================================== tufo
# Cada folhinha e uma linha reta da raiz (presa no chao) ate a ponta; so o pixel da PONTA anda,
# 1 px para cada lado, num laco esquerda, centro, direita, centro (TUFO_VENTO). A silhueta e a massa
# sao as mesmas nos 16 quadros. As folhinhas da beirada (raiz na coluna 2 ou 5) so balancam para
# dentro, para o contorno nunca encostar nas colunas 0 e 7 (repetido em fila no chao, uma celula nao
# emenda na outra). O atraso de cada folhinha (vento passando em onda) da os 16 desenhos distintos.
#   (x da raiz, altura, cor, atraso em quadros)
TUFO_VENTO = [0, 0, -1, -1, -1, -1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0]
# desenhadas na ordem da lista (as de tras, escuras, primeiro; as curtas claras na frente)
TUFO_ALTO = [(2, 3, VERDE_E, 0), (5, 4, VERDE_E, 0), (4, 6, VERDE, 1), (3, 5, VERDE, 2),
             (3, 2, VERDE_L, 3), (4, 3, VERDE_L, 4)]
TUFO_BAIXO = [(2, 2, VERDE_E, 0), (5, 2, VERDE_E, 0), (3, 4, VERDE, 1), (4, 3, VERDE, 2),
              (3, 2, VERDE_L, 3), (4, 2, VERDE_L, 4)]


def ponta_tufo(x0, w):
    if x0 <= 2:
        return x0 + max(0, w)
    if x0 >= 5:
        return x0 + min(0, w)
    return x0 + w


def tufo(f, alto):
    g = vazio()
    laminas = TUFO_ALTO if alto else TUFO_BAIXO
    # as de tras (escuras) primeiro, a clara da frente por cima
    for (x0, h, cor, atraso) in laminas:
        xp = ponta_tufo(x0, TUFO_VENTO[(f - atraso) % N])
        for k in range(h - 1):
            put(g, x0, 7 - k, cor)
        put(g, xp, 7 - (h - 1), VERDE_L if (h >= 4 and cor != VERDE_L) else
            (AMAR_L if h >= 4 else cor))     # ponta clara nas folhas altas (luz de cima)
    contorno(g, CONT_F, sem_baixo=True)
    return g


# ================================================================== florzinha
FLORES = {  # petala clara, petala sombra, miolo
    "branca": (BRANCO, CINZA_L, AMAR),
    "amarela": (AMAR_L, AMAR, LARANJA),
    "rosa": (ROSA_L, ROSA, AMAR),
    "roxa": (ROSA, ROSA_E, AMAR_L),
}
# balanco da flor por quadro (pendulo de 1 px): cabeca hx, meio do caule mx, cabeca baixa hy no
# pico, folhinha (0 baixa, 1 reta, 2 alta) e inclinacao das petalas (-1, 0, 1).
FLOR_QUADROS = [(0, 0, 0, 1, 0), (0, 0, 0, 2, 1), (1, 0, 0, 2, 1), (1, 0, 0, 1, 1),
                (1, 1, 0, 1, 1), (1, 1, 1, 0, 1), (1, 1, 0, 0, 0), (1, 0, 0, 0, 0),
                (0, 0, 0, 0, -1), (0, 0, 0, 1, -1), (-1, 0, 0, 1, -1), (-1, 0, 0, 2, -1),
                (-1, -1, 0, 2, -1), (-1, -1, 1, 2, 0), (-1, -1, 0, 1, 0), (-1, 0, 0, 1, 0)]
# folhinha presa no caule (lado direito), por posicao: pixel escuro e pixel claro da ponta
FLOR_FOLHINHA = {2: ((5, 6), (6, 5)), 1: ((5, 6), (6, 6)), 0: ((5, 7), (6, 7))}


def florzinha(f, nome):
    clara, sombra, miolo = FLORES[nome]
    hx, mx, hy, folha_p, tilt = FLOR_QUADROS[f]
    g = vazio()
    cy = 3 + hy
    put(g, 4, 7, VERDE)
    put(g, 4, 6, VERDE)
    put(g, 4 + mx, 5, VERDE)
    escura, ponta = FLOR_FOLHINHA[folha_p]
    put(g, escura[0], escura[1], VERDE)
    put(g, ponta[0], ponta[1], VERDE_L)
    x = 4 + hx
    petalas = [(x, cy - 1, clara), (x - 1, cy + (1 if tilt < 0 else 0), clara),
               (x + 1, cy + (1 if tilt > 0 else 0), sombra), (x, cy + 1, sombra)]
    for (px, py, cor) in petalas:
        put(g, px, py, cor)
    put(g, x, cy, miolo)
    contorno(g, CONT_F, sem_baixo=True)
    return g


# ================================================================== musgo pendurado
# fios (x, comprimento, cor, fase) pendurados do tufo preso no teto
MUSGO_LONGO = [(2, 4, VERDE_E, 0.0), (3, 7, VERDE, 0.13), (5, 6, VERDE_E, 0.26), (6, 3, VERDE, 0.39)]
MUSGO_CURTO = [(2, 3, VERDE, 0.0), (4, 5, VERDE_E, 0.11), (5, 3, VERDE, 0.3)]


def _fio_de_musgo(g, t, x0, n, cor, fase):
    s = math.sin(TAU * (t - fase)) * (1.0 if n > 3 else 0.75)
    for k in range(1, n):
        frac = k / (n - 1)
        dx = degrau(s, 0.3) if frac >= 0.99 else (degrau(s, 0.85) if frac > 0.55 else 0)
        put(g, x0 + dx, 1 + k, cor)
    # gota de luz na ponta do fio maior
    if n >= 5:
        put(g, x0 + degrau(s, 0.3), n, VERDE_L)


def musgo_pendurado(f, longo):
    t = f / N
    g = vazio()
    # tufo preso no teto (linhas 0-1)
    for x in range(1, 7):
        put(g, x, 0, VERDE_E if x in (1, 6) else VERDE)
    for x in range(2, 6):
        put(g, x, 1, VERDE_E)
    put(g, 3, 0, VERDE_L)
    fios = MUSGO_LONGO if longo else MUSGO_CURTO
    for (x0, n, cor, fase) in fios:
        _fio_de_musgo(g, t, x0, n, cor, fase)
    contorno(g, CONT_F, sem_cima=True)
    return g
