"""Partes da Pata olhando para a DIREITA, na mesma grade do pato parado (pato16.py): cabeca em
x 8..11 (topo do contorno na linha 0), corpo x 1..10 nas linhas 7..11, pes na linha 14 e o
contorno dos pes na 15. Cada parte e uma camada com o proprio contorno 262b44."""
from itertools import product

from revisao_08_cutscene_partes.cores import (BICO, BICO_C, BICO_E, BOCHECHA, BRANCO, LACO,
                                              LACO_E, LACO_L, OLHO, SOMBRA)
from revisao_08_cutscene_partes.grade import V4

LACOS = {  # laco tipo gravata-borboleta atras da cabeca (5x3); L luz, A aba, N no
    0: ["LA.AA", ".ANA.", "AA.AA"],
    1: ["LA...", ".ANAA", "AA.A."],   # aba da direita levantada pelo vento
    2: ["L..AA", "AANA.", ".A.AA"],   # aba da esquerda levantada
    3: [".A.AA", "LANA.", "AA..A"],   # abas para baixo (pulo / susto)
}
# fitas do laco, penduradas do no (x relativo ao no): uma lista de (dx, dy) por pose
FITAS = {
    0: [(0, 1), (-1, 2)],     # caida para tras
    1: [(0, 1), (0, 2)],      # reta
    2: [(1, 1), (1, 2)],      # para a frente
    3: [(-1, 1), (-2, 1)],    # esvoacando para tras (vento / corrida)
    4: [(-1, 1), (-1, 2)],    # meio caminho
    None: [],
}
COR_LACO = {"L": LACO_L, "A": LACO, "N": LACO_E}

# asas (camada por cima do corpo, contorno proprio). Origem = canto de cima/esquerda do corpo
# (x 1, linha 7 + body_dy). 'w' branco, 's' sombra, 'l' luz (c0cbdc fica so na barriga).
ASAS = {
    "dobrada": ["..wwww.", ".swwwww", "..sssw."],                       # encostada no flanco
    "meia": [".wwww..", "wwwww..", ".ss...."],                          # descolando
    "aberta": ["wwwww...", ".swww...", "..s....."],                     # para tras, reta
    "alta": ["ww......", "www.....", ".wwww...", "..swww.."],           # erguida (oy -3)
    "muito": ["w.......", "ww......", "www.....", ".wwww..."],          # bem alta (oy -4)
    "baixa": ["..wwww.", ".swwwww", "..sss.."],                        # baixando (oy +1)
    "frente": ["...wwwwww", "....ssss."],                             # estendida a frente (oy +1)
    "frente2": ["....wwwwwww", ".....sssss."],                        # mais a frente, alem do peito
    "abraco": ["....wwwwwww", ".....ssswww", "........ww."],          # a ponta curva (segura o buque)
    "abraco2": [".....wwwwww", "......sswww", ".........w."],         # apertando
}
ASA_OY = {"alta": -3, "muito": -4, "meia": -1, "aberta": -1, "baixa": 1, "frente": 1, "frente2": 1,
          "abraco": 1, "abraco2": 1}
COR_ASA = {"w": BRANCO, "s": SOMBRA}


def corpo(body_dy, cauda, peito=0):
    """Corpo branco (com a barriga em c0cbdc) e a cauda; cauda: 0 normal, 1 ponta erguida,
    2 ponta mais erguida (abanando), -1 abaixada."""
    cel = {}
    y0 = 7 + body_dy
    for y in range(y0, y0 + 4):
        for x in range(1, 11 + (peito if y < y0 + 2 else 0)):
            cel[(x, y)] = BRANCO
    for x in range(2, 11):
        cel[(x, y0 + 4)] = SOMBRA if 4 <= x <= 8 else BRANCO
    cel[(10, y0)] = SOMBRA  # sombra do pescoco no peito
    if cauda == 1:
        cel[(1, y0 - 1)] = BRANCO
    elif cauda == 2:
        cel[(1, y0 - 1)] = BRANCO
        cel[(1, y0 - 2)] = BRANCO
        del cel[(1, y0 + 3)]
    elif cauda == -1:  # ponta abaixada: a quina de cima fica redonda
        del cel[(1, y0)]
    elif cauda == 3:  # cauda para o lado da frente (abanando para o outro lado)
        cel[(2, y0 - 1)] = BRANCO
    return cel


