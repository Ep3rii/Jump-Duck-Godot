"""Raspar garras: pairando baixo, batida curta com 16 angulos de asa, corpo subindo 1 px; cada
garra estica, risca para tras, recolhe e volta (a de tras meio ciclo atrasada, em laranja mais
fundo); faisca e risco de poeira so na que raspa."""
from chefes_partes.desenho import remendo, vazio
from chefes_partes.gaviao_cores import G_PATA_CONT, G_PIVO
from chefes_partes.gaviao_pose import gaviao_pose
from revisao_05_chefes_partes.cores import AMARELO, BRANCO, C_BICHO, LARANJA, OURO, POEIRA, POEIRA_L
from revisao_05_chefes_partes.gaviao_ajustes import fundo_corpo, perna

# batida curta de pairar: 16 angulos diferentes (desce rapido 0..6, sobe devagar 7..15)
RASP_ANG = (60, 51, 41, 31, 22, 15, 10, 8, 12, 18, 25, 32, 39, 46, 52, 57)
RASP_K = (1.0, 1.0, 1.0, 0.98, 0.96, 0.94, 0.92, 0.9, 0.88, 0.88, 0.9, 0.92, 0.94, 0.96, 0.98, 1.0)
RASP_DY = (0, 0, -1, -1, -1, -1, -1, -1, 0, 0, 0, 0, 0, 0, 0, 0)  # o corpo sobe 1 px na descida da asa
# passada de uma garra em 16 passos (dx da garra em relacao ao quadril, quanto ela sobe do chao):
# 0..8 encostada riscando para tras (estica -> raspa), 9..15 recolhe no ar e volta para a frente
RASP_PASSO = ((4, 0), (3, 0), (2, 0), (1, 0), (0, 0), (-1, 0), (-2, 0), (-3, 0), (-4, 0),
              (-4, -1), (-3, -2), (-1, -3), (1, -3), (2, -2), (3, -1), (4, -1))
QUADRIL_LONGE = 25
Y_PE = G_PIVO[1] + 8  # 37: a mesma linha das garras da investida (centro em chao - 9)


def _faisca(fx, s):
    """A faisca muda de forma a cada passo."""
    y = Y_PE
    return (((fx - 1, y - 2, AMARELO), (fx - 2, y - 3, BRANCO)),
            ((fx - 2, y - 2, AMARELO), (fx - 3, y - 4, BRANCO), (fx - 1, y - 3, AMARELO)),
            ((fx - 3, y - 2, AMARELO), (fx - 4, y - 3, AMARELO), (fx - 2, y - 4, BRANCO)),
            ((fx - 2, y - 3, OURO), (fx - 4, y - 2, AMARELO)))[s]


def _pernas(cv, pernas):
    """A perna de longe (quadril 25) vem primeiro e num laranja mais fundo: quando as duas se
    cruzam, a de perto passa por cima e as duas continuam se lendo separadas."""
    pts = {}
    for hx, n in pernas:
        dxp, up = RASP_PASSO[n]
        top = fundo_corpo(cv, hx) or 32
        uma = {}
        perna(uma, hx, top - 1, hx + dxp, Y_PE + up, dedos_frente=2 if up == 0 else 1)
        if hx == QUADRIL_LONGE:
            uma = {k: LARANJA for k in uma}
        if up == 0 and n <= 3:  # garra cravando: o dedo de tras afunda (ponta mais escura)
            uma[(hx + dxp - 1, Y_PE)] = G_PATA_CONT
        pts.update(uma)
    remendo(cv, pts, C_BICHO, por_cima=False)


def _faisca_e_poeira(cv, hx, n):
    """Atras da garra que esta riscando para tras; o risco de poeira cresce enquanto ela raspa."""
    dxp, up = RASP_PASSO[n]
    if up != 0 or n == 0:
        return
    fx = hx + dxp - 2
    rastro = min(n, 5)
    poeira = [(fx - t, Y_PE, POEIRA if t % 2 else POEIRA_L) for t in range(1, rastro + 1)]
    if n >= 4:
        poeira.append((fx - rastro, Y_PE - 1, POEIRA_L))
    for x, y, c in list(_faisca(fx, n % 4)) + poeira:
        if cv.inside(x, y) and vazio(cv, x, y):
            cv.px[y][x] = c


def g_raspar(i, nivel):
    """As duas garras riscando o chao em passadas alternadas (a de tras meio ciclo atrasada); a
    cabeca acompanha olhando para as garras."""
    olha = 4 <= i <= 9
    cv = gaviao_pose(nivel, RASP_ANG[i], dy=-5 + RASP_DY[i], k_asa=RASP_K[i], patas="nenhuma",
                     rot=-5, k_longe=0.8, ang_longe=RASP_ANG[(i - 2) % 16] + 6,
                     cabeca=(35 + (1 if olha else 0), 18 + (1 if olha else 0) - (1 if i in (13, 14) else 0)))
    pernas = ((QUADRIL_LONGE, i % 16), (30, (i + 8) % 16))
    _pernas(cv, pernas)
    for hx, n in pernas:
        _faisca_e_poeira(cv, hx, n)
    return cv
