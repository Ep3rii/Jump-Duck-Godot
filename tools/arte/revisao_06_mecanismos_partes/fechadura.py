"""fechadura_abrir.png: cadeado parado, chave girando, estalo, arco abrindo, cadeado caindo e
sumindo (15 = so o brilho final)."""
import math
from itertools import product

from revisao_06_mecanismos_partes.brilho import estrela
from revisao_06_mecanismos_partes.cores import BRANCO, CONT, MAD_S, OURO, OURO_L, OURO_S, P_L, P_M
from revisao_06_mecanismos_partes.grade import camada, put, vazio

# 0-11: (dx, dy, giro do corpo, arco_dy, arco_giro, buraco, faisca). O estalo e o quadro 4.
FECHADURA_ROTEIRO = [
    (0, 0, 0, 0, 0, 0, None),
    (0, 0, 0, 0, 0, 1, None),
    (1, 0, 0, 0, 0, 2, None),
    (-1, 0, 0, 0, 0, 2, None),
    (0, -1, 0, 1, 0, 2, (12, 3, 1)),
    (0, 0, 0, 2, 0, 2, (12, 3, 2)),
    (0, 0, 0, 2, 1, 2, (13, 2, 1)),
    (0, 0, 0, 2, 2, 2, None),
    (0, 0, 0, 2, 3, 2, None),
    (0, 1, 0, 1, 3, 2, None),     # 9: assenta (cai 1 px)
    (0, 2, 0, 0, 3, 2, None),     # 10: cai 2 px (contorno de baixo na linha 15)
    (1, 2, 0, 0, 3, 2, (3, 9, 1)),  # 11: quica e balanca; brilho nasce
]
# 12-14: encolhe dentro do quadro e vira brilho (sempre com o contorno inteiro)
FECHADURA_FINAIS = [
    (2, (8, 10), [(3, 8, 2), (12, 6, 1)]),
    (1, (8, 10), [(4, 6, 1), (12, 9, 2), (8, 4, 1)]),
    (0, (8, 10), [(5, 5, 2), (11, 11, 1), (12, 5, 1)]),
]


def _cor_corpo(x, y):
    cor = OURO
    if y == -1 or x == -4:
        cor = OURO_L
    if y == 4 or x == 3:
        cor = MAD_S
    elif y == 3:
        cor = OURO_S
    return cor


def _buraco_da_chave(cheio, buraco):
    cheio[(-1, 0)] = CONT
    cheio[(0, 0)] = CONT
    if buraco == 0:
        cheio[(-1, 1)] = CONT
        cheio[(-1, 2)] = CONT
    elif buraco == 1:
        cheio[(0, 1)] = CONT
        cheio[(1, 2)] = CONT
    else:
        cheio[(1, 1)] = CONT
        cheio[(2, 1)] = CONT


def _arco(cheio, arco_dy, arco_giro):
    # arco de metal (1 px, luz por fora). Ao abrir, o arco gira em volta da perna esquerda:
    # visto de frente a perna direita vem para perto da esquerda (arco de lado) e passa para o
    # outro lado (largura 5, 3, 1, -3).
    larg = [5, 3, 1, -3][arco_giro]
    xe, xd = -3, -3 + larg
    top = -5 - arco_dy
    arco = [(xe, y) for y in range(top + 1, -1)]
    arco += [(xd, y) for y in range(top + 1, -1 - arco_dy)]
    for x in range(min(xe, xd) + 1, max(xe, xd)):
        arco.append((x, top))
    if larg == 1:
        arco += [(xe, top), (xd, top)]
    for p in arco:
        if p not in cheio:
            cheio[p] = P_L if (p[0] == min(xe, xd) or p[1] == top) else P_M


def _cadeado(arco_dy=0, arco_giro=0, buraco=0):
    """Cadeado sem contorno, em coordenadas locais (centro do corpo ~ (0,0)).
    arco_dy: quanto o arco subiu; arco_giro 0..3: arco abrindo para a esquerda (perna direita
    solta); buraco 0..2: fenda da chave vertical, diagonal, deitada."""
    # corpo 8x6 (x -4..3, y -1..4)
    cheio = {(x, y): _cor_corpo(x, y) for y in range(-1, 5) for x in range(-4, 4)}
    cheio[(-4, -1)] = OURO
    cheio[(3, -1)] = OURO_S
    _buraco_da_chave(cheio, buraco)
    _arco(cheio, arco_dy, arco_giro)
    return cheio


def _gira(cheio, ang_graus):
    if not ang_graus:
        return dict(cheio)
    a = ang_graus * math.pi / 180.0
    xs = [p[0] for p in cheio]
    ys = [p[1] for p in cheio]
    out = {}
    for y, x in product(range(min(ys) - 4, max(ys) + 5), range(min(xs) - 4, max(xs) + 5)):
        sx = x * math.cos(a) + y * math.sin(a)
        sy = -x * math.sin(a) + y * math.cos(a)
        p = (int(round(sx)), int(round(sy)))
        if p in cheio:
            out[(x, y)] = cheio[p]
    return out


def _cor_mini(x, y, x0, y0, w, h):
    cor = OURO
    if y == y0 or x == x0:
        cor = OURO_L
    if y == y0 + h - 1 or x == x0 + w - 1:
        cor = OURO_S
    return cor


def _cadeado_mini(tam):
    """Cadeado aberto encolhendo (sem contorno, centro ~ (0,0)). tam 2: corpo 6x4, 1: 4x3,
    0: so a pepita 2x2. O arco aberto fica so na perna esquerda."""
    if tam == 0:
        return {(-1, 0): OURO_L, (0, 0): OURO, (-1, 1): OURO, (0, 1): OURO_S}
    w, h = (6, 4) if tam == 2 else (4, 3)
    x0, y0 = -w // 2, 0
    cheio = {(x, y): _cor_mini(x, y, x0, y0, w, h)
             for y in range(y0, y0 + h) for x in range(x0, x0 + w)}
    cheio[(x0 + w // 2 - 1, y0 + 1)] = CONT       # buraco da chave
    perna = 3 if tam == 2 else 2
    for y in range(y0 - perna, y0):
        cheio[(x0 + 1, y)] = P_L
    cheio[(x0 + 2, y0 - perna)] = P_M
    return cheio


def fechadura_abrir():
    qs = []
    cx, cy = 8, 8
    for (dx, dy, giro, ady, agiro, bur, fa) in FECHADURA_ROTEIRO:
        g = vazio(16, 16)
        forma = _gira(_cadeado(ady, agiro, bur), giro)
        cheio = {(cx + x + dx, cy + y + dy): cor for (x, y), cor in forma.items()}
        camada(g, cheio, CONT)
        if fa:
            estrela(g, fa[0], fa[1], fa[2])
        qs.append(g)
    for tam, (ox, oy), estrelas in FECHADURA_FINAIS:
        g = vazio(16, 16)
        cheio = {(ox + x, oy + y): cor for (x, y), cor in _cadeado_mini(tam).items()}
        camada(g, cheio, CONT)
        for (x, y, r) in estrelas:
            estrela(g, x, y, r)
        qs.append(g)
    # 15: o cadeado sumiu; so o brilho de onde ele estava, ja se apagando
    g = vazio(16, 16)
    estrela(g, 8, 10, 1, OURO_L, BRANCO)
    put(g, 12, 6, OURO_L)
    put(g, 4, 12, OURO)
    qs.append(g)
    return qs
