"""Blocos do jacare gigante em movimento: nado (uma onda percorre o corpo do quadril ate a ponta
da cauda), salto (uma pose por fase do arco), mordida (16 passos) e dor de dente."""
import math

from chefes_partes.desenho import inclina, vazio
from chefes_partes.jacare_cores import PINGO, PINGO_LUZ
from chefes_partes.jacare_dano import suor
from revisao_05_chefes_partes.cores import JB, JH, JH_CABECA, JW
from revisao_05_chefes_partes.jacare_efeitos import pingo_solto
from revisao_05_chefes_partes.jacare_pose import jac_pose

NADO_FASE_CAB = 5.89   # fase da respiracao (cabeca 1 px acima) dentro do ciclo
NADO_PASSO_CRISTA = 1.5  # atraso da onda entre uma crista e a seguinte
CRISTAS = (6, 12, 18, 24, 30, 36, 42, 48)
REMADA_DY = (0, 0, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, -1, -1, -1, 0)
REMADA_W = (6, 6, 6, 7, 7, 6, 6, 6, 5, 4, 4, 4, 4, 4, 5, 6)
SALTO_K = (5, 5, 4, 4, 4, 3, 3, 3, 3, 4, 4, 5, 5, 6, 6, 6)
SALTO_PINGOS = ((3, -2), (14, 0), (28, 1), (40, 1), (50, 0))  # (x, y - B)


def _onda(f, amp, atraso):
    """Onda triangular arredondada (a ponta anda ~1 px por quadro, sem parar nos extremos)."""
    g = f - atraso
    tri = (2.0 / math.pi) * math.asin(math.sin(g))
    return int(round(amp * (0.65 * tri + 0.35 * math.sin(g))))


def _remada(n):
    """Pata remando em dente de serra suave: anda 1 px por quadro, de +4 a -4 empurrando a agua
    e de -4 a +4 voltando recolhida (sobe 1 px). Devolve (dx, dy, largura)."""
    n %= 16
    dx = 4 - n if n <= 8 else n - 12
    return (dx, REMADA_DY[n], REMADA_W[n])


def _cristas_na_onda(f):
    """A mesma onda subindo pelo tronco (2 px, cada crista na sua fase)."""
    cristas_up = {}
    for n, cx in enumerate(CRISTAS):
        v = math.sin(f + NADO_PASSO_CRISTA * (n - 3))
        cristas_up[cx] = 2 if v > 0.55 else (1 if v > -0.2 else 0)
    return cristas_up


def _marola(cv, i, f, ponta_y):
    """Dois pingos na ponta da cauda que acompanham a batida."""
    tx = 1 + (i % 4) + int(round(1.0 + 1.0 * math.cos(f - 3.0)))
    ty = JB - 7 + ponta_y - (1 if i % 2 else 2)
    for x, y, c in ((tx, ty, PINGO_LUZ), (tx + 1, ty - 1 - (i % 3 == 0), PINGO)):
        if 0 <= y < JH and vazio(cv, x, y) and vazio(cv, x, y + 1):
            cv.set(x, y, c)


def jac_nado(i, dano):
    """Fase atrasada a cada segmento (quadril -> ponta) e amplitude crescendo para a ponta;
    patas remando em fase oposta; a ponta da cauda faz uma elipse (quando para de subir, recolhe
    na horizontal)."""
    f = 2 * math.pi * i / 16.0
    H = JH_CABECA
    cauda = (_onda(f, 3.8, 3.0), _onda(f, 2.8, 2.2), _onda(f, 1.8, 1.4), _onda(f, 1.0, 0.7))
    dy_cab = 1 if math.sin(f + NADO_FASE_CAB) > 0.0 else 0  # respiracao: cabeca sobe 1 px
    cv = jac_pose(dano, cauda=cauda, pt=_remada(i), pf=_remada(i + 8), olho="fechado" if i == 10 else "normal",
                  dy_cab=dy_cab, cristas_up=_cristas_na_onda(f),
                  lombo=int(round(H - 4 - (H - 14) * i / 16.0)),
                  cauda_dx=(int(round(1.0 + 1.0 * math.cos(f - 3.0))),
                            int(round(0.5 + 0.6 * math.cos(f - 2.2)))))
    _marola(cv, i, f, cauda[0])
    if dano >= 4:
        suor(cv, H, i)
    return cv


def jac_salto(i, dano):
    """0 = saindo da agua (focinho para cima) ... 15 = caindo de volta (focinho para baixo); o
    jogo escolhe pela velocidade vertical. Perto do apice pinga menos."""
    f = 2 * math.pi * i / 16.0
    t = i / 15.0
    cauda = (int(round(1.5 * math.sin(f * 1.5))), int(round(math.sin(f * 1.5 - 1.0))), 0, 0)
    pt = (-1 if t < 0.4 else (0 if t < 0.7 else 1), 0 if t < 0.5 else -1)
    pf = (1 if t > 0.6 else (0 if t > 0.3 else -1), -1 if t < 0.3 else 0)
    cv = jac_pose(dano, cauda=cauda, pt=pt, pf=pf, patas_salto=True, k=SALTO_K[i])
    for n, (px0, dy0) in enumerate(SALTO_PINGOS):
        if 5 <= i <= 10 and n % 2:
            continue
        pingo_solto(cv, px0, JB + dy0 + (i + n * 3) % 6 - (2 if i > 10 else 0))
    cv = inclina(cv, -0.125 + 0.22 * t, JW // 2)
    if dano >= 4:
        suor(cv, JH_CABECA, i)
    return cv


def jac_mordida(i, dano):
    """A maxila sobe 1 px a cada 2 quadros e, nos impares, a ponta da mandibula cai 1 px."""
    cv = jac_pose(dano, k=i // 2, j=i % 2, mordida=True)
    if dano >= 4:
        suor(cv, JH_CABECA, i)
    return cv


def jac_dor(i, dano):
    cv = jac_pose(dano, dor=True, fase=2 * math.pi * i / 16.0)
    if dano >= 4:
        suor(cv, JH_CABECA, i)
    return cv
