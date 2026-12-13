"""Armadura de pe num pedestal, com tabardo do Rei e alabarda; pluma e flamula balancam."""
import math

from revisao_34_torre_decor_partes.cores import (
    CONT_P, FER, FER_BRILHO, FER_ESC, FER_LUZ, FER_PRETO, MAD, MAD_ESC, MAD_LUZ, N, NOITE, OURO,
    OURO_ESC, TAU, VERM, VERM_ESC, VERM_LUZ)
from revisao_34_torre_decor_partes.grade import G, rampa

ARM_W, ARM_H, ARM_CX = 30, 46, 12
METAL = (FER_BRILHO, FER_LUZ, FER, FER_ESC)
PLUMA = [(12, 5), (12, 4), (11, 3), (11, 2), (10, 1), (9, 1), (8, 2), (7, 3), (7, 4), (6, 5)]


def _pedestal_e_alabarda(g):
    g.rect(3, 41, 21, 41, MAD_LUZ)                # pedestal de madeira
    g.rect(4, 42, 20, 44, MAD)
    g.rect(4, 44, 20, 44, MAD_ESC)
    g.put(4, 42, MAD_LUZ)
    # alabarda (atras do braco direito): haste, lamina, ponta e esporao
    for y in range(3, 41):
        g.put(23, y, MAD_LUZ if y % 5 else MAD)
    g.mapa(19, 1, ["....a.", "....b.", "..abbc", ".abbcd", "abbbcd", "abbbcd", ".abbc.",
                   "..bc..", "...d.."], {"a": FER_BRILHO, "b": FER_LUZ, "c": FER, "d": FER_ESC})
    g.put(24, 6, FER)
    g.put(25, 6, FER_ESC)


def _flamula(g, f, p):
    """Flamula presa na haste, abaixo da lamina: onda que corre ate a ponta (bifurcada)."""
    for i in range(6):
        u = i / 5.0
        dy = int(round(1.6 * u * math.sin(p - i * 0.95)))
        alto = 3 if i < 4 else 2
        # o rabo bifurcado abre e fecha
        ks = [k for k in range(alto) if not (i == 5 and k == 1 - (f // 4) % 2)]
        for k in ks:
            g.put(24 + i, 11 + dy + k, VERM if k == 0 else VERM_ESC)


def _pernas_e_saiote(g):
    for xa, xb in ((7, 10), (14, 17)):            # pernas e escarpes
        rampa(g, {y: (xa, xb) for y in range(28, 39)}, METAL)
        rampa(g, {31: (xa - 1, xb + 1) if xa == 7 else (xa, xb + 1)}, METAL)  # joelheira
        g.put(xa + 1, 31, FER_BRILHO)
        rampa(g, {39: (xa - 1, xb), 40: (xa - 1, xb + 1)}, (FER_LUZ, FER, FER_ESC))
    rampa(g, {24: (7, 17), 25: (7, 17), 26: (6, 18), 27: (6, 18)}, METAL)   # saiote de placas
    for x in range(6, 19):
        if g.get(x, 25) is not None:
            g.put(x, 25, FER_ESC)


def _peito_e_tabardo(g):
    rampa(g, {15: (8, 16), 16: (7, 17), 17: (7, 17), 18: (7, 17), 19: (7, 17), 20: (7, 17),
              21: (7, 17), 22: (8, 16), 23: (8, 16)}, METAL)
    # tabardo do Rei no meio do peito, com o gaviao de ouro
    for y in range(17, 28):
        g.put(11, y, VERM)
        g.put(12, y, VERM)
        g.put(13, y, VERM_ESC)
    g.put(12, 20, OURO)
    g.put(11, 21, OURO)
    g.put(13, 21, OURO_ESC)
    g.put(12, 21, OURO)
    g.put(12, 22, OURO_ESC)
    g.put(11, 27, VERM_ESC)
    g.put(13, 27, VERM_ESC)


def _bracos_e_ombreiras(g):
    # bracos e manoplas (a direita segura a haste)
    rampa(g, {y: (4, 6) for y in range(18, 26)}, (FER_LUZ, FER, FER_ESC))
    rampa(g, {y: (18, 20) for y in range(18, 26)}, (FER_LUZ, FER, FER_ESC))
    rampa(g, {26: (4, 6), 27: (4, 6)}, (FER, FER_ESC, FER_PRETO))
    rampa(g, {26: (18, 22), 27: (18, 22)}, (FER, FER, FER_ESC))
    g.put(23, 26, FER_ESC)
    g.put(23, 27, FER_PRETO)
    # ombreiras por cima
    rampa(g, {15: (5, 9), 16: (4, 9), 17: (4, 8)}, METAL)
    rampa(g, {15: (15, 19), 16: (15, 20), 17: (16, 20)}, METAL)
    g.put(5, 15, FER_BRILHO)


def _elmo(g):
    """Gorjal e elmo com a viseira."""
    rampa(g, {14: (10, 14)}, (FER, FER_ESC, FER_PRETO))
    rampa(g, {7: (10, 14), 8: (9, 15), 9: (9, 15), 10: (9, 15), 11: (9, 15), 12: (9, 15),
              13: (10, 14)}, METAL)
    for x in range(10, 15):
        g.put(x, 10, NOITE)
    g.put(11, 12, FER_PRETO)
    g.put(13, 12, FER_PRETO)
    g.put(12, 6, OURO)                            # bocal da pluma


def _pluma(g, p):
    """Pluma vermelha: sobe do bocal e cai para tras (esquerda); a ponta balanca mais que o meio."""
    for k, (x, y) in enumerate(PLUMA):
        u = k / 9.0
        dx = int(round(1.6 * u * u * math.sin(p + 0.4) + 0.7 * u * math.sin(2 * p - 1.1)))
        dy = int(round(0.9 * u * u * math.sin(p - 1.2))) if k > 5 else 0
        cor = VERM_LUZ if k < 3 else (VERM if k < 7 else VERM_ESC)
        g.put(x + dx, y + dy, cor)
        if 1 <= k <= 7:
            g.put(x + dx, y + dy + 1, VERM if k < 5 else VERM_ESC)


def armadura(f):
    g = G(ARM_W, ARM_H)
    p = TAU * f / N
    _pedestal_e_alabarda(g)
    _flamula(g, f, p)
    _pernas_e_saiote(g)
    _peito_e_tabardo(g)
    _bracos_e_ombreiras(g)
    _elmo(g)
    _pluma(g, p)
    return g.contorna(CONT_P)
