"""Olho do jacare gigante nas poses do lote 5 (normal, fechado, X do nocaute, tonto) e o olho
roxo do dano 3+."""
from chefes_partes.jacare_cores import OLHO, OLHO_ROXO, OLHO_ROXO_L, PUPILA
from revisao_05_chefes_partes.cores import JV, JV_ESC

GIRO_DA_PUPILA = ((0, 0), (1, 0), (1, 1), (0, 1))
OLHO_X_FUNDO = ((-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1))
OLHO_X_RISCO = ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1))


def _sobrancelha(cv, ox, ey):
    cv.set(ox, ey - 1, JV_ESC)
    cv.set(ox + 1, ey - 1, JV_ESC)


def olho_jac(cv, ox, ey, tipo, giro=0):
    """Olho do jacare na posicao (ox, ey) = canto de cima do olho 2x2."""
    if tipo == "normal":
        for y in (ey, ey + 1):
            cv.set(ox, y, OLHO)
            cv.set(ox + 1, y, PUPILA)
        _sobrancelha(cv, ox, ey)
    elif tipo == "fechado":  # palpebra: linha escura no meio do olho
        for x in (ox, ox + 1):
            cv.set(x, ey, JV)
            cv.set(x, ey + 1, JV_ESC)
        cv.set(ox - 1, ey + 1, JV_ESC)
    elif tipo == "x":  # X de 3x3 (nocaute), inteiro dentro do cranio
        for dx, dy in OLHO_X_FUNDO:
            cv.set(ox + dx, ey + 2 + dy, JV)
        for dx, dy in OLHO_X_RISCO:
            cv.set(ox + dx, ey + 2 + dy, PUPILA)
    elif tipo == "tonto":  # iris inteira e a pupila de 1 px dando a volta
        for y in (ey, ey + 1):
            cv.set(ox, y, OLHO)
            cv.set(ox + 1, y, OLHO)
        dx, dy = GIRO_DA_PUPILA[giro % 4]
        cv.set(ox + dx, ey + dy, PUPILA)
        _sobrancelha(cv, ox, ey)


def olho_roxo(cv, ox, ey):
    """Anel de 1 px em volta do olho (sem cobrir a sobrancelha), so onde ha desenho."""
    for x, y, c in ((ox - 1, ey, OLHO_ROXO), (ox - 1, ey + 1, OLHO_ROXO),
                    (ox + 2, ey, OLHO_ROXO), (ox + 2, ey + 1, OLHO_ROXO),
                    (ox - 1, ey + 2, OLHO_ROXO), (ox + 2, ey + 2, OLHO_ROXO),
                    (ox, ey + 2, OLHO_ROXO_L), (ox + 1, ey + 2, OLHO_ROXO_L)):
        if cv.px[y][x] is not None:
            cv.set(x, y, c)
