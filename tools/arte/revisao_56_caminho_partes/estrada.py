"""Carroca abandonada (estrada) e as pecas da ponte de cordas do Caminho."""
import math

from revisao_47_palafitas_partes.tinta import bloco, contorna, folha, ponto, tira

ESCURO, MADEIRA, CLARO, BRILHO = "733e39", "b86f50", "c28569", "e4a672"
FERRO, PALHA, PALHA_CLARA = "5a6988", "feae34", "fee761"
CORDA, CORDA_ESCURA = "ead4aa", "c28569"
QUADROS = 16
RAIO_DA_RODA = 9
DISCO_DA_RODA = [(x, y) for y in range(-RAIO_DA_RODA, RAIO_DA_RODA + 1) for x in range(-RAIO_DA_RODA, RAIO_DA_RODA + 1)
                 if math.hypot(x, y) <= RAIO_DA_RODA + 0.3]


def _roda(img, cx, cy, quadro):
    """Uma volta inteira em 16 quadros: um raio mais claro mostra o giro."""
    for x, y in DISCO_DA_RODA:
        ponto(img, cx + x, cy + y, FERRO if math.hypot(x, y) > RAIO_DA_RODA - 0.8 else ESCURO)
    for raio in range(4):
        angulo = (quadro / QUADROS + raio / 4) * math.tau
        for d in range(1, RAIO_DA_RODA - 1):
            ponto(img, cx + round(math.cos(angulo) * d), cy + round(math.sin(angulo) * d), BRILHO if raio == 0 else MADEIRA)
    bloco(img, cx - 1, cy - 1, cx + 1, cy + 1, CLARO)


def carroca():
    """50x33: a linha 1 e o tampo em que o pato pisa; as rodas encostam na ultima linha."""
    quadros = []
    for q in range(QUADROS):
        img = folha(50, 33)
        bloco(img, 1, 1, 48, 2, BRILHO)
        for i, y in enumerate((3, 7, 11)):
            bloco(img, 2, y, 47, y + 2, (CLARO, MADEIRA, MADEIRA)[i])
            bloco(img, 2, y + 3, 47, y + 3, ESCURO)
        for x in (2, 16, 31, 46):
            bloco(img, x, 3, x + 1, 14, ESCURO)
        for x in (6, 13, 22, 27, 38, 43):  # palha saindo pelas frestas
            bloco(img, x, 6, x + 2, 6, PALHA)
            ponto(img, x + 1, 7, PALHA_CLARA)
        for cx in (11, 38):
            _roda(img, cx, 22, q)
        quadros.append(contorna(img))
    return tira(quadros)


def _ponta_solta(img, x, comprimento, fase):
    for d in range(comprimento):
        desvio = round(math.sin(fase * math.tau) * d * 0.4)
        ponto(img, x + desvio, 13 + d, CORDA if d % 2 else CORDA_ESCURA)


def balanco_ponte():
    """48x24 como o lustre: o tampo fica na linha 8. As pontas de corda balancam embaixo."""
    quadros = []
    for q in range(QUADROS):
        img = folha(48, 24)
        bloco(img, 1, 8, 46, 9, BRILHO)
        bloco(img, 1, 10, 46, 12, MADEIRA)
        for x in range(8, 46, 8):
            bloco(img, x, 9, x, 12, ESCURO)
        for x in (2, 43):
            bloco(img, x, 5, x + 2, 13, CORDA)
            bloco(img, x, 9, x + 2, 9, CORDA_ESCURA)
        for x, comprimento, atraso in ((6, 7, 0), (24, 5, 5), (40, 8, 9)):
            _ponta_solta(img, x, comprimento, (q + atraso) / QUADROS)
        quadros.append(contorna(img))
    return tira(quadros)


def corda_elo():
    """Dois pedacos de corda de 4x4, torcidos para cada lado."""
    pedacos = []
    for lado in (0, 1):
        img = folha(4, 4)
        for y in range(4):
            bloco(img, 1, y, 2, y, CORDA if (y + lado) % 2 else CORDA_ESCURA)
        pedacos.append(img)
    return tira(pedacos)


def cabo_ponte():
    """Tres pecas de 16x16: a ponta do poste, o meio dele e o cabo esticado (linha 0 a 3)."""
    ponta, meio, cabo = folha(16, 16), folha(16, 16), folha(16, 16)
    for img, topo in ((ponta, 1), (meio, 0)):
        bloco(img, 4, topo, 11, 15, MADEIRA)
        bloco(img, 4, topo, 5, 15, CLARO)
        bloco(img, 10, topo, 11, 15, ESCURO)
        for x in (3, 12):
            bloco(img, x, topo, x, 15, "3e2731")
    bloco(ponta, 3, 0, 12, 0, "3e2731")
    bloco(ponta, 3, 5, 12, 8, CORDA)
    bloco(ponta, 3, 7, 12, 7, CORDA_ESCURA)
    bloco(meio, 7, 4, 7, 9, ESCURO)
    for x in range(16):
        ponto(cabo, x, 0, "3e2731")
        ponto(cabo, x, 1, CORDA if x % 4 < 2 else CORDA_ESCURA)
        ponto(cabo, x, 2, CORDA_ESCURA if x % 4 < 2 else CORDA)
        ponto(cabo, x, 3, "3e2731")
    return tira([ponta, meio, cabo])
