"""Lampiao pendurado num poste torto e a nuvem de vaga-lumes que marca onde ha ar (16 quadros)."""
import math

from revisao_47_palafitas_partes.tinta import (BRASA, CONTORNO, ESCURO, FERRO, FERRO_ESCURO, LUZ, LUZ_CLARA, MADEIRA,
                                               bloco, folha, ponto, tira)

QUADROS = 16
# (centro x, centro y, raio x, raio y, volta em que comeca)
VOOS = [(8, 8, 5, 4, 0), (22, 6, 6, 4, 5), (15, 15, 9, 5, 9), (26, 17, 4, 5, 2), (6, 18, 4, 4, 12), (17, 5, 3, 3, 7)]


def _lampiao(q):
    img = folha(16, 32)
    bloco(img, 2, 3, 5, 31, CONTORNO)
    bloco(img, 3, 4, 3, 31, MADEIRA)
    bloco(img, 4, 4, 4, 31, ESCURO)
    bloco(img, 3, 2, 12, 4, CONTORNO)
    bloco(img, 4, 3, 11, 3, MADEIRA)
    balanco = round(math.sin(q / QUADROS * math.tau))
    x = 7 + balanco
    ponto(img, 10, 5, CONTORNO)
    bloco(img, x, 6, x + 6, 16, CONTORNO)
    bloco(img, x + 1, 7, x + 5, 8, FERRO)
    bloco(img, x + 1, 9, x + 5, 14, BRASA)
    bloco(img, x + 1, 15, x + 5, 15, FERRO_ESCURO)
    altura = 2 + (q * 5) % 4
    bloco(img, x + 2, 14 - altura, x + 4, 14, LUZ)
    ponto(img, x + 2 + q % 3, 14 - altura, LUZ_CLARA)
    bloco(img, x + 3, 12, x + 3, 14, LUZ_CLARA)
    return img


def lampiao():
    return tira([_lampiao(q) for q in range(QUADROS)])


def _vagalumes(q):
    img = folha(32, 24)
    for i, (cx, cy, rx, ry, atraso) in enumerate(VOOS):
        volta = (q + atraso) / QUADROS * math.tau
        x, y = round(cx + math.cos(volta) * rx), round(cy + math.sin(volta * (1 + i % 2)) * ry)
        aceso = (q + i * 3) % 8 < 5
        ponto(img, x, y, LUZ_CLARA if aceso else ESCURO)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if aceso else ():
            ponto(img, x + dx, y + dy, LUZ)
    return img


def vagalumes():
    return tira([_vagalumes(q) for q in range(QUADROS)])
