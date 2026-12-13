"""Acabamento do boneco de ave depois do desenho: juntas internas em meio-tom (o escuro fica so
na silhueta), luz de cima e a ponta clara da cauda."""
from revisao_02_inimigos_partes.cores import BRANCO, CINZA, ESC, MARROM
from revisao_02_inimigos_partes.grade import CRUZ, pixels, vazio

JUNTAS = [("asa", "corpo"), ("asa", "cabeca"), ("asa", "cauda"), ("asa", "asa_longe"),
          ("cabeca", "corpo"), ("corpo", "cauda"), ("corpo", "asa_longe"), ("cabeca", "asa_longe"),
          ("asa", "pata")]


def _vizinho_da_parte(cv, x, y, parte):
    return any(cv.inside(x + ddx, y + ddy) and cv.part[y + ddy][x + ddx] == parte
               and cv.px[y + ddy][x + ddx] is not None for ddx, ddy in CRUZ)


def _e_junta(cv, x, y):
    a = cv.part[y][x]
    if a is None or cv.px[y][x] is None:
        return False
    return any(_vizinho_da_parte(cv, x, y, b) for (aa, b) in JUNTAS if aa == a)


def juntas_em_meio_tom(cv, esp):
    marca = [(x, y) for y, x in pixels(cv) if _e_junta(cv, x, y)]
    for x, y in marca:
        if cv.part[y][x] == "cabeca" and esp["cabeca"] == BRANCO:
            cv.px[y][x] = CINZA
        elif cv.part[y][x] == "asa" and esp["asa"] == MARROM:
            cv.px[y][x] = ESC
        else:
            cv.px[y][x] = esp["junta"]


def luz_de_cima(cv, luz):
    """1 px mais claro na primeira linha de cada parte que tem luz."""
    acende = [(x, y, luz[cv.px[y][x]]) for y, x in pixels(cv)
              if cv.px[y][x] in luz and (vazio(cv, x, y - 1) or cv.part[y - 1][x] != cv.part[y][x])]
    for x, y, c in acende:
        cv.px[y][x] = c


def ponta_da_cauda(cv, esp):
    """Ponta clara da cauda (gaviaozinho)."""
    claras = (esp["cauda"], esp["luz"].get(esp["cauda"]))
    for y, x in pixels(cv):
        if cv.part[y][x] == "cauda" and cv.px[y][x] in claras and vazio(cv, x - 1, y):
            cv.px[y][x] = esp["ponta"]
