"""Bloco dano (96..111): o pisao novo (tocado 1 vez no estado ferido, HURT_TIME): impacto com a
estrela do "POW", corpo esmagado (escala vertical ate 0,62) e boca escancarada, lagrimas
espirrando dos olhos apertados, rebote esticado, galo crescendo no alto da cabeca, olhos rodando
com 3 estrelinhas em orbita, sacode a cabeca e volta piscando."""
import math

from revisao_05_chefes_partes.cores import JB, JW
from revisao_05_chefes_partes.grade import bolha
from revisao_05_chefes_partes.jacare_pose import jac_pose
from revisao_14_jacare_partes.corpo import escala, inclina, olho_apertado, olho_pos, so_cabeca, topo
from revisao_14_jacare_partes.efeitos import galo, gota, orbita, pingo, pow_, suor
from revisao_14_jacare_partes.medidas import EFEITOS, H, ROSA, ROSA_ESC

# escala vertical, inclinacao, boca (k, j), olho e deslocamento da cabeca por quadro
DANO_SY = (0.7, 0.62, 0.68, 1.06, 1.04, 1.0, 0.97, 1.0, 1.02, 1.0, 0.98, 1.0, 1.0, 1.0, 1.0, 1.0)
DANO_K = (3, 4, 4, 2, 2, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0)
DANO_INC = (0.0, 0.0, 0.0, 0.0, 0.0, 0.03, -0.03, 0.04, -0.04, 0.03, -0.02, 0.0, 0.0, 0.0, 0.0, 0.0)
DANO_CAB = (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 1, -1, 0, 0)  # sacode a cabeca (11..13)
DANO_GALO = (0, 0, 0, 1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 2, 2)
DANO_ACHATA = (3, 3, 3, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0)
DANO_CAUDA = ((2, 1, 1, 0), (2, 2, 1, 0), (1, 1, 0, 0), (-2, -1, -1, 0), (-1, -1, 0, 0),
              (1, 0, 0, 0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, -1, 0, 0), (1, 0, 0, 0),
              (0, 0, 0, 0), (-1, 0, 0, 0), (1, 0, 0, 0), (0, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 0))
RESPINGOS_X = (4, 12, 22, 46, 62, 68)


def _olho(i):
    if i < 3:
        return "fechado"
    if i < 5:
        return "x"
    if i < 11:
        return "tonto"
    return "fechado" if i == 14 else "normal"


def _pose(i, dano):
    k = DANO_K[i]
    pt = ((-3, 0) if i < 3 else (-2, 0) if i < 6 else (-1, 0) if i < 10 else (0, 0))
    pf = ((3, 0) if i < 3 else (2, 0) if i < 6 else (1, 0) if i < 10 else (0, 0))
    cv = jac_pose(dano, cauda=DANO_CAUDA[i], pt=pt, pf=pf, k=k, j=1 if 1 <= i <= 2 else 0,
                  mordida=k > 0, achata=DANO_ACHATA[i], olho=_olho(i), giro_olho=i)
    if i < 3:
        olho_apertado(cv)
    cv = escala(cv, DANO_SY[i])
    cv = inclina(cv, DANO_INC[i])
    return so_cabeca(cv, DANO_CAB[i])


def _lagrimas(cv, i, ox, oy):
    """2 jatos em arco espirrando do olho, para cima e para tras."""
    for t in [i + 1 - n * 2 for n in range(2) if i + 1 - n * 2 > 0]:
        gota(cv, ox - 2 - t * 3, oy - 2 - int(round(t * 1.5)) + (t * t) // 4, cai=t > 4)
        gx2 = ox + 3 + t * 2
        if gx2 < JW - 2:
            gota(cv, gx2, oy - 3 - t + (t * t) // 5, cai=True)


def _estrelas(cv, i, topo_g):
    """Estrelinhas estourando do galo; depois 3 em orbita (2 nos ultimos quadros)."""
    if 3 <= i <= 4:
        orbita(cv, H + 6, topo_g - 3, 6 + 4 * (i - 3), 2 + (i - 3), [math.radians(a) for a in (200, 270, 340)])
    elif 5 <= i <= 12:
        an = 2 * math.pi * i / 16.0 * 2.0
        n = 3 if i <= 10 else 2
        orbita(cv, H + 5, topo_g - 3, 9, 2, [an + 2 * math.pi * m / n for m in range(n)])


def dano_quadro(i, dano):
    cv = _pose(i, dano)
    ox, oy = olho_pos(cv)
    alto = topo(cv, H + 6)
    galo(cv, H + 6, alto, DANO_GALO[i])
    topo_g = topo(cv, H + 6, ignora=EFEITOS - {ROSA, ROSA_ESC})
    if i <= 2:  # o POW em cima da cabeca, crescendo, e respingos para os dois lados
        pow_(cv, H + 5, max(4, alto - 4 - i), 2 + i)
        for n, x in enumerate(RESPINGOS_X):
            pingo(cv, x + (i if x > 36 else -i), JB - 4 - 2 * i - (n % 2) * 2)
    if i <= 6:
        _lagrimas(cv, i, ox, oy)
    _estrelas(cv, i, topo_g)
    if 7 <= i <= 10:  # lagrima escorrendo pela bochecha
        gota(cv, ox - 1, oy + 3 + (i - 7), cai=True)
    if i == 15:  # suspiro: bolha saindo da narina
        bolha(cv, JW - 3, JB - 16, grande=True)
    if i == 14:
        bolha(cv, JW - 4, JB - 13)
    suor(cv, dano, i)
    return cv
