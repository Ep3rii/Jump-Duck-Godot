"""Blocos desmaio (112..127, tocado 1 vez na derrota: leva o golpe, cambaleia, os olhos
reviram, a cabeca tomba na agua com respingo, a lingua cai e as estrelinhas se juntam) e
desmaiado (128..143, laco boiando de brucos com o tronco parado: e a plataforma do pato)."""
import math

from chefes_partes.jacare_cores import OLHO, PUPILA
from revisao_05_chefes_partes.cores import JB, JV, JW
from revisao_05_chefes_partes.grade import bolha
from revisao_05_chefes_partes.jacare_pose import jac_pose
from revisao_14_jacare_partes.corpo import escala, inclina, olho_pos, so_cabeca, topo
from revisao_14_jacare_partes.efeitos import gota, lingua_lado, orbita, pingo, pow_, suor
from revisao_14_jacare_partes.medidas import H

DESM_SY = (0.66, 0.8, 1.12, 1.05, 1.0, 1.0, 0.97, 0.94, 0.9, 0.88, 0.92, 0.95, 1.0, 1.0, 1.0, 1.0)
DESM_INC = (0.0, 0.0, -0.02, 0.06, -0.06, 0.05, 0.07, 0.08, 0.09, 0.1, 0.09, 0.07, 0.06, 0.06,
            0.06, 0.06)
DESM_CAB = (0, 0, -1, 0, 0, 1, 1, 2, 3, 3, 2, 2, 1, 1, 1, 1)  # cabeca tombando na agua
DESM_CAUDA_BOIANDO = ((0, 0, 0, 0), (1, 0, 0, 0), (2, 1, 0, 0), (1, 1, 0, 0), (-1, 0, 0, 0),
                      (0, 0, 0, 0), (1, 0, 0, 0), (0, 0, 0, 0), (0, 1, 0, 0))
RESPINGO = ((-8, 3), (-4, 5), (2, 6), (7, 4), (11, 2))  # (dx, altura) de cada pingo


def pose_desmaiado(dano, cauda=(0, 0, 0, 0), olho="x", achata=2, k=0, giro=0):
    return jac_pose(dano, cauda=cauda, pt=(1, 1), pf=(-1, 1), achata=achata, olho=olho,
                    giro_olho=giro, k=k, sem_dentes=k == 0)


def _olhos_reviram(cv, i):
    """So o branco: a pupila some (no 5 vira iris, no 6 vira verde)."""
    for y, x in [(y, x) for y in range(cv.h) for x in range(H, JW) if cv.px[y][x] == PUPILA]:
        cv.px[y][x] = OLHO if i == 5 else JV


def _pose(i, dano):
    if i <= 1:
        return jac_pose(dano, achata=3, olho="x", k=2 + i, mordida=True, pt=(-3, 0), pf=(3, 0),
                        cauda=(2 - i, 1, 0, 0))
    if i <= 4:
        return jac_pose(dano, achata=0, olho="tonto", giro_olho=i, k=1 if i == 2 else 0,
                        mordida=i == 2, pt=(-2 + i - 2, 0), pf=(2 - (i - 2), 0),
                        cauda=((-2, -1, 0, 0), (1, 1, 0, 0), (-1, 0, 0, 0))[i - 2])
    if i <= 6:  # os olhos reviram (so o branco) e as patas amolecem
        cv = jac_pose(dano, achata=1, olho="tonto", giro_olho=i, pt=(0, 1), pf=(0, 1),
                      cauda=((1, 0, 0, 0), (0, 1, 0, 0))[i - 5], sem_dentes=True)
        _olhos_reviram(cv, i)
        return cv
    return pose_desmaiado(dano, cauda=DESM_CAUDA_BOIANDO[i - 7], olho="fechado" if i == 7 else "x")


def _respingo(cv, s):
    """Respingo da cabeca batendo na agua."""
    for n, (dx, alto) in enumerate(RESPINGO):
        x = JW - 14 + dx + (s * (1 if dx > 0 else -1))
        y = JB - 10 - alto + s * 2 - (1 if s == 0 else 0)
        if s < 3 or n % 2 == 0:
            pingo(cv, min(JW - 2, x), y)


def _estrelas(cv, i, alto):
    if i == 0:
        pow_(cv, H + 6, max(4, alto - 5), 3)
    elif i <= 2:  # estrelas estourando para fora
        orbita(cv, H + 6, alto - 3, 5 + 4 * i, 1 + i, [math.radians(a + 20 * i) for a in (190, 260, 330)])
    if 12 <= i <= 15:  # as estrelinhas se juntam e comecam a orbitar
        n = i - 11 if i < 15 else 3
        an0 = math.radians(180 + (i - 12) * 25)
        orbita(cv, H + 5, alto - 3, 6 + (i - 12), 2, [an0 + 2 * math.pi * m / 3 for m in range(n)])


def desmaio_quadro(i, dano):
    cv = so_cabeca(inclina(escala(_pose(i, dano), DESM_SY[i]), DESM_INC[i]), DESM_CAB[i])
    if i >= 9:
        lingua_lado(cv, min(3, i - 8), 1 if i % 2 else 0)
    alto = topo(cv, H + 6)
    ox, oy = olho_pos(cv)
    _estrelas(cv, i, alto)
    if 8 <= i <= 11:
        _respingo(cv, i - 8)
    if 3 <= i <= 6:  # gota de suor frio pulando da testa
        gota(cv, ox - 3 - (i - 3), oy - 3 - (1 if i % 2 else 0), cai=i >= 5)
    if i == 15:
        bolha(cv, JW - 3, JB - 12)
    suor(cv, dano, i)
    return cv


def desmaiado_quadro(i, dano):
    """So a ponta da cauda e a cabeca mexem: o tronco (plataforma) fica parado. Bolhinha saindo
    da narina e subindo (nasce a cada 8 quadros)."""
    f = 2 * math.pi * i / 16.0
    cauda = (int(round(1.2 * math.sin(f))), int(round(0.6 * math.sin(f - 0.8))), 0, 0)
    cv = so_cabeca(inclina(pose_desmaiado(dano, cauda=cauda, olho="x"), 0.06), 1)
    lingua_lado(cv, 3 if i % 8 < 5 else 2, 1 if (i // 2) % 4 in (1, 2) else 0)
    alto = topo(cv, H + 6)
    orbita(cv, H + 5, alto - 3, 9, 2, [f + 2 * math.pi * m / 3 for m in range(3)])
    s = i % 8
    if s < 6:
        bolha(cv, JW - 3 - (s // 3), JB - 12 - s, grande=s >= 3)
    suor(cv, dano, i)
    return cv
