"""Moldura de pedra do portao: aduelas em leque no arco, pedra-chave com o rubi do Rei, ombreiras
e cantos em blocos, com luz embaixo/direita do rejunte e sombra acima/esquerda dele."""
import math
from itertools import product

from revisao_30_portao_partes.cores import P_LUZ, P_SOMBRA, PEDRA, REJ, RUBI, RUBI_LUZ, RUBI_SOMBRA
from revisao_30_portao_partes.medidas import CX, CY, H, RI, VAO, VAO_X0, VAO_X1, W

ANGULOS_DAS_ADUELAS = (14, 34, 54, 74, 106, 126, 146, 166)  # cortes a cada 20 graus
ESPESSURA_DO_ARCO = 6.2
RUBI_PTS = ((23, 2), (24, 2), (22, 3), (23, 3), (24, 3), (25, 3), (23, 4), (24, 4))


def _rejunte_do_arco(x, y, d):
    """Aduelas: cortes radiais (a pedra-chave, no meio, fica inteira) e a beira de fora."""
    ang = math.degrees(math.atan2(CY - (y + 0.5), x + 0.5 - CX))  # 0 direita, 90 em cima
    if any(abs(ang - a) * math.pi / 180.0 * d < 0.62 and d > RI + 0.5 for a in ANGULOS_DAS_ADUELAS):
        return True
    return abs(d - (RI + ESPESSURA_DO_ARCO)) < 0.5


def rejunte(x, y):
    """Linhas de rejunte da moldura: aduelas em leque no arco, blocos alternados nas
    ombreiras e nos cantos de cima."""
    if (x, y) in VAO:
        return False
    d = math.hypot(x + 0.5 - CX, y + 0.5 - CY)
    if y + 0.5 < CY and d <= RI + ESPESSURA_DO_ARCO:
        return _rejunte_do_arco(x, y, d)
    if x in (VAO_X0 - 1, VAO_X1 + 1):
        return False  # contorno de dentro (pintado depois)
    # ombreiras e cantos: fiadas de 7 px, juntas verticais alternadas
    if y % 7 == 0:
        return True
    lado_esq = x < CX
    fiada = y // 7
    if y + 0.5 < CY and d > RI + ESPESSURA_DO_ARCO:
        junta = 7 if fiada % 2 else 13           # cantos de cima (enjuntas)
    else:
        junta = 3 if fiada % 2 else -9           # ombreiras: bloco longo e bloco curto
    return x == (junta if lado_esq else W - 1 - junta)


def _luz_e_sombra(px):
    """Claro embaixo/direita do rejunte, escuro acima/esquerda dele."""
    for (x, y), cor in list(px.items()):
        if cor != PEDRA:
            continue
        cima, esq = px.get((x, y - 1)), px.get((x - 1, y))
        baixo, dir_ = px.get((x, y + 1)), px.get((x + 1, y))
        if cima == REJ or esq == REJ or y == 1 or x == 1:
            px[(x, y)] = P_LUZ
        elif baixo == REJ or dir_ == REJ or (x + 1, y) in VAO or (x, y + 1) in VAO:
            px[(x, y)] = P_SOMBRA


def moldura():
    px = {}
    for y, x in product(range(H), range(W)):
        if (x, y) not in VAO:
            px[(x, y)] = REJ if rejunte(x, y) else PEDRA
    _luz_e_sombra(px)
    # pedra-chave: mais clara, com o rubi do Rei
    for y, x in product(range(0, 8), range(20, 28)):
        if (x, y) in px and px[(x, y)] != REJ:
            px[(x, y)] = P_LUZ if (x <= 21 or y <= 1) else PEDRA
    for q in RUBI_PTS:
        px[q] = RUBI
    px[(23, 2)] = RUBI_LUZ
    px[(24, 4)] = RUBI_SOMBRA
    return px


MOLDURA = moldura()
