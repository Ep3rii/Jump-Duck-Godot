"""O cadeado grande, preso por correntes nas duas paredes da passagem: a chave gira (0-3), o arco estala (4), as
correntes se soltam e ele cai (5-12) e some em quadriculado no chao (13-15)."""
from itertools import product

from revisao_47_palafitas_partes.tinta import VAZIO, bloco, contorna, folha, ponto
from revisao_60_portao_partes.medidas import (BRONZE, CONTORNO, FERRO, FERRO_CLARO, FERRO_ESCURO, OURO, OURO_CLARO)

LARGURA, ALTURA = 48, 64  # as da passagem
CORPO_X, CORPO_Y = 15, 22  # canto do corpo (18x17) no quadro 0
QUEDA = (0, 1, 3, 6, 10, 15, 20, 24)  # px, quadros 5 a 12
FIM_DA_QUEDA = 12
BURACO_DA_CHAVE = (((8, 5), (9, 5), (8, 6), (9, 6), (8, 7), (9, 7), (8, 8), (9, 8), (8, 9), (9, 9)),
                   ((7, 6), (8, 6), (9, 7), (8, 7), (10, 8), (9, 8), (10, 9), (11, 9)),
                   ((6, 7), (7, 7), (8, 7), (9, 7), (10, 7), (11, 7), (6, 8), (11, 8)),
                   ((11, 5), (10, 6), (9, 6), (9, 7), (8, 7), (8, 8), (7, 8), (6, 9)))


def _corrente(img, x0, x1, y, desce):
    """Elos de frente e de lado, alternados; 'desce' = quanto a ponta solta ja caiu."""
    lado = 1 if x1 > x0 else -1
    for i, x in enumerate(range(x0, x1, 4 * lado)):
        yy = y + round(desce * (i / 5) ** 2)
        if i % 2:
            bloco(img, min(x, x + 3 * lado), yy + 1, max(x, x + 3 * lado), yy + 2, FERRO)
            continue
        bloco(img, min(x, x + 3 * lado), yy, max(x, x + 3 * lado), yy + 3, FERRO_CLARO)
        bloco(img, min(x + lado, x + 2 * lado), yy + 1, max(x + lado, x + 2 * lado), yy + 2, FERRO_ESCURO)


def _corpo(img, y, quadro):
    aberto = quadro >= 4
    sobe = 4 if aberto else 0
    bloco(img, CORPO_X + 3, y - 9 - sobe, CORPO_X + 14, y - 7 - sobe, FERRO_CLARO)
    bloco(img, CORPO_X + 3, y - 9 - sobe, CORPO_X + 5, y, FERRO_CLARO)
    bloco(img, CORPO_X + 12, y - 9 - sobe, CORPO_X + 14, y - (4 if aberto else 0), FERRO)
    bloco(img, CORPO_X, y, CORPO_X + 17, y + 16, OURO)
    bloco(img, CORPO_X, y, CORPO_X + 17, y + 1, OURO_CLARO)
    bloco(img, CORPO_X, y + 15, CORPO_X + 17, y + 16, BRONZE)
    for dx, dy in BURACO_DA_CHAVE[min(quadro, 3)]:
        ponto(img, CORPO_X + dx, y + dy, CONTORNO)


def _some(img, quadro):
    """Quadriculado que rareia nos tres ultimos quadros."""
    resto = quadro - FIM_DA_QUEDA
    for x, y in product(range(img.width), range(img.height)):
        if (x + 2 * y) % 4 < resto:
            img.putpixel((x, y), VAZIO)


def quadro_do_cadeado(quadro):
    img = folha(LARGURA, ALTURA)
    caiu = QUEDA[min(max(quadro - 5, 0), len(QUEDA) - 1)]
    if quadro < FIM_DA_QUEDA:
        solta = max(0, quadro - 4) * 5
        _corrente(img, 1, 16, CORPO_Y - 6, solta)
        _corrente(img, 46, 31, CORPO_Y - 6, solta)
    _corpo(img, CORPO_Y + caiu, quadro)
    contorna(img, CONTORNO)
    if quadro > FIM_DA_QUEDA:
        _some(img, quadro)
    return img
