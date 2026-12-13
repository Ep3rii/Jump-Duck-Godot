"""Acabamento do jacare depois do contorno: mandibula aberta, luz das costas, olho (pisca e X
da derrota) e dentes."""
from revisao_02_inimigos_partes.cores import AMARELO, BRANCO, CREME, J_COR, J_ESC, J_LUZ, PRETO

LINHAS = 14  # altura do quadro do jacare


def sobe(x, nivel):
    """Quantos px a maxila subiu na coluna x (mais na ponta; a ponta tem 2 px iguais)."""
    return int(round(nivel * (min(x, 29) - 21) / 8.0)) if x > 21 else 0


def mandibula_aberta(cv, nivel):
    for x in range(20, 31):
        if not sobe(x, nivel):
            continue
        cv.px[7][x] = J_ESC
        if x < 30:
            cv.px[8][x] = CREME


def _primeiro_contorno(cv, x):
    for y in range(1, LINHAS - 1):
        if cv.px[y][x] == J_ESC and cv.part[y][x] in ("corpo", "maxila"):
            return y
    return None


def luz_das_costas(cv):
    for x in range(1, 30):
        y = _primeiro_contorno(cv, x)
        if y is None:
            continue
        if cv.px[y + 1][x] == J_COR and cv.px[y - 1][x] is None:
            cv.px[y + 1][x] = J_LUZ


def _olho_em_x(cv, ex, ey):
    for (a, b) in ((1, 1), (3, 1), (2, 2), (1, 3), (3, 3)):
        cv.px[ey + b - 1 + 1][ex + a] = PRETO if (a + b) % 2 == 0 else cv.px[ey + b][ex + a]
    cv.px[ey + 1][ex + 1] = PRETO
    cv.px[ey + 1][ex + 3] = PRETO
    cv.px[ey + 2][ex + 2] = PRETO
    cv.px[ey + 2][ex + 1] = J_COR
    cv.px[ey + 2][ex + 3] = J_COR


def pinta_olho(cv, ex, ey, tipo, pisca):
    """Amarelo em L com a pupila; pisca (1 = meio, 2 = fechado); x = derrotado."""
    if tipo == "x":
        _olho_em_x(cv, ex, ey)
        return
    if pisca == 2:
        for a in (1, 2, 3):
            cv.px[ey + 1][ex + a] = J_LUZ
            cv.px[ey + 2][ex + a] = J_ESC
        return
    cima = J_ESC if pisca == 1 else AMARELO
    cv.px[ey + 1][ex + 1] = cima
    cv.px[ey + 1][ex + 2] = cima
    cv.px[ey + 2][ex + 1] = AMARELO
    cv.px[ey + 2][ex + 2] = PRETO
    cv.px[ey + 1][ex + 3] = J_LUZ
    cv.px[ey + 2][ex + 3] = J_COR


def _y_da_maxila(part, tx):
    for y in range(LINHAS - 1, 0, -1):
        if part[y][tx] == "maxila":
            return y
    return None


def dentes(cv, nivel, aberta):
    """1 px branco, separados (nenhum encosta em outro, nem na diagonal)."""
    postos = []

    def poe(x, y):
        if any(abs(x - a) <= 1 and abs(y - b) <= 1 for a, b in postos):
            return
        cv.px[y][x] = BRANCO
        postos.append((x, y))
    if not aberta:
        lugares = [(tx, _y_da_maxila(cv.part, tx)) for tx in (23, 26)]
        for tx, y in [(tx, y) for tx, y in lugares if y is not None]:
            poe(tx, y)
        return
    for tx in (26, 29):
        if sobe(tx, nivel) - 1 >= 2:
            poe(tx, 8 - sobe(tx, nivel))
    for tx in (28, 25):
        if sobe(tx, nivel) >= 4:
            poe(tx, 6)
