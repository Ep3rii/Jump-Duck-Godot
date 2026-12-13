"""Escudo de parede com duas espadas cruzadas atras (3 brasoes: gaviao, cruz, faixa)."""
import math

from revisao_34_torre_decor_partes.cores import (
    AZUL, AZUL_ESC, CONT_P, CREME, FER, FER_BRILHO, FER_LUZ, MAD, MAD_LUZ, OURO, OURO_ESC, VERDE,
    VERDE_ESC, VERM, VERM_ESC)
from revisao_34_torre_decor_partes.grade import G

ESC_W = 28
ESC_CX = 14
CORES_BRASAO = {0: (VERM, VERM_ESC, OURO), 1: (AZUL_ESC, AZUL, CREME), 2: (VERDE, VERDE_ESC, OURO)}
GAVIAO_ESCUDO = ["...o.o...", "...ooo...", "o...o...o", "ooooooooo", ".ooooooo.", "...ooo...",
                 "..oo.oo.."]


def _espada(g, sinal):
    """Espada atras do escudo: ponta em cima, cabo e guarda embaixo."""
    x0 = 3 if sinal == 1 else ESC_W - 4
    for k in range(19):
        x, y = x0 + sinal * k, 2 + k
        g.put(x, y, FER_BRILHO)
        g.put(x + sinal, y, FER)
    gx, gy = x0 + sinal * 19, 21                  # guarda de ouro atravessada
    for d in (-2, -1, 0, 1, 2):
        g.put(gx + d * sinal, gy - d * sinal * 0 - d, OURO if d < 1 else OURO_ESC)
    for k in range(1, 4):                         # cabo de couro e o pomo
        g.put(gx + sinal * k, gy + k, MAD_LUZ if k % 2 else MAD)
    g.put(gx + sinal * 4, gy + 4, OURO)


def _spans_escudo():
    """Forma de ferro de passar: linha y -> (x0, x1)."""
    spans = {}
    for y in range(5, 23):
        hw = 6 if y < 14 else int(round(6.4 * math.cos((y - 14) / 9.0 * math.pi / 2)))
        if hw >= 1 or y < 22:
            spans[y] = (ESC_CX - hw - 1, ESC_CX + hw)
    return spans


def _cor_campo(var, cores, x, y):
    u, v = x - (ESC_CX - 0.5), y - 5
    cor = cores[0]
    if var == 1:                              # cruz clara num campo azul
        if abs(u) < 1.1 or 5 <= v <= 6:
            cor = cores[2]
    elif var == 2:                            # faixa diagonal de ouro, metade escura
        if abs(u - (v - 7) * 0.8) < 1.3:
            cor = cores[2]
        elif u - (v - 7) * 0.8 > 0:
            cor = cores[1]
    if var != 2 and x >= ESC_CX + 4 and cor == cores[0]:
        cor = cores[1]                        # lado da sombra
    return cor


def _linha_escudo(g, var, y, xa, xb, baixo):
    cores = CORES_BRASAO[var]
    for x in range(xa, xb + 1):
        aro = x in (xa, xb) or y == 5 or baixo is None or not (baixo[0] < x < baixo[1])
        if aro:                               # aro de ferro
            g.put(x, y, FER_LUZ if x < ESC_CX else FER)
            continue
        g.put(x, y, _cor_campo(var, cores, x, y))


def escudo(var):
    g = G(ESC_W, ESC_W)
    for sinal in (1, -1):
        _espada(g, sinal)
    spans = _spans_escudo()
    for y, (xa, xb) in spans.items():
        _linha_escudo(g, var, y, xa, xb, spans.get(y + 1))
    if var == 0:                                      # gaviao de ouro do Rei
        g.mapa(ESC_CX - 4, 8, GAVIAO_ESCUDO, {"o": OURO})
    g.put(ESC_CX - 1, 5, FER_BRILHO)
    g.put(ESC_CX, 5, FER_BRILHO)
    return g.contorna(CONT_P)
