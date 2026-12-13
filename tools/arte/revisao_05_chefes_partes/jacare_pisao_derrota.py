"""Blocos do jacare gigante que apanham: pisao (tocado 1 vez ao levar o pisao) e derrota
(achata, vira de barriga para cima em 16 passos e fica boiando com bolhas saindo)."""
import math

from chefes_partes.jacare_dano import suor
from pixelkit.contorno import contorna
from revisao_05_chefes_partes.cores import JB, JH_CABECA, JV_ESC, JW
from revisao_05_chefes_partes.grade import bolha, desloca, escala_v
from revisao_05_chefes_partes.jacare_efeitos import barriga_rola, estrelas_jac
from revisao_05_chefes_partes.jacare_pose import jac_pose

PISAO_ACHATA = (3, 3, 3, 2, 2, 2, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0)
PISAO_CAUDA = (0, 1, 1, 0, -1, -1, 0, 1, 1, 0, 0, -1, -1, 0, 0, 0)
PISAO_DY = (1, 2, 2, 2, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0)
ROLA_SY = (1.0, 0.9, 0.8, -0.8, -0.9, -1.0, -1.0)
ROLA_FRAC = (0.35, 0.65, 1.0, 1.0, 0.65, 0.35, 0.0)
BOIA_TREME = ((0, -1), (-1, 0), (1, -1), (0, 0), (-1, -1), (1, 0))
MEIO_DO_CORPO_Y = 19.5  # linha em volta da qual o jacare vira


def _olho_do_pisao(i):
    if i < 5:
        return "x", 0
    if i < 11:
        return "tonto", i
    return ("fechado" if i in (11, 13) else "normal"), 0


def _estrelas_do_pisao(cv, i, top):
    """Estrelas estourando em volta da cabeca; depois duas estrelinhas girando, cada vez mais
    fechadas."""
    H = JH_CABECA
    if i < 6:
        estrelas_jac(cv, H + 5, top - 2, 6 + i * 1.5,
                     [math.radians(a + i * 9) for a in (195, 245, 295, 345)], ry=1.2 + i * 0.7)
    elif i < 11:
        an = 2 * math.pi * i / 16.0 * 1.5
        estrelas_jac(cv, H + 5, top - 3, 10 - (i - 6), [an, an + math.pi], ry=1.5)


def jac_pisao(i, dano):
    """Cabeca achatada, olhos em X, tontura, bolhas subindo da boca (afundando) e volta ao
    normal piscando."""
    olho, g = _olho_do_pisao(i)
    pt = ((-2, 0) if i < 4 else (-1, 0) if i < 8 else (0, 0))
    pf = ((2, 0) if i < 4 else (1, 0) if i < 8 else (0, 0))
    cv = jac_pose(dano, cauda=(PISAO_CAUDA[i], 0, 0, 0), pt=pt, pf=pf, achata=PISAO_ACHATA[i], olho=olho,
                  giro_olho=g)
    _estrelas_do_pisao(cv, i, JB - 17 + PISAO_ACHATA[i])
    if i >= 7:
        s = i - 7
        bolha(cv, JW - 4, JB - 10 - s * 2, grande=True)
        if s >= 2:
            bolha(cv, JW - 8 + (s % 2), JB - 9 - (s - 2) * 2)
    dy = PISAO_DY[i]
    cv = desloca(cv, 0, dy) if dy else cv
    if dano >= 4 and i >= 9:
        suor(cv, JH_CABECA, i)
    return cv


def _derrota_achata(i, dano):
    cv = jac_pose(dano, achata=(3, 3, 2)[i], olho="x", pt=(-2, 0), pf=(2, 0), cauda=(1 - i, 0, 0, 0))
    estrelas_jac(cv, JH_CABECA + 5, JB - 15, 4 + i * 2, [math.radians(a) for a in (200, 270, 340)],
                 ry=1.5 + i)
    return cv


def _derrota_rola(i, dano):
    """Rolando em volta do comprimento: a barriga clara vai tomando o corpo de baixo para cima
    (3..5), vira (6..8) e recua ate so a faixa de barriga em cima (9)."""
    cv = jac_pose(dano, achata=2, olho="x", pt=((i % 3) - 1, 0), pf=(1 - (i % 3), 0),
                  cauda=((-1, 0, 1)[i % 3], 0, 0, 0), lingua=1 if i >= 6 else 0, sem_dentes=True)
    barriga_rola(cv, ROLA_FRAC[i - 3])
    cv = escala_v(cv, MEIO_DO_CORPO_Y, ROLA_SY[i - 3])
    contorna(cv, JV_ESC, modo="dentro")
    if i >= 7:
        bolha(cv, 60 + (i % 2), 9 - (i - 7) * 2, grande=(i % 2 == 0))
    return cv


def _derrota_boia(i, dano):
    """Boiando de barriga para cima com as patas tremendo e bolhas saindo do corpo, cada uma
    numa altura."""
    s = i - 10
    tre = BOIA_TREME[s]
    cv = jac_pose(dano, achata=1, olho="x", pt=(tre[0], tre[1]), pf=(-tre[0], -1 - tre[1]),
                  cauda=((0, 1, 0, -1, 0, 1)[s], 0, 0, 0), lingua=2 + (s % 2), sem_dentes=True)
    cv = escala_v(cv, MEIO_DO_CORPO_Y, -1.0)
    contorna(cv, JV_ESC, modo="dentro")
    for n in range(3):
        y = 12 - ((s * 2 + n * 4) % 12)
        x = (20, 38, 58)[n] + ((s + n) % 2)
        if y >= 1:
            bolha(cv, x, y, grande=(n == 1))
    if s % 2:
        cv = desloca(cv, 0, 1)
    return cv


def jac_derrota(i, dano):
    if i <= 2:
        return _derrota_achata(i, dano)
    if i <= 9:
        return _derrota_rola(i, dano)
    return _derrota_boia(i, dano)