def cabeca(hx, hy):
    """Cabeca 4x5 + pescoco; (hx, hy) = canto de cima/esquerda do miolo (padrao 8, 1)."""
    cel = {}
    for y in range(hy, hy + 5):
        for x in range(hx, hx + 4):
            cel[(x, y)] = BRANCO
    for x in range(hx - 1, hx + 3):
        cel[(x, hy + 5)] = BRANCO
    cel[(hx + 2, hy + 5)] = SOMBRA
    return cel


def bico(g, hx, hy, aberto=False, cont=None):
    """Bico 3x2 laranja na frente da cabeca (linha de cima clara), contorno be4a2f por fora.
    aberto: o de baixo desce 1 px (grito / quack)."""
    x0, y = hx + 4, hy + 3
    cel = {}
    for x in range(x0, x0 + 3):
        cel[(x, y)] = BICO
        cel[(x, y + 1 + (1 if aberto else 0))] = BICO_E
    if aberto:
        cel[(x0, y + 1)] = BICO_E  # canto da boca
    h, w = len(g), len(g[0])
    borda = cont or BICO_C
    for (x, yy), (dx, dy) in product(cel, V4):
        p = (x + dx, yy + dy)
        if p in cel or not (0 <= p[0] < w and 0 <= p[1] < h):
            continue
        if g[p[1]][p[0]] is None or (aberto and p == (x0 + 1, y + 1)) or (aberto and p == (x0 + 2, y + 1)):
            g[p[1]][p[0]] = borda
    for (x, yy), cor in cel.items():
        if 0 <= x < w and 0 <= yy < h:
            g[yy][x] = cor


def olho(g, hx, hy, tipo):
    """Olho no lugar do olho do pato (2 px atras da frente da cabeca), cilio e bochecha."""
    ex, ey = hx + 2, hy + 2
    if tipo == "aberto":
        g[ey][ex] = OLHO
        g[ey - 1][ex + 1] = OLHO          # cilio
    elif tipo == "meio":                  # piscando: palpebra c0cbdc e o cilio desce
        g[ey][ex] = SOMBRA
        g[ey][ex + 1] = OLHO
    elif tipo == "fechado":               # olho fechado tranquilo: tracinho
        g[ey][ex - 1] = OLHO
        g[ey][ex] = OLHO
    elif tipo == "feliz":                 # ^ de feliz
        g[ey][ex - 1] = OLHO
        g[ey - 1][ex] = OLHO
        g[ey][ex + 1] = OLHO
    elif tipo == "susto":                 # olho arregalado: miolo e cilio levantado
        g[ey][ex] = OLHO
        g[ey - 1][ex] = OLHO
        g[ey - 2][ex + 1] = OLHO if ey - 2 > hy - 1 else g[ey - 2][ex + 1]
    elif tipo == "aperta":                # esforco / choro: > fechado
        g[ey - 1][ex - 1] = OLHO
        g[ey][ex] = OLHO
        g[ey + 1][ex - 1] = OLHO
    if tipo != "susto":
        g[ey + 2][ex] = BOCHECHA


def perna(cel, hx, hip_y, dx, foot_y, cor, pe_frente=True, ponta=False):
    """Perna de 1 px do quadril ate o pe; pe de 2 px com o dedo para a frente. ponta: o pe
    esticado para baixo (pendurada): so 1 px a mais embaixo."""
    x = hx
    n = max(1, foot_y - hip_y)
    for i in range(foot_y - hip_y + 1):
        xx = hx + round(dx * i / n)
        cel[(xx, hip_y + i)] = cor
        x = xx
    if ponta:
        cel[(x, foot_y + 1)] = cor
    elif pe_frente:
        cel[(x + 1, foot_y)] = cor
    else:
        cel[(x - 1, foot_y)] = cor
