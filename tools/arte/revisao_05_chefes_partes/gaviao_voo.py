"""Poses de voo do gaviao chefe no lote 5: voo, grito, mergulho e fala."""
from chefes_partes.desenho import CRUZ, vazio
from chefes_partes.gaviao_pose import gaviao_pose
from revisao_05_chefes_partes.cores import POEIRA, POEIRA_L

ANG_VOO = (72, 64, 50, 32, 12, -8, -24, -32, -28, -16, -2, 14, 30, 46, 58, 68)
K_VOO = (1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.96, 0.9, 0.86, 0.86, 0.88, 0.9, 0.93, 0.96, 0.98)
DY_VOO = (0, 0, -1, -1, -1, -1, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0)
ANG_GRITO = (74, 62, 70, 57, 67, 54, 64, 51, 61, 55, 68, 59, 72, 63, 76, 66)
MERG_ASA = (64, 52, 40, 29, 20, 13, 8, 5, 3, 5, 7, 9, 8, 6, 4, 2)
MERG_ROT = (18, 22, 26, 30, 34, 38, 41, 43, 44, 45, 46, 46, 45, 44, 44, 45)
VENTO_INICIO = ((10, 6), (4, 14), (16, 2))
FALA_ANG = (50, 46, 40, 33, 26, 20, 16, 14, 17, 22, 29, 36, 42, 47, 51, 53)
FALA_BICO = (0, 1, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1, 0)


def g_voo(i, nivel):
    """Batida assimetrica (desce rapido com a asa aberta, sobe com ela dobrada)."""
    return gaviao_pose(nivel, ANG_VOO[i], dy=DY_VOO[i], k_asa=K_VOO[i], ang_longe=ANG_VOO[(i - 1) % 16] + 8)


def g_grito(i, nivel):
    """Asas no alto vibrando, bico aberto, corpo tremendo."""
    return gaviao_pose(nivel, ANG_GRITO[i], dy=(0, 0, -1, -1)[(i // 4) % 4],
                       dx=(0, 1, 0, -1)[(i // 2) % 4], grito=True, cabeca=(35, 18 - (i % 2)))


def _linhas_de_vento(cv, s):
    """Linhas de vento passando para tras (para cima e para a esquerda), so no vazio."""
    tracos = [(x0, y0, n, t2) for n, (x0, y0) in enumerate(VENTO_INICIO) for t2 in range(4 - (n % 2))]
    for x0, y0, n, t2 in tracos:
        off = (s * 2 + n * 5) % 10
        x, y = x0 - off + t2, y0 - off + t2
        if cv.inside(x, y) and all(vazio(cv, x + dx, y + dy) for dx, dy in CRUZ + ((0, 0),)):
            cv.px[y][x] = POEIRA_L if t2 else POEIRA


def g_mergulho(i, nivel):
    """0..7 entrada (a asa fecha e o corpo inclina; tocada 1 vez), 8..15 laco (asa colada
    tremendo, linhas de vento passando)."""
    t = min(i, 7) / 7.0
    treme = (0, 1, 1, 0, 0, 1, 1, 0)[i - 8] if i >= 8 else 0
    cv = gaviao_pose(nivel, MERG_ASA[i], k_asa=1.0 - 0.2 * t, k_longe=0.85 - 0.13 * t,
                     patas="nenhuma", rot=MERG_ROT[i], giro=(-2, -2 + treme))
    if i >= 8:
        _linhas_de_vento(cv, i - 8)
    return cv


def g_fala(i, nivel):
    """Pairando devagar, o bico mexendo como quem fala."""
    return gaviao_pose(nivel, FALA_ANG[i], dy=(0, 0, 1, 1, 1, 0, 0, -1)[i % 8], k_asa=0.92,
                       ang_longe=FALA_ANG[(i - 2) % 16] + 6, bico_aberto=bool(FALA_BICO[i]),
                       cabeca=(35 + (1 if FALA_BICO[i] else 0), 18 - (i // 4) % 2))
